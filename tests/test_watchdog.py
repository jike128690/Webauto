# -*- coding: utf-8 -*-
"""预览看门狗单测：停止控制器/窗口判定/连续窗口触发/双通道 poller query。"""

import asyncio
import time

import cv2
import numpy as np
import pytest

from devices.web_preview import PreviewFrameHealth, PreviewFrameStore
from devices.web_preview.frame_health import FrameHealthAnalyzer
from devices.watchdog import StopController
from devices.watchdog.frame_pollers import (
    MEDIA_PLAYER,
    PreviewFramePoller,
    RtspFramePoller,
)
from devices.watchdog.watchdog import PreviewWatchdog
from media.base import Frame


def _png_image(value: int = 80) -> np.ndarray:
    image = np.full((80, 120, 3), value, dtype=np.uint8)
    cv2.rectangle(image, (10, 10), (100, 60), (value + 20, value, value), -1)
    return image


def _png_bytes(value: int = 80) -> bytes:
    ok, buf = cv2.imencode(".png", _png_image(value))
    assert ok
    return buf.tobytes()


# ---- StopController ----

def test_stop_controller_first_trigger_wins():
    stop = StopController()
    assert stop.trigger("first")
    assert stop.triggered()
    assert stop.reason == "first"
    assert not stop.trigger("second")   # 幂等：重复触发被忽略
    assert stop.reason == "first"


def test_stop_controller_wait_returns_after_trigger():
    stop = StopController()
    stop.trigger("gone")
    assert stop.wait(timeout_s=0.1)


# ---- FrameHealthAnalyzer（从 WebPreviewPoller 迁移的回归）----

def test_analyzer_marks_black_frame_invalid():
    analyzer = FrameHealthAnalyzer()
    frame = Frame(time.time() * 1000, np.zeros((80, 120, 3), dtype=np.uint8))
    health = analyzer.analyze(frame)
    assert not health.ok
    assert health.reason == "疑似黑屏"


def test_analyzer_marks_valid_frame_and_frame_diff():
    analyzer = FrameHealthAnalyzer()
    first = analyzer.analyze(Frame(time.time() * 1000, _png_image()))
    second = analyzer.analyze(Frame(time.time() * 1000, _png_image(100)))
    assert first.ok and second.ok
    assert first.metrics["frame_diff"] is None
    assert second.metrics["frame_diff"] > 0


# ---- 双通道 poller 的 _query ----

class FakeAsyncLocator:
    def __init__(self, png: bytes | None = None, error: Exception | None = None):
        self._png = png
        self._error = error

    async def screenshot(self):
        if self._error is not None:
            raise self._error
        return self._png


class FakeAsyncPage:
    def __init__(self, locator: FakeAsyncLocator):
        self._locator = locator

    def locator(self, selector: str):
        self.selector = selector
        return self._locator


def test_preview_frame_poller_query_returns_valid_health():
    page = FakeAsyncPage(FakeAsyncLocator(_png_bytes()))
    poller = PreviewFramePoller(runtime=None, async_page=page)
    health = asyncio.run(poller._query())
    assert health.ok
    assert health.reason == "画面有效"
    assert page.selector == MEDIA_PLAYER
    assert poller.store.snapshot() == []   # query 不直接入 store（Poller 负责）


def test_preview_frame_poller_query_raises_on_screenshot_failure():
    page = FakeAsyncPage(FakeAsyncLocator(error=RuntimeError("元素不存在")))
    poller = PreviewFramePoller(runtime=None, async_page=page)
    with pytest.raises(RuntimeError, match="元素不存在"):
        asyncio.run(poller._query())


class FakeSyncSource:
    """FrameSource 协议桩：capture 返回预置帧。"""

    def __init__(self, frame: Frame):
        self._frame = frame

    def start(self):
        pass

    def stop(self):
        pass

    def capture(self) -> Frame:
        return self._frame


