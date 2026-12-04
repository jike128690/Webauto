# -*- coding: utf-8 -*-
"""按时间戳切分时间窗口、帧采样与对齐。

围绕动作起止时间戳（t_start/t_end，来自 browser 层 action_mark）生成
三段窗口：baseline（动作前基线）/ transition（动作过渡）/ steady（动作后稳定），
连续帧按时间戳落入窗口，窗口外的帧不参与统计，
规避调节延迟或自动曝光/增益补偿带来的瞬时误判。
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np

WindowKind = Literal["baseline", "transition", "steady"]


@dataclass(frozen=True)
class TimeWindow:
    """半开区间 [start_ms, end_ms) 的时间窗口。"""

    kind: WindowKind
    start_ms: float
    end_ms: float

    def contains(self, timestamp_ms: float) -> bool:
        """时间戳是否落入本窗口。"""
        return self.start_ms <= timestamp_ms < self.end_ms


@dataclass(frozen=True)
class FrameSample:
    """一帧采样：图像 + 时间戳（毫秒，与动作打标同一时钟）。"""

    timestamp_ms: float
    image: np.ndarray | None = None
    tag: str = ""


def build_windows(action_start_ms: float, action_end_ms: float, *,
                  baseline_ms: float, steady_ms: float) -> list[TimeWindow]:
    """由动作起止时间戳生成 baseline/transition/steady 三段窗口。"""
    return [
        TimeWindow("baseline", action_start_ms - baseline_ms, action_start_ms),
        TimeWindow("transition", action_start_ms, action_end_ms),
        TimeWindow("steady", action_end_ms, action_end_ms + steady_ms),
    ]


def split_frames(frames: Iterable[FrameSample],
                 windows: Sequence[TimeWindow]
                 ) -> Mapping[str, list[FrameSample]]:
    """把连续帧按时间戳对齐到各窗口（每帧只归入首个命中的窗口）。"""
    grouped: dict[str, list[FrameSample]] = {w.kind: [] for w in windows}
    for frame in frames:
        for window in windows:
            if window.contains(frame.timestamp_ms):
                grouped[window.kind].append(frame)
                break
    return grouped
