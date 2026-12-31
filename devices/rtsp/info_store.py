# -*- coding: utf-8 -*-
"""RTSP 流信息缓存：生产者（RtspStreamPoller）写入，业务线程/看门狗读取。

签名与 devices/web_preview/preview_frame_store.py 完全一致
（环形缓存 + 锁 + stale 标记 + 新鲜度校验），样本类型换成 RtspStreamInfo。
"""

import threading
import time
from collections import deque

from .stream_info import RtspStreamInfo


class RtspInfoStaleError(Exception):
    """RTSP 流没有可用的最新参数样本。"""


class RtspInfoStore:
    """保存最近流探测结果和失败状态（跨线程安全）。"""

    def __init__(self, keep_frames: int = 6):
        """keep_frames=保留的最近样本数（默认 6，15s 一拍约 90s 窗口）。"""
        if keep_frames < 1:
            raise ValueError("keep_frames 必须为正数")
        self._items: deque[RtspStreamInfo] = deque(maxlen=keep_frames)
        self._lock = threading.Lock()
        self._stale = False
        self._stale_reason = ""

    def append(self, result: RtspStreamInfo) -> None:
        with self._lock:
            self._items.append(result)
            self._stale = not result.ok
            self._stale_reason = "" if result.ok else result.reason

    def mark_stale(self, reason: str) -> None:
        with self._lock:
            self._stale = True
            self._stale_reason = reason

    def latest(self, max_age_ms: float | None = None) -> RtspStreamInfo:
        """返回最新有效结果；可选校验年龄，超龄视为不可用。"""
        if max_age_ms is not None and max_age_ms < 0:
            raise ValueError("max_age_ms 不能为负数")
        with self._lock:
            # stale 优先于空缓存：首拍就失败（从未 append 过）也能报出失败原因
            if self._stale:
                raise RtspInfoStaleError(
                    self._stale_reason or "RTSP 流探测失败（尚无有效样本）")
            if not self._items:
                raise RtspInfoStaleError("尚无 RTSP 流参数样本")
            item = self._items[-1]
            if not item.ok:
                raise RtspInfoStaleError(item.reason)
            if max_age_ms is not None:
                age_ms = time.time() * 1000 - item.timestamp_ms
                if age_ms < 0:
                    raise RtspInfoStaleError("最新样本时间戳在未来，无法校验新鲜度")
                if age_ms > max_age_ms:
                    raise RtspInfoStaleError(
                        f"最新流参数样本已 {age_ms:.0f}ms（> {max_age_ms:.0f}ms）"
                    )
            return item

    def is_fresh(self, max_age_ms: float) -> bool:
        """是否存在未 stale 且不超龄的最新有效样本。"""
        if max_age_ms < 0:
            raise ValueError("max_age_ms 不能为负数")
        try:
            self.latest(max_age_ms=max_age_ms)
        except RtspInfoStaleError:
            return False
        return True

    def snapshot(self) -> list[RtspStreamInfo]:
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
