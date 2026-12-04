# -*- coding: utf-8 -*-
"""视觉分析算子协议：输入按窗口对齐的帧，输出结构化指标结果。"""

from dataclasses import dataclass, field
from typing import Any, Protocol

from ..frame_window import FrameSample


@dataclass
class AnalyzerResult:
    """算子输出：name=算子名，passed=是否达标（None=无有效判定），
    metrics=结构化指标，details=补充说明/原因。"""

    name: str
    passed: bool | None
    metrics: dict[str, Any] = field(default_factory=dict)
    details: dict[str, Any] = field(default_factory=dict)


class Analyzer(Protocol):
    """算子协议：run(按窗口分组的帧) -> AnalyzerResult。

    后续扩展曝光/白平衡/区域图像比对等算子时，实现本协议即可。
    """

    name: str

    def run(self, frames_by_window: dict[str, list[FrameSample]]
            ) -> AnalyzerResult:
        """对按窗口对齐的帧序列做分析，输出结构化结果。"""
        ...
