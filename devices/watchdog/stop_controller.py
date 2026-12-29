# -*- coding: utf-8 -*-
"""停止控制器：watchdog 触发 <-> 用例主线程消费的唯一跨线程边界。

BRT 线程内判定无图 -> trigger(reason)（留证后调用）；
主线程（pytest 钩子 / 当前用例的下一个页面操作）查询 triggered() 决定终止。
"""

import threading


class StopController:
    """会话停止标志：幂等置位，首个触发者的 reason 保留。"""

    def __init__(self):
        self._event = threading.Event()
        self._reason: str | None = None
        self._lock = threading.Lock()

    def trigger(self, reason: str) -> bool:
        """置位停止标志；仅首次调用返回 True（幂等，重复触发被忽略）。"""
        with self._lock:
            if self._event.is_set():
                return False
            self._reason = reason
            self._event.set()
            return True

    def triggered(self) -> bool:
        """是否已触发停止。"""
        return self._event.is_set()

    @property
    def reason(self) -> str:
        """触发原因（未触发为空串）。"""
        return self._reason or ""

    def wait(self, timeout_s: float | None = None) -> bool:
        """阻塞等待触发（演示/诊断用例用）。"""
        return self._event.wait(timeout_s)
