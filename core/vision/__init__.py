# -*- coding: utf-8 -*-
"""视觉核心能力：时间窗切分与帧对齐、ROI 稳健指标、证据留存、可扩展算子。"""

from .evidence import EvidenceStore
from .frame_window import FrameSample, TimeWindow, build_windows, split_frames
from .image_quality import (ImageMetrics, MetricsDelta, QualityThresholds,
                            aggregate, detect_changes, measure, measure_frames,
                            metrics_delta)
from .roi_metrics import LuminanceStats, Roi, crop, frame_diff, luminance_stats

__all__ = ["EvidenceStore", "FrameSample", "TimeWindow", "build_windows",
           "split_frames", "ImageMetrics", "MetricsDelta", "QualityThresholds",
           "aggregate", "detect_changes", "measure", "measure_frames",
           "metrics_delta", "LuminanceStats", "Roi", "crop", "frame_diff",
           "luminance_stats"]
