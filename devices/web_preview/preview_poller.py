"""网页预览截图轮询器（第一版：由持有 Playwright Page 的线程同步驱动）。"""

import time
from collections.abc import Callable

import cv2
import numpy as np

from media.base import Frame, FrameSource
from media.screenshot_source import ScreenshotFrameSource

from .preview_frame_store import PreviewFrameStore
from .preview_poller_types import PreviewFrameHealth


class WebPreviewPoller:
    """截图、OpenCV 快速判定并缓存结果。

    默认只截 #rtc_media_player 视频元素（与 browser/preview/preview_page.py
    的 MEDIA_PLAYER 同值；分层上 devices 不 import browser，故各自字面量维护）；
    selector=None 保留原方式（整页截图），供诊断/全景比对复用。

    Playwright 的 Page 不是线程安全对象，因此第一版不在后台线程调用 screenshot。
    ``sample_once`` / ``wait_until_ready`` 必须在创建 Page 的线程中执行。
    """

    def __init__(
        self,
        page=None,
        *,
        source: FrameSource | None = None,
        selector: str | None = "#rtc_media_player",
        store: PreviewFrameStore | None = None,
        interval_ms: float = 500,
        min_width: int = 64,
        min_height: int = 64,
        min_non_black_ratio: float = 0.01,
        min_brightness: float = 3.0,
    ):
        if source is None and page is None:
            raise ValueError("page 与 source 至少提供一个")
        if source is not None and page is not None:
            raise ValueError("page 与 source 只能提供一个")
        if interval_ms <= 0:
            raise ValueError("interval_ms 必须为正数")
        self.source = source or ScreenshotFrameSource(page, selector=selector)
        self.store = store or PreviewFrameStore()
        self.interval_s = interval_ms / 1000
        self.min_width = min_width
        self.min_height = min_height
        self.min_non_black_ratio = min_non_black_ratio
        self.min_brightness = min_brightness
        self._previous: np.ndarray | None = None

    def sample_once(self) -> PreviewFrameHealth:
        """截图并分析一帧；采集或解码失败时返回失败结果，不向外吞掉诊断。"""
        try:
            frame = self.source.capture()
            result = self._analyze(frame)
        except Exception as exc:
            result = PreviewFrameHealth(
                timestamp_ms=time.time() * 1000,
                ok=False,
                reason=f"截图失败: {type(exc).__name__}: {exc}",
            )
            self.store.mark_stale(result.reason)
            return result
        self.store.append(result)
        return result

    def wait_until_ready(
        self,
        timeout_ms: float = 15000,
        *,
        consecutive: int = 3,
        on_sample: Callable[[PreviewFrameHealth], None] | None = None,
    ) -> PreviewFrameHealth:
        """连续获得指定数量的有效帧后返回，否则抛 TimeoutError。"""
        if timeout_ms <= 0 or consecutive < 1:
            raise ValueError("timeout_ms 必须为正数且 consecutive 至少为 1")
        deadline = time.monotonic() + timeout_ms / 1000
        passed = 0
        last: PreviewFrameHealth | None = None
        while time.monotonic() < deadline:
            last = self.sample_once()
            if on_sample is not None:
                on_sample(last)
            passed = passed + 1 if last.ok else 0
            if passed >= consecutive:
                return last
            remaining = deadline - time.monotonic()
            if remaining > 0:
                time.sleep(min(self.interval_s, remaining))
        detail = last.reason if last is not None else "尚未采到截图"
        raise TimeoutError(f"网页预览在 {timeout_ms:g}ms 内未正常出图: {detail}")

    def poll_for(self, duration_ms: float, *,
                 on_sample: Callable[[PreviewFrameHealth], None] | None = None
                 ) -> list[PreviewFrameHealth]:
        """在当前线程采样一段时间，返回本次采样结果。"""
        if duration_ms <= 0:
            raise ValueError("duration_ms 必须为正数")
        deadline = time.monotonic() + duration_ms / 1000
        results: list[PreviewFrameHealth] = []
        while time.monotonic() < deadline:
            result = self.sample_once()
            results.append(result)
            if on_sample is not None:
                on_sample(result)
            remaining = deadline - time.monotonic()
            if remaining > 0:
                time.sleep(min(self.interval_s, remaining))
        return results

    def _analyze(self, frame: Frame) -> PreviewFrameHealth:
        image = frame.image
        metrics: dict[str, float | int | bool | None] = {
            "width": int(image.shape[1]) if image.ndim >= 2 else 0,
            "height": int(image.shape[0]) if image.ndim >= 2 else 0,
        }
        if image.ndim not in (2, 3) or image.size == 0:
            return PreviewFrameHealth(frame.timestamp_ms, False, "截图为空", frame, metrics)
        height, width = image.shape[:2]
        if width < self.min_width or height < self.min_height:
            return PreviewFrameHealth(
                frame.timestamp_ms, False,
                f"截图尺寸异常: {width}x{height}", frame, metrics,
            )
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
        brightness = float(gray.mean())
        contrast = float(gray.std())
        non_black_ratio = float(np.count_nonzero(gray > 8) / gray.size)
        sharpness = float(cv2.Laplacian(gray.astype(np.float32), cv2.CV_32F).var())
        previous_diff = None
        if self._previous is not None and self._previous.shape == gray.shape:
            previous_diff = float(np.abs(gray.astype(np.float32)
                                        - self._previous.astype(np.float32)).mean())
        self._previous = gray.copy()
        metrics.update({
            "brightness": brightness,
            "contrast": contrast,
            "non_black_ratio": non_black_ratio,
            "sharpness": sharpness,
            "frame_diff": previous_diff,
        })
        if non_black_ratio < self.min_non_black_ratio:
            return PreviewFrameHealth(frame.timestamp_ms, False, "疑似黑屏", frame, metrics)
        if brightness < self.min_brightness:
            return PreviewFrameHealth(frame.timestamp_ms, False, "画面亮度过低", frame, metrics)
        return PreviewFrameHealth(frame.timestamp_ms, True, "画面有效", frame, metrics)
