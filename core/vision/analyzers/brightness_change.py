# -*- coding: utf-8 -*-
"""时序亮度变化算子：对比基线窗与稳态窗的 ROI 亮度差 ΔL 及趋势。"""

from statistics import median

from ..frame_window import FrameSample
from ..roi_metrics import Roi, crop, luminance_stats
from .base import AnalyzerResult


class BrightnessChangeAnalyzer:
    """稳态差值判定：|ΔL| = |稳态中位亮度 - 基线中位亮度| >= 阈值 视为变化达标。

    结合趋势（ΔL 正负方向）输出指标，不死卡单一绝对亮度值；
    典型场景：调节光圈 -> 验证画面亮度变化。
    """

    name = "brightness_change"

    def __init__(self, roi: Roi, *, min_delta: float):
        """roi=统计区域（具名 ROI 解析后传入），min_delta=ΔL 达标下限。"""
        self.roi = roi
        self.min_delta = min_delta

    def run(self, frames_by_window: dict[str, list[FrameSample]]
            ) -> AnalyzerResult:
        """对比基线窗与稳态窗的 ROI 中位亮度，输出 ΔL 与达标判定。"""
        baseline = [f for f in frames_by_window.get("baseline", [])
                   if f.image is not None]
        steady = [f for f in frames_by_window.get("steady", [])
                  if f.image is not None]
        if not baseline or not steady:
            return AnalyzerResult(
                self.name, None,
                metrics={"baseline_frames": len(baseline),
                         "steady_frames": len(steady)},
                details={"reason": "基线/稳态窗口有效帧不足"})

        base_med = median(luminance_stats(crop(f.image, self.roi)).median
                          for f in baseline)
        steady_med = median(luminance_stats(crop(f.image, self.roi)).median
                            for f in steady)
        delta = steady_med - base_med
        return AnalyzerResult(
            self.name,
            passed=abs(delta) >= self.min_delta,
            metrics={"baseline_median": base_med, "steady_median": steady_med,
                     "delta_l": delta, "min_delta": self.min_delta,
                     "baseline_frames": len(baseline),
                     "steady_frames": len(steady)},
            details={"trend": "变亮" if delta > 0 else "变暗"})
