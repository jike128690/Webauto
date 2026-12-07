# -*- coding: utf-8 -*-
"""画质指标算子：亮度/对比度/饱和度/色相/锐度/色彩丰富度 + 前后差分与阈值判定。

把 media 帧源（RTSP / 页面截图）来的 BGR 帧变成可比较的指标，
用于“设置改完，画面是否真的变了”的端到端验证。
注意：画面指标只能证明“画面变了”，证明不了“参数值写成了目标值”；
参数值请以设备接口/页面控件读回为准（两层验证互补，见 client/ 与 assertions/）。

指标定义（在 ROI 内、BGR uint8 图像上计算）：
    brightness          灰度均值(0~255)，整体明暗
    brightness_median   灰度中位数，抗过曝/死黑区域影响
    contrast            灰度标准差，直方图展开程度
    saturation          HSV 的 S 通道均值(0~255)
    hue_deg             S 加权的色相环均值(0~360)；灰度画面不可靠
    sharpness           Laplacian 方差，对焦/锐化变化敏感（同分辨率同场景可比）
    colorfulness        Hasler-Süsstrunk 色彩丰富度
"""

from collections.abc import Sequence
from dataclasses import dataclass, fields

import cv2
import numpy as np

from .roi_metrics import Roi, crop


@dataclass(frozen=True)
class ImageMetrics:
    """一帧（或一个时间窗聚合后）的画质指标。"""

    brightness: float
    brightness_median: float
    contrast: float
    saturation: float
    hue_deg: float
    sharpness: float
    colorfulness: float


def measure(image: np.ndarray, *, roi: Roi | None = None) -> ImageMetrics:
    """测量单帧画质指标；roi=None 时用整幅画面。"""
    patch = crop(image, roi) if roi is not None else image
    gray = (cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY)
            if patch.ndim == 3 else patch)

    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
    saturation = float(hsv[..., 1].mean())

    # 色相是环形量：S 加权求 sin/cos 均值再反算角度，避免灰度像素干扰
    radians = np.deg2rad(hsv[..., 0].astype(np.float32) * 2.0)  # OpenCV H: 0~179 -> 0~360°
    weight = hsv[..., 1].astype(np.float32)
    cos_sum = float(np.mean(np.cos(radians) * weight))
    sin_sum = float(np.mean(np.sin(radians) * weight))
    hue_deg = (float(np.degrees(np.arctan2(sin_sum, cos_sum)) % 360)
               if abs(cos_sum) + abs(sin_sum) > 1e-6 else 0.0)

    blue, green, red = (patch[..., 0].astype(np.float32),
                        patch[..., 1].astype(np.float32),
                        patch[..., 2].astype(np.float32))
    rg = red - green
    yb = 0.5 * (red + green) - blue
    colorfulness = float(
        np.sqrt(rg.std() ** 2 + yb.std() ** 2)
        + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))

    return ImageMetrics(
        brightness=float(gray.mean()),
        brightness_median=float(np.median(gray)),
        contrast=float(gray.std()),
        saturation=saturation,
        hue_deg=hue_deg,
        sharpness=float(cv2.Laplacian(gray.astype(np.float32), cv2.CV_32F).var()),
        colorfulness=colorfulness,
    )


def measure_frames(images: Sequence[np.ndarray], *,
                   roi: Roi | None = None) -> list[ImageMetrics]:
    """逐帧测量（同一 ROI）。"""
    return [measure(image, roi=roi) for image in images]


def aggregate(metrics: Sequence[ImageMetrics]) -> ImageMetrics:
    """把时间窗内多帧指标按字段取中位数，抑制抖动/瞬时过渡帧。"""
    if not metrics:
        raise ValueError("metrics 为空，无法聚合")
    values = {field.name: float(np.median(
        [getattr(item, field.name) for item in metrics]))
        for field in fields(ImageMetrics)}
    return ImageMetrics(**values)


@dataclass(frozen=True)
class MetricsDelta:
    """前后两组的指标差（after - before），锐度/对比度类给百分比更直观。"""

    brightness: float
    contrast: float
    saturation: float
    hue_deg: float
    sharpness_pct: float
    colorfulness: float


def _hue_diff(before_deg: float, after_deg: float) -> float:
    """色相差的最小环绕角（-180~180）。"""
    return ((after_deg - before_deg + 180) % 360) - 180


def metrics_delta(before: ImageMetrics, after: ImageMetrics) -> MetricsDelta:
    """计算前后指标差（锐度用相对百分比，其余用绝对差）。"""
    sharpness_pct = ((after.sharpness - before.sharpness) / before.sharpness * 100
                     if before.sharpness else 0.0)
    return MetricsDelta(
        brightness=after.brightness - before.brightness,
        contrast=after.contrast - before.contrast,
        saturation=after.saturation - before.saturation,
        hue_deg=_hue_diff(before.hue_deg, after.hue_deg),
        sharpness_pct=sharpness_pct,
        colorfulness=after.colorfulness - before.colorfulness,
    )


@dataclass(frozen=True)
class QualityThresholds:
    """判定“变化是否显著”的阈值；默认值按无线噪声场景标定，可按设备实测调整。

    与 config.yaml 的 thresholds.vision.brightness_delta_min(5.0) 保持一致；
    其余项目前是经验值，等真实设备标定后再迁入 config。
    """

    brightness: float = 5.0
    contrast: float = 2.0
    saturation: float = 3.0
    hue_deg: float = 8.0
    sharpness_pct: float = 10.0
    colorfulness: float = 3.0


def detect_changes(delta: MetricsDelta,
                   thresholds: QualityThresholds | None = None) -> dict[str, bool]:
    """逐指标判断是否发生显著变化（只看幅度；方向由用例层按期望符号核对）。"""
    limits = thresholds or QualityThresholds()
    return {
        "brightness": abs(delta.brightness) >= limits.brightness,
        "contrast": abs(delta.contrast) >= limits.contrast,
        "saturation": abs(delta.saturation) >= limits.saturation,
        "hue_deg": abs(delta.hue_deg) >= limits.hue_deg,
        "sharpness_pct": abs(delta.sharpness_pct) >= limits.sharpness_pct,
        "colorfulness": abs(delta.colorfulness) >= limits.colorfulness,
    }
