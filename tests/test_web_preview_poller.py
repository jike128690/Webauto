import time

import cv2
import numpy as np

from devices.web_preview import WebPreviewPoller
from devices.web_preview import PreviewFrameHealth, PreviewFrameStaleError, PreviewFrameStore
from media.base import Frame, FrameSource
from media.screenshot_source import ScreenshotFrameSource


class SequenceSource(FrameSource):
    def __init__(self, images):
        self.images = iter(images)

    def start(self):
        pass

    def stop(self):
        pass

    def capture(self):
        return Frame(time.time() * 1000, next(self.images), "test")


def _png_image(value: int = 80) -> np.ndarray:
    image = np.full((80, 120, 3), value, dtype=np.uint8)
    cv2.rectangle(image, (10, 10), (100, 60), (value + 20, value, value), -1)
    return image


def test_preview_poller_accepts_consecutive_valid_frames():
    poller = WebPreviewPoller(
        source=SequenceSource([_png_image(), _png_image(100)]),
        interval_ms=1,
        store=PreviewFrameStore(keep_frames=2),
    )
    result = poller.wait_until_ready(timeout_ms=100, consecutive=2)
    assert result.ok
    assert result.metrics["width"] == 120
    assert len(poller.store.snapshot()) == 2


def test_preview_poller_defaults_to_media_player_element():
    """预览链路默认只截 #rtc_media_player 元素；selector=None 保留整页路径。"""
    poller = WebPreviewPoller(page=object())
    assert isinstance(poller.source, ScreenshotFrameSource)
    assert poller.source.selector == "#rtc_media_player"

    full_page = WebPreviewPoller(page=object(), selector=None)
    assert full_page.source.selector is None


def test_preview_poller_rejects_black_frame():
    poller = WebPreviewPoller(
        source=SequenceSource([np.zeros((80, 120, 3), dtype=np.uint8)]),
        interval_ms=1,
    )
    result = poller.sample_once()
    assert not result.ok
    assert result.reason == "疑似黑屏"
    assert poller.store.stale


def test_preview_poller_timeout_contains_last_reason():
    poller = WebPreviewPoller(
        source=SequenceSource([np.zeros((80, 120, 3), dtype=np.uint8)] * 10),
        interval_ms=1,
    )
    try:
        poller.wait_until_ready(timeout_ms=10, consecutive=2)
    except TimeoutError as exc:
        assert "疑似黑屏" in str(exc)
    else:
        raise AssertionError("expected TimeoutError")


def test_preview_frame_store_defaults_to_latest_only():
    store = PreviewFrameStore()
    store.append(PreviewFrameHealth(time.time() * 1000 - 100, True, "画面有效"))
    store.append(PreviewFrameHealth(time.time() * 1000, True, "画面有效"))
    assert len(store.snapshot()) == 1


def test_preview_frame_store_keeps_configured_history():
    store = PreviewFrameStore(keep_frames=2)
    for _ in range(3):
        store.append(PreviewFrameHealth(time.time() * 1000, True, "画面有效"))
    assert len(store.snapshot()) == 2


def test_preview_frame_store_freshness_checks_age_and_stale():
    store = PreviewFrameStore()
    store.append(PreviewFrameHealth(time.time() * 1000 - 100, True, "画面有效"))
    assert store.is_fresh(1000)
    assert not store.is_fresh(0)
    try:
        store.latest(max_age_ms=0)
    except PreviewFrameStaleError as exc:
        assert "最新截图已" in str(exc)
    else:
        raise AssertionError("expected stale error for expired frame")
    store.mark_stale("截图采集失败")
    assert not store.is_fresh(1000)


def test_preview_frame_store_rejects_negative_max_age():
    store = PreviewFrameStore()
    try:
        store.is_fresh(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
