# -*- coding: utf-8 -*-
"""采样需求管理：消费方登记“以什么等级采样”，合并后驱动 Poller 单 Loop 切节奏。

简化定位（相对早期“需求聚合引擎”的设想）：
  - 不做 TTL/到期自动失效——用例链路是顺序的，消费方显式释放即可；
  - 生效等级 = 已登记需求中周期最快者（复用 sampling_policy.fastest_level），
    无任何需求时回落 IDLE 心跳；
  - 生效等级变化时调用 poller.apply_level()：单 Loop 不重启，
    Poller 内部的 asyncio.Event 唤醒循环，升级即时生效。

用法（消费方）：
    with manager.sampling_at(SamplingLevel.PRECISION, purpose="判停"):
        ...  # 期间以 PRECISION(200ms) 采样；嵌套登记取更快者
"""

import threading
from contextlib import contextmanager
from dataclasses import dataclass

from .poller import Poller
from .sampling_level import SamplingLevel
from .sampling_policy import fastest_level


@dataclass(frozen=True)
class SamplingRequest:
    """一次采样需求登记的句柄（release 时原样交回）。"""

    request_id: int
    level: SamplingLevel
    purpose: str = ""


class SamplingRequestManager:
    """等级需求的登记/释放与生效等级派发（线程安全：消费方多在用例主线程）。"""

    def __init__(self, poller: Poller):
        """poller=被驱动的单 Loop 采样器（鸭子类型：具备 apply_level 即可）。"""
        self._poller = poller
        self._lock = threading.Lock()
        self._active: dict[int, SamplingLevel] = {}
        self._next_id = 0

    @property
    def effective_level(self) -> SamplingLevel:
        """当前生效等级：活跃需求取最快，无需求回落 IDLE。"""
        with self._lock:
            return self._effective_locked()

    def register(self, level: SamplingLevel, *,
                 purpose: str = "") -> SamplingRequest:
        """登记一个等级需求；生效等级变化时驱动 Poller 切换。"""
        with self._lock:
            self._next_id += 1
            request = SamplingRequest(self._next_id, level, purpose)
            before = self._effective_locked()
            self._active[request.request_id] = level
            after = self._effective_locked()
        self._apply_if_changed(before, after)
        return request

    def release(self, request: SamplingRequest) -> None:
        """释放需求（重复释放安全）；降级同样驱动 Poller。"""
        with self._lock:
            before = self._effective_locked()
            self._active.pop(request.request_id, None)
            after = self._effective_locked()
        self._apply_if_changed(before, after)

    @contextmanager
    def sampling_at(self, level: SamplingLevel, *, purpose: str = ""):
        """以指定等级采样一个代码块（离开自动释放）。"""
        request = self.register(level, purpose=purpose)
        try:
            yield request
        finally:
            self.release(request)

    # ---- 内部 ----
    def _effective_locked(self) -> SamplingLevel:
        """当前生效等级（调用方需持锁）。"""
        return fastest_level(*self._active.values()) or SamplingLevel.IDLE

    def _apply_if_changed(self, before: SamplingLevel,
                          after: SamplingLevel) -> None:
        """生效等级变化才通知 Poller（等级不变时不打扰循环）。"""
        if before != after:
            self._poller.apply_level(after)
