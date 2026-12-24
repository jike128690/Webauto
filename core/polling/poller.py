# -*- coding: utf-8 -*-
"""通用采样循环（单 Loop）：常驻唯一循环，按配置节奏采样并写入存储。

节奏模式（互斥，构造时二选一）：
  1. 动态等级（默认）：周期由当前 SamplingLevel 决定，配合 SamplingRequestManager
     按消费方需求切换（PTZ 判停链路继续使用）；查询失败后按
     sampling_policy.next_interval_ms 退避，恢复后回到当前等级节奏。
  2. 固定周期：传 interval_ms=<毫秒>，按固定节拍采样，不参与等级切换
     （apply_level 会抛 RuntimeError，避免两套周期规则同时生效）；
     查询失败仍标记 stale，但节拍保持不变。

查询函数：
  - 同步函数（经 asyncio.to_thread 放线程池执行，如 PtzClient.get_position）；
  - 异步函数 / 返回 awaitable 的函数（async HTTP、异步页面接口等）；
  - query_timeout_ms 可选：单次查询超时上限，超时按采样失败标记 stale。
  - 同步查询在超时/取消时只能取消“等待”，无法强制终止线程池里的底层调用，
    底层同步请求需自行配置超时（如 PtzClient 的 timeout_ms）。

失败与取消：
  - 查询异常/超时：self._stale=True 并调用 store.mark_stale(reason)；成功采样后自愈；
  - asyncio.CancelledError 按 asyncio 约定向上传播，不标记 stale；
  - stop(): 幂等，唤醒等待中的循环，当前一拍结束后退出；
  - start(): 运行中重复调用幂等；Poller 为一次性生命周期，stop 后重启抛 RuntimeError；
  - 启动前 apply_level / manager.register 的等级需求会保留，start 后按最新等级运行；
    启动前 stop() 为空操作，不影响后续 start()。

控制 API（start/stop/apply_level）经 call_soon_threadsafe 投递到循环线程，
用例主线程（同步世界）与事件循环线程均可安全调用；start() 需在运行中的事件循环里调用。
"""

import asyncio
import inspect
from collections.abc import Callable
from typing import Any, Protocol

from .sampling_level import SamplingLevel
from .sampling_policy import next_interval_ms


class SampleStore(Protocol):
    """采样存储协议：域适配层实现（如 devices/ptz/ptz_store）。"""

    def append(self, sample: Any) -> None:
        """追加一条样本（新样本即代表恢复，实现应自愈 stale 标志）。"""
        ...

    def mark_stale(self, reason: str) -> None:
        """采样失败时被调用（reason 供日志/证据使用）。"""
        ...


def _is_async_callable(func: Any) -> bool:
    """判断 query 是否为协程函数（含异步 __call__ / partial 包装）。"""
    if inspect.iscoroutinefunction(func):
        return True
    call = getattr(func, "__call__", None)
    return call is not None and inspect.iscoroutinefunction(call)


