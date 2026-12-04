# -*- coding: utf-8 -*-
"""视觉断言：组合 core.vision 算子结果与配置阈值。"""

from core.vision.analyzers import AnalyzerResult


def assert_analyzer_passed(result: AnalyzerResult, *,
                            evidence: str = "") -> None:
    """断言算子结果达标；无有效判定或未达标时附上指标与证据路径。"""
    if result.passed is None:
        raise AssertionError(
            f"[{result.name}] 无有效判定: {result.details}")
    if not result.passed:
        raise AssertionError(
            f"[{result.name}] 视觉断言未达标: {result.metrics} "
            f"证据: {evidence or '无'}")
