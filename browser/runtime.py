# -*- coding: utf-8 -*-
"""BrowserRuntime（BRT）：async 浏览器世界的专线程事件循环宿主。

架构位置（browser 层 async 化的地基）：

    用例主线程（同步世界：pytest / 夹具 / PageActions）
        AsyncObjectProxy.method(...) ──> runtime.run(coro) 跨线程投递
    BRT 专线程（唯一 asyncio 事件循环）
        async_playwright / browser / context / page 常驻于此；
        页面操作协程（经桥逐次执行）
        PreviewFramePoller / RtspFramePoller 等 core Poller 常驻任务
        （截图 query 与用例操作同住单线程 loop，天然互斥，线程安全自动成立）

线程安全模型：
    - loop 内对象只能经 run()/spawn() 访问（run_coroutine_threadsafe）；
    - BRT 线程内调用 run() 属自投递死锁，构造期即报错拦截；
    - spawn() 用于常驻协程（loop 内 create_task 并持有引用），
      stop() 前统一取消并等待退出，不泄漏任务；
    - 一次性生命周期：stop 后不可重启（与 devices.ptz.PtzPoller 同约定）。
"""

import asyncio
import inspect
import threading

from config.logger import logger


def _is_pw_object(value) -> bool:
    """是否为 playwright 对象（需要递归包装成同步代理）。"""
    return type(value).__module__.startswith("playwright")


class AsyncObjectProxy:
    """把 BRT 内的 async playwright 对象暴露成同步外观（递归、透明）。

    分派规则：
        coroutine 方法（page.click / locator.inner_text / keyboard.press）
            -> runtime.run(attr(*args)) 投 BRT 等结果；
        同步方法且返回 playwright 对象（page.locator / page.context）
            -> 递归包装返回值；
        playwright 对象属性（page.mouse / page.keyboard）
            -> 递归包装；
        其余（page.url 字符串、bounding_box 的 dict、布尔返回值等）
            -> 原样返回。
    注意：事件回调（page.on）注册的回调将在 BRT loop 线程被调用。
    """

    def __init__(self, target, runtime: "BrowserRuntime"):
        object.__setattr__(self, "_target", target)
        object.__setattr__(self, "_runtime", runtime)

    def __getattr__(self, name):
        attr = getattr(object.__getattribute__(self, "_target"), name)
        runtime = object.__getattribute__(self, "_runtime")

        if inspect.iscoroutinefunction(attr):
            def call(*args, **kwargs):
                return runtime.run(attr(*args, **kwargs))
            return call

        if callable(attr):
            def wrap(*args, **kwargs):
                out = attr(*args, **kwargs)
                return AsyncObjectProxy(out, runtime) if _is_pw_object(out) else out
            return wrap

        if _is_pw_object(attr):
            return AsyncObjectProxy(attr, runtime)
        return attr


class BrowserRuntime:
    """浏览器运行时线程：启动握手/优雅关停骨架与 PtzPoller._serve 同模式。"""

    #: 启动/停止握手超时（秒）
    _HANDSHAKE_TIMEOUT_S = 5.0

    def __init__(self, name: str = "browser-runtime"):
        self._name = name
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ready = threading.Event()          # 主线程 <- BRT：启动就绪
        self._stop_requested = asyncio.Event()    # 循环内等待停止请求
        self._stopped_once = False
        self._tasks: set[asyncio.Task] = set()    # spawn 出的常驻任务

    # ---- 状态 ----
    @property
    def is_running(self) -> bool:
        """专线程与事件循环是否在运行。"""
        return self._thread is not None and self._thread.is_alive()

    @property
    def thread_ident(self) -> int | None:
        """BRT 线程 id（自投递死锁检测用）。"""
        return self._thread.ident if self._thread is not None else None

    # ---- 生命周期 ----
    def start(self) -> None:
        """启动专线程事件循环（运行中幂等；stop 后不可重启）。"""
        if self._stopped_once:
            raise RuntimeError("BrowserRuntime 为一次性生命周期，重启请新建实例")
        if self.is_running:
            return
        self._ready.clear()
        self._thread = threading.Thread(
            target=self._run_loop, name=self._name, daemon=True)
        self._thread.start()
        if not self._ready.wait(timeout=self._HANDSHAKE_TIMEOUT_S):
            raise RuntimeError("BrowserRuntime 事件循环启动超时")
        logger.info("BrowserRuntime 事件循环已启动（专线程）")

    def stop(self) -> None:
        """请求停止：取消常驻任务 -> 等收尾 -> 关循环（幂等；超时抛 TimeoutError）。"""
        if not self.is_running:
            return
        self._loop.call_soon_threadsafe(self._stop_requested.set)
        self._thread.join(timeout=self._HANDSHAKE_TIMEOUT_S)
        if self._thread.is_alive():
            raise TimeoutError("BrowserRuntime 停止超时")
        self._stopped_once = True
        logger.info("BrowserRuntime 事件循环已停止")

    # ---- 跨线程执行 ----
    def run(self, coro, *, timeout_s: float = 60.0):
        """把协程投递到 BRT loop 执行并等结果（异常原样透传到调用线程）。"""
        if self._loop is None:
            coro.close()
            raise RuntimeError("BrowserRuntime 尚未启动，请先调用 start()")
        if threading.get_ident() == self.thread_ident:
            coro.close()
            raise RuntimeError(
                "BRT 线程内禁止 runtime.run()（自投递死锁）；loop 内请直接 await")
        if not self.is_running:
            coro.close()
            raise RuntimeError("BrowserRuntime 已停止，无法执行协程")
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        try:
            return future.result(timeout=timeout_s)
        except TimeoutError:
            future.cancel()
            raise TimeoutError(f"BRT 协程执行超过 {timeout_s:g}s") from None

    def spawn(self, coro) -> asyncio.Task:
        """在 BRT loop 内启动常驻协程任务（不等待完成），返回 Task 句柄。

        任务由 BRT 持有引用（防 GC），stop() 前统一取消并等待退出；
        取消单个任务请经 cancel_task()（Task.cancel 非线程安全）。
        """
        async def _create() -> asyncio.Task:
            task: asyncio.Task = asyncio.ensure_future(coro)
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)
            return task

        return self.run(_create())

    async def cancel_task(self, task: asyncio.Task) -> None:
        """在 loop 内取消并等待单个常驻任务退出（经 run/cancel_task 调用）。"""
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    # ---- 内部 ----
    def _run_loop(self) -> None:
        """专线程主体：独立事件循环内跑 _serve，协程返回即自然收尾。"""
        self._loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(self._loop)
            self._loop.run_until_complete(self._serve())
        finally:
            self._loop.close()
            self._loop = None

    async def _serve(self) -> None:
        """循环线程主协程：就绪握手 -> 常驻等待停止 -> 取消任务收尾。"""
        self._ready.set()
        await self._stop_requested.wait()
        if self._tasks:
            for task in list(self._tasks):
                task.cancel()
            await asyncio.gather(*list(self._tasks), return_exceptions=True)
