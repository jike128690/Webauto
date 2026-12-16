"""ROI 裁剪与稳健指标：亮度中位数/分位数/均值、帧差等通用统计。

ROI 用归一化坐标（0~1）定义（具名 ROI 来自 config 的 roi 段），
应避开死黑区、强反光过曝区及页面 HUD/控件遮挡区。
"""

from collections.abc import Mapping
from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class Roi:
    """归一化 ROI 区域：x/y/w/h 均为 0~1 相对画面比例。"""

    x: float
    y: float
    w: float
    h: float

    def to_pixels(self, width: int, height: int) -> tuple[int, int, int, int]:
        """换算为像素坐标 (px, py, pw, ph)。"""
        px = int(self.x * width)
        py = int(self.y * height)
        return px, py, max(1, int(self.w * width)), max(1, int(self.h * height))


def resolve_roi(name: str, rois: Mapping[str, Roi]) -> Roi:
    """按具名 ROI 取区域定义（未定义时报 KeyError 并列出可用名）。"""
    try:
        return rois[name]
    except KeyError:
        raise KeyError(f"未定义的具名 ROI: {name}(可用: {sorted(rois)})") from None


def crop(image: np.ndarray, roi: Roi) -> np.ndarray:
    """裁剪 ROI 区域图像。"""
    h, w = image.shape[:2]
    px, py, pw, ph = roi.to_pixels(w, h)
    return image[py : py + ph, px : px + pw]


def to_gray(image: np.ndarray) -> np.ndarray:
    """转灰度（已是单通道则原样返回）。"""
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image


@dataclass(frozen=True)
class LuminanceStats:
    """ROI 亮度稳健统计（单通道灰度，0~255）。"""

    mean: float
    median: float
    p05: float
    p95: float
    std: float

    @classmethod
    def of(cls, image: np.ndarray) -> "LuminanceStats":
        """对 ROI 灰度图计算均值/中位数/分位数/标准差。"""
        gray = to_gray(image)
        p05, median, p95 = np.percentile(gray, (5, 50, 95))
        return cls(
            mean=float(gray.mean()),
            median=float(median),
            p05=float(p05),
            p95=float(p95),
            std=float(gray.std()),
        )


def luminance_stats(image: np.ndarray) -> LuminanceStats:
    """计算 ROI 灰度的均值/中位数/分位数/标准差。"""
    return LuminanceStats.of(image)


def frame_diff(a: np.ndarray, b: np.ndarray) -> float:
    """两帧平均绝对差（灰度），用于过渡检测/冻结检测。"""
    ga = to_gray(a).astype(np.float32)
    gb = to_gray(b).astype(np.float32)
    return float(np.abs(ga - gb).mean())
