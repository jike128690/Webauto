import time

import cv2
import numpy as np

from devices.web_preview import WebPreviewPoller
from media.base import Frame, FrameSource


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
    )
    result = poller.wait_until_ready(timeout_ms=100, consecutive=2)
    assert result.ok
    assert result.metrics["width"] == 120
    assert len(poller.store.snapshot()) == 2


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
