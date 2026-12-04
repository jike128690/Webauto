# -*- coding: utf-8 -*-
"""可扩展视觉分析算子：实现 base.Analyzer 协议即可接入断言层。"""

from .base import Analyzer, AnalyzerResult
from .brightness_change import BrightnessChangeAnalyzer
from .freeze_detection import FreezeDetectionAnalyzer

__all__ = ["Analyzer", "AnalyzerResult", "BrightnessChangeAnalyzer",
           "FreezeDetectionAnalyzer"]
