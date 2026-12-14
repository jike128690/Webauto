# -*- coding: utf-8 -*-
"""通用采样循环（单 Loop）：常驻唯一循环，按当前等级节奏采样并写入存储。

设计要点（与同包 base.py::BasePoll 的区别）：
  1. 单 Loop：等级切换/消费方申请从不重建循环，只改节奏；start() 幂等，
     同一 Poller 任一时刻至多一个循环在跑。
  2. 唤醒机制：IDLE(2000ms) 沉睡中申请 PRECISION(200ms) 时，经 asyncio.Event
     立即唤醒沉睡的循环，下一拍即按新节奏采样，不必睡满旧周期
     （唤醒在采样进行中到达时，节奏已按新等级计算，最迟下一拍生效）。
  3. fixed-delay：设备 CGI 为串行接口，采样完成后才睡一个周期，
     单次请求耗时超过周期也不会堆积请求。
  4. 异常退避：查询失败标记存储 stale 并按 sampling_policy.next_interval_ms
     退避（等级不变，恢复成功后自动回到等级节奏）；采样异常不上抛，
     消费方经 stale/新鲜度感知。

控制 API（start/stop/apply_level）经 call_soon_threadsafe 投递到循环线程，
用例主线程（同步世界）与事件循环线程均可安全调用；
跨线程控制要求先 start()（start 需在运行中的事件循环里调用）。
"""

import asyncio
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


class Poller:
    """常驻单循环采样器：apply_level 换节奏（带唤醒），stop 终止。"""

    def __init__(self, query: Callable[[], Any], store: SampleStore, *,
                 level: SamplingLevel = SamplingLevel.IDLE):
        """query=同步采样函数（经 asyncio.to_thread 执行，如 get_position）；
        store=实现 SampleStore 协议的存储；level=初始等级（默认 IDLE 心跳）。"""
        self.query = query
        self.store = store
        self._level = level
        self._stale = False
        self._wake = asyncio.Event()
        self._stop = asyncio.Event()
        self._task: asyncio.Task | None = None
        self._loop: asyncio.AbstractEventLoop | None = None

    # ---- 状态 ----
    @property
    def level(self) -> SamplingLevel:
        """当前采样等级（仅循环线程内变更，跨线程读安全）。"""
        return self._level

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
        """启动唯一循环（幂等：已在运行则忽略，保证只有一个 Loop）。

        必须在运行中的事件循环里调用（专线程部署时经其 bootstrap 调用）。
        """
        if self.is_running:
            return
        self._loop = asyncio.get_running_loop()
        self._stop.clear()
        self._wake.clear()
        self._task = self._loop.create_task(self.run())

    def stop(self) -> None:
        """请求停止并唤醒循环（线程安全；循环在当前拍结束后退出）。"""
        self._submit(self._stop.set)
        self._submit(self._wake.set)

    async def wait_stopped(self) -> None:
        """等待循环退出（从未启动则立即返回）。"""
        if self._task is not None:
            await self._task

    # ---- 等级切换 ----
    def apply_level(self, level: SamplingLevel) -> None:
        """切换采样等级并唤醒循环（线程安全；降级也唤醒，多采一拍无害）。"""

        def _apply() -> None:
            self._level = level
            self._wake.set()

        self._submit(_apply)

    # ---- 循环本体 ----
    async def run(self) -> None:
        """唯一循环：采样 -> 等待（等级周期或被唤醒/停止）-> 下一拍。

        也可不经 start() 直接 await（单协程场景）；此时跨线程控制不可用。
        """
        while not self._stop.is_set():
            await self._sample_once()
            interval_ms = next_interval_ms(self._level,
                                            healthy=not self._stale)
            await self._sleep(interval_ms)

    # ---- 内部 ----
    async def _sample_once(self) -> None:
        """采一拍：阻塞查询放线程池，结果写入存储；失败标记 stale。"""
        try:
            sample = await asyncio.to_thread(self.query)
            self._stale = False
            self.store.append(sample)
        except Exception as e:  # 传输层重试耗尽后的接口/网络异常
            self._stale = True
            self.store.mark_stale(f"{type(e).__name__}: {e}")

    async def _sleep(self, interval_ms: float) -> None:
        """睡满周期或被唤醒（fixed-delay：睡眠不含采样耗时）。"""
        self._wake.clear()
        if self._stop.is_set():  # 停止信号在采样期间到达，无需再睡
            return
        try:
            await asyncio.wait_for(self._wake.wait(),
                                   timeout=interval_ms / 1000)
        except TimeoutError:
            pass

    def _submit(self, fn: Callable[[], None]) -> None:
        """把回调投递到循环线程执行（同/跨线程均安全；无处投递则忽略）。"""
        loop = self._loop
        if loop is None:
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                return  # 循环从未 start，且调用线程无事件循环
        try:
            loop.call_soon_threadsafe(fn)
        except RuntimeError:
            pass  # 循环已关闭（stop 之后的迟到投递）
