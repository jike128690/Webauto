# -*- coding: utf-8 -*-
"""帧健康判定器：一帧图像 -> 可诊断的 PreviewFrameHealth。

从 WebPreviewPoller._analyze 抽出的无依赖判定逻辑（同步探针与 BRT 常驻
轮询共用，判定语义一处维护）：
    非空 -> 尺寸 -> 黑屏(非黑像素占比) -> 亮度(均值) -> 画面有效；
    metrics 附相邻帧差（画面冻结判定素材），首帧为 None。
"""

import time

import cv2
import numpy as np

from media.base import Frame
from .preview_poller_types import PreviewFrameHealth


class FrameHealthAnalyzer:
    """有状态帧健康判定：持有上一帧灰度缓存，逐帧喂入。"""

    def __init__(
        self,
        *,
        min_width: int = 64,
        min_height: int = 64,
        min_non_black_ratio: float = 0.01,
        min_brightness: float = 3.0,
    ):
        """阈值与 WebPreviewPoller 原语义一致（帧差不设阈值，只产出数值）。"""
        self.min_width = min_width
        self.min_height = min_height
        self.min_non_black_ratio = min_non_black_ratio
        self.min_brightness = min_brightness
        self._previous: np.ndarray | None = None

    def analyze(self, frame: Frame) -> PreviewFrameHealth:
        """判定一帧；frame 为 None 视为采集失败（截图链路的空帧防御）。"""
        if frame is None:
            return PreviewFrameHealth(
                time.time() * 1000, False, "截图为空", None, {})
        image = frame.image
        metrics: dict = {
            "width": int(image.shape[1]) if image.ndim >= 2 else 0,
            "height": int(image.shape[0]) if image.ndim >= 2 else 0,
        }
        if image.ndim not in (2, 3) or image.size == 0:
            return PreviewFrameHealth(
                frame.timestamp_ms, False, "截图为空", frame, metrics)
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
            return PreviewFrameHealth(
                frame.timestamp_ms, False, "疑似黑屏", frame, metrics)
        if brightness < self.min_brightness:
            return PreviewFrameHealth(
                frame.timestamp_ms, False, "画面亮度过低", frame, metrics)
        return PreviewFrameHealth(frame.timestamp_ms, True, "画面有效", frame, metrics)
