# -*- coding: utf-8 -*-
"""视觉核心能力：时间窗切分与帧对齐、ROI 稳健指标、证据留存、可扩展算子。"""

from .evidence import EvidenceStore
from .frame_window import FrameSample, TimeWindow, build_windows, split_frames
from .roi_metrics import LuminanceStats, Roi, crop, frame_diff, luminance_stats

__all__ = ["EvidenceStore", "FrameSample", "TimeWindow", "build_windows",
           "split_frames", "LuminanceStats", "Roi", "crop", "frame_diff",
           "luminance_stats"]