def test_rtsp_frame_poller_query_returns_valid_health():
    source = FakeSyncSource(Frame(time.time() * 1000, _png_image(), "rtsp"))
    poller = RtspFramePoller(runtime=None, source=source)
    health = asyncio.run(poller._query())
    assert health.ok
    assert health.frame.source == "rtsp"


# ---- 窗口判定与触发 ----

def _feed(store: PreviewFrameStore, count: int, *, ok: bool):
    now = time.time() * 1000
    for index in range(count):
        store.append(PreviewFrameHealth(
            now - (count - index), ok, "画面有效" if ok else "疑似黑屏"))


def test_watchdog_window_judges_by_valid_count():
    page_store = PreviewFrameStore(keep_frames=50)
    rtsp_store = PreviewFrameStore(keep_frames=50)
    watchdog = PreviewWatchdog(
        page_store, rtsp_store, stop=StopController(),
        window_ms=20000, min_valid_in_window=3, consecutive_windows=2)
    _feed(page_store, 5, ok=False)
    _feed(rtsp_store, 5, ok=True)
    verdict = watchdog._judge_window(time.time() * 1000)
    assert not verdict.page_ok and verdict.page_valid == 0
    assert verdict.rtsp_ok and verdict.rtsp_valid == 5
    assert "页面无图但 RTSP 有图" in verdict.diagnose()


def test_watchdog_window_ok_when_enough_valid_samples():
    page_store = PreviewFrameStore(keep_frames=50)
    watchdog = PreviewWatchdog(
        page_store, None, stop=StopController(), window_ms=20000,
        min_valid_in_window=3, consecutive_windows=2)
    _feed(page_store, 3, ok=True)
    _feed(page_store, 2, ok=False)
    verdict = watchdog._judge_window(time.time() * 1000)
    assert verdict.page_ok
    assert "预览正常" in verdict.diagnose()
    assert verdict.rtsp_ok is None   # 无 RTSP 通道


async def _run_with_timeout(coro, timeout_s: float = 5.0):
    """带兜底超时执行看门狗循环（触发停止后 run_forever 自然返回）。"""
    try:
        await asyncio.wait_for(coro, timeout=timeout_s)
    except TimeoutError:
        raise AssertionError("watchdog 未在预期窗口数内触发停止")


def test_watchdog_triggers_after_consecutive_windows_and_closes_page(tmp_path):
    page_store = PreviewFrameStore(keep_frames=50)
    _feed(page_store, 3, ok=False)   # 判定前就绪：窗口内全坏样本
    stop = StopController()
    closed = []

    async def close_page():
        closed.append(True)

    watchdog = PreviewWatchdog(
        page_store, None, stop=stop, close_page=close_page,
        window_ms=200, min_valid_in_window=3,
        consecutive_windows=2, warmup_windows=0,
        evidence_root=tmp_path)
    asyncio.run(_run_with_timeout(watchdog.run_forever()))
    assert stop.triggered()
    assert closed == [True]
    assert "预览无图" in stop.reason
    assert watchdog.latest_verdict is not None
    # verdict.missed_windows 为“判定前计数”：触发窗口（第 2 个无图窗口）
    # 的 verdict 计数为 1（首个无图窗口），加本窗口即连续 2 个
    assert watchdog.latest_verdict.missed_windows == 1


def test_watchdog_warmup_skips_first_windows():
    page_store = PreviewFrameStore(keep_frames=50)
    _feed(page_store, 3, ok=False)
    stop = StopController()
    closed = []

    async def close_page():
        closed.append(True)

    watchdog = PreviewWatchdog(
        page_store, None, stop=stop, close_page=close_page,
        window_ms=50, min_valid_in_window=3,
        consecutive_windows=1, warmup_windows=1)
    # 只跑 1.2 个窗口：首个无图窗口被 warmup 吸收，不触发停止
    with pytest.raises(AssertionError, match="未在预期窗口数内"):
        asyncio.run(_run_with_timeout(watchdog.run_forever(), timeout_s=0.06))
    assert not stop.triggered()
    assert closed == []