class Poller:
    """常驻单循环采样器：动态等级或固定周期；同步/异步查询；stop 终止。"""

    def __init__(
        self,
        query: Callable[[], Any],
        store: SampleStore,
        *,
        level: SamplingLevel | None = None,
        interval_ms: float | None = None,
        query_timeout_ms: float | None = None,
    ):
        """query=采样函数（同步或异步）；store=实现 SampleStore 协议的存储。

        节奏模式二选一（互斥）：
          - 动态等级：不传 interval_ms（默认），level=初始等级（缺省 IDLE）；
            运行中经 apply_level / SamplingRequestManager 切换；
          - 固定周期：传 interval_ms（毫秒），不得同时传 level；apply_level 会报错。
        query_timeout_ms：单次查询超时（毫秒），缺省不设超时（由查询自身超时兜底）。
        """
        if interval_ms is not None and level is not None:
            raise ValueError(
                "interval_ms（固定周期）与 level（动态等级）互斥，只能二选一"
            )
        if interval_ms is not None and interval_ms <= 0:
            raise ValueError(f"interval_ms 必须为正数: {interval_ms!r}")
        if query_timeout_ms is not None and query_timeout_ms <= 0:
            raise ValueError(f"query_timeout_ms 必须为正数: {query_timeout_ms!r}")
        self.query = query
        self.store = store
        self._fixed_interval_ms = interval_ms
        self._query_timeout_ms = query_timeout_ms
        self._level = level if level is not None else SamplingLevel.IDLE
        self._stale = False
        self._wake = asyncio.Event()
        self._stop = asyncio.Event()
        self._task: asyncio.Task | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._started_once = False

    # ---- 状态 ----
    @property
    def level(self) -> SamplingLevel:
        """当前采样等级（仅动态等级模式有意义；仅循环线程内变更，跨线程读安全）。"""
        return self._level

    @property
    def fixed_interval_ms(self) -> float | None:
        """固定周期（毫秒）；None 表示动态等级模式。"""
        return self._fixed_interval_ms

    @property
    def query_timeout_ms(self) -> float | None:
        """单次查询超时（毫秒）；None 表示不设超时。"""
        return self._query_timeout_ms

    @property
    def stale(self) -> bool:
        """最近一次采样是否失败（成功采样后自动复位）。"""
        return self._stale

    @property
    def is_running(self) -> bool:
        """单 Loop 是否在运行。"""
        return self._task is not None and not self._task.done()

    # ---- 生命周期 ----
    def start(self) -> None:
        """启动唯一循环（运行中重复调用幂等；stop 后不可重启）。

        必须在运行中的事件循环里调用（专线程部署时经其 bootstrap 调用）。
        """
        if self.is_running:
            return
        if self._started_once:
            raise RuntimeError(
                "Poller 为一次性生命周期：stop 后不可重新 start，请新建实例"
            )
        loop = asyncio.get_running_loop()
        self._loop = loop
        self._started_once = True
        self._stop.clear()
        self._wake.clear()
        self._task = loop.create_task(self.run())

    def stop(self) -> None:
        """请求停止并唤醒循环（线程安全；循环在当前拍结束后退出；幂等）。

        尚未启动时为空操作，不影响后续 start()。
        """
        if not self._started_once:
            return
        self._submit(self._stop.set)
        self._submit(self._wake.set)

    async def wait_stopped(self) -> None:
        """等待循环退出（从未启动则立即返回）。"""
        if self._task is not None:
            await self._task

    # ---- 等级切换（仅动态模式）----
    def apply_level(self, level: SamplingLevel) -> None:
        """切换采样等级并唤醒循环（线程安全；降级也唤醒，多采一拍无害）。

        - 固定周期模式调用会抛 RuntimeError（模式互斥，避免两套周期同时生效）；
        - 启动前调用会直接记录等级，start() 后按此等级运行（不丢需求）。
        """
        if self._fixed_interval_ms is not None:
            raise RuntimeError("固定周期模式不支持 apply_level（仅动态等级模式可用）")
        if not self._started_once:
            # 未启动：无循环可投递，直接记录；start() 不重置等级，需求不丢失
            self._level = level
            return

        def _apply() -> None:
            self._level = level
            self._wake.set()

        self._submit(_apply)

    # ---- 循环本体 ----
    async def run(self) -> None:
        """唯一循环：采样 -> 等待（当前周期或被唤醒/停止）-> 下一拍。

        也可不经 start() 直接 await（单协程场景）；进入后会记录事件循环，
        跨线程 stop/apply_level 亦可工作。
        """
        if self._loop is None:
            self._loop = asyncio.get_running_loop()
        self._started_once = True
        while not self._stop.is_set():
            await self._sample_once()
            await self._sleep(self._next_interval_ms())

    # ---- 内部 ----
    def _next_interval_ms(self) -> float:
        """下一拍周期（毫秒）：固定周期原样返回；动态等级按健康状态折算/退避。"""
        if self._fixed_interval_ms is not None:
            return self._fixed_interval_ms
        return next_interval_ms(self._level, healthy=not self._stale)

    async def _sample_once(self) -> None:
        """采一拍：执行查询并写入存储；失败标记 stale。

        CancelledError 不吞（按 asyncio 约定向上传播，且不标记 stale）；
        其余异常（含查询超时）标记 stale 并记录原因，循环继续下一拍。
        """
        try:
            sample = await self._invoke_query()
        except asyncio.CancelledError:
            raise
        except Exception as e:
            self._stale = True
            self.store.mark_stale(f"{type(e).__name__}: {e}")
            return
        self._stale = False
        self.store.append(sample)

    async def _invoke_query(self) -> Any:
        """调用查询并应用单次超时：异步直接 await；同步走线程池。

        同步函数经 asyncio.to_thread 执行，超时/取消只会取消“等待”：
        线程池里的同步调用仍会继续跑到结束，底层请求必须自带超时。
        """

        async def _call() -> Any:
            if _is_async_callable(self.query):
                return await self.query()
            result = await asyncio.to_thread(self.query)
            if inspect.isawaitable(result):
                return await result
            return result

        if self._query_timeout_ms is None:
            return await _call()
        timeout = asyncio.timeout(self._query_timeout_ms / 1000)
        try:
            async with timeout:
                return await _call()
        except TimeoutError:
            if timeout.expired():
                raise TimeoutError(
                    f"查询超时（>{self._query_timeout_ms:g}ms 未返回）"
                ) from None
            raise

    async def _sleep(self, interval_ms: float) -> None:
        """睡满周期或被唤醒（fixed-delay：睡眠不含采样耗时）。"""
        self._wake.clear()
        if self._stop.is_set():  # 停止信号在采样期间到达，无需再睡
            return
        try:
            await asyncio.wait_for(self._wake.wait(), timeout=interval_ms / 1000)
        except TimeoutError:
            pass

    def _submit(self, fn: Callable[[], None]) -> None:
        """把回调投递到循环线程执行（同/跨线程均安全；无处投递则忽略）。"""
        loop = self._loop
        if loop is None:
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                return
        try:
            loop.call_soon_threadsafe(fn)
        except RuntimeError:
            pass  # 循环已关闭（stop 之后的迟到投递）
