# -*- coding: utf-8 -*-
"""语义化断言层：组合 core 结构化指标与配置阈值，失败时抛 AssertionError。"""

from .ptz import assert_ptz_moved, assert_ptz_stopped
from .vision import assert_analyzer_passed

__all__ = ["assert_ptz_moved", "assert_ptz_stopped", "assert_analyzer_passed"]
