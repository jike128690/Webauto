"""网页预览帧缓存：生产者写入，业务线程读取。"""

import threading
import time
from collections import deque

from .preview_poller_types import PreviewFrameHealth


class PreviewFrameStaleError(Exception):
    """网页预览没有可用的最新画面。"""


class PreviewFrameStore:
    """保存最近网页画面健康结果和失败状态。"""

    def __init__(self, keep_frames: int = 1):
        """keep_frames=保留的最近结果数（含图像）；默认只保留最新一帧。"""
        if keep_frames < 1:
            raise ValueError("keep_frames 必须为正数")
        self._items: deque[PreviewFrameHealth] = deque(maxlen=keep_frames)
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

    def latest(self, max_age_ms: float | None = None) -> PreviewFrameHealth:
        """返回最新有效结果；可选校验年龄，超龄或无时间戳时视为不可用。"""
        if max_age_ms is not None and max_age_ms < 0:
            raise ValueError("max_age_ms 不能为负数")
        with self._lock:
            # stale 优先于空缓存：首拍就失败（从未 append 过）也能报出失败原因
            if self._stale:
                raise PreviewFrameStaleError(
                    self._stale_reason or "网页预览截图失败（尚无有效样本）")
            if not self._items:
                raise PreviewFrameStaleError("尚无网页预览截图")
            item = self._items[-1]
            if not item.ok:
                raise PreviewFrameStaleError(item.reason)
            if max_age_ms is not None:
                age_ms = time.time() * 1000 - item.timestamp_ms
                if age_ms < 0:
                    raise PreviewFrameStaleError("最新截图时间戳在未来，无法校验新鲜度")
                if age_ms > max_age_ms:
                    raise PreviewFrameStaleError(
                        f"最新截图已 {age_ms:.0f}ms（> {max_age_ms:.0f}ms）"
                    )
            return item

    def is_fresh(self, max_age_ms: float) -> bool:
        """是否存在未 stale 且不超龄的最新有效截图。"""
        if max_age_ms < 0:
            raise ValueError("max_age_ms 不能为负数")
        try:
            self.latest(max_age_ms=max_age_ms)
        except PreviewFrameStaleError:
            return False
        return True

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
