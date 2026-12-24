"""网页预览帧缓存：生产者写入，业务线程读取。"""

import threading
from collections import deque

from .preview_poller_types import PreviewFrameHealth


class PreviewFrameStaleError(Exception):
    """网页预览没有可用的最新画面。"""


class PreviewFrameStore:
    """保存最近网页画面健康结果和失败状态。"""

    def __init__(self, maxlen: int = 6):
        if maxlen < 1:
            raise ValueError("maxlen 必须为正数")
        self._items: deque[PreviewFrameHealth] = deque(maxlen=maxlen)
        self._lock = threading.Lock()
        self._stale = False
        self._stale_reason = ""

    def append(self, result: PreviewFrameHealth) -> None:
        with self._lock:
            self._items.append(result)
            self._stale = not result.ok
            self._stale_reason = "" if result.ok else result.reason

    def mark_stale(self, reason: str) -> None:
        with self._lock:
            self._stale = True
            self._stale_reason = reason

    def latest(self) -> PreviewFrameHealth:
        with self._lock:
            if not self._items:
                raise PreviewFrameStaleError("尚无网页预览截图")
            item = self._items[-1]
            if self._stale or not item.ok:
                raise PreviewFrameStaleError(self._stale_reason or item.reason)
            return item

    def snapshot(self) -> list[PreviewFrameHealth]:
        with self._lock:
            return list(self._items)

    @property
    def stale(self) -> bool:
        with self._lock:
            return self._stale

    @property
    def stale_reason(self) -> str:
        with self._lock:
            return self._stale_reason
