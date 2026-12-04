# -*- coding: utf-8 -*-
"""冻结检测算子：稳态窗内相邻帧差持续低于阈值，判定画面冻结/卡顿。"""

from ..frame_window import FrameSample
from ..roi_metrics import frame_diff
from .base import AnalyzerResult


class FreezeDetectionAnalyzer:
    """连续帧差判定：稳态窗口平均相邻帧差 < 阈值 视为画面无变化（疑似冻结）。

    passed=True 表示画面在正常更新（未冻结）。
    """

    name = "freeze_detection"

    def __init__(self, *, max_mean_diff: float = 1.0):
        """max_mean_diff=判定冻结的相邻帧差均值上限（灰度 0~255）。"""
        self.max_mean_diff = max_mean_diff

    def run(self, frames_by_window: dict[str, list[FrameSample]]
            ) -> AnalyzerResult:
        """统计稳态窗口相邻帧差的均值，输出画面是否在更新。"""
        steady = [f for f in frames_by_window.get("steady", [])
                  if f.image is not None]
        diffs = [frame_diff(a.image, b.image)
                 for a, b in zip(steady, steady[1:])]
        if len(diffs) < 2:
            return AnalyzerResult(self.name, None,
                                   details={"reason": "稳态窗口有效帧对不足"})
        mean_diff = sum(diffs) / len(diffs)
        return AnalyzerResult(
            self.name,
            passed=mean_diff >= self.max_mean_diff,
            metrics={"mean_frame_diff": mean_diff,
                     "max_mean_diff": self.max_mean_diff,
                     "frame_pairs": len(diffs)},
            details={"verdict": "画面更新" if mean_diff >= self.max_mean_diff
                                else "疑似冻结"})
