# -*- coding: utf-8 -*-
"""云台位置模型：前后差值与综合偏移量计算（纯逻辑，不碰协议）。"""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class PtzPosition:
    """一次云台位置采样。

    pan/tilt 单位为度，zoom 为变倍倍率；timestamp_ms 为采样时间戳
    （毫秒，与浏览器动作打标/采帧时间戳使用同一时钟）。
    """

    pan: float
    tilt: float
    zoom: float
    timestamp_ms: float | None = None

    def diff(self, other: "PtzPosition") -> "PtzDiff":
        """计算 other - self 的三轴差值。"""
        return PtzDiff(pan=other.pan - self.pan,
                       tilt=other.tilt - self.tilt,
                       zoom=other.zoom - self.zoom)


@dataclass(frozen=True)
class PtzDiff:
    """云台位置差值：水平/俯仰单位为度，变倍为倍率差。"""

    pan: float
    tilt: float
    zoom: float

    @property
    def magnitude_deg(self) -> float:
        """水平+俯仰的综合偏移量（度，欧氏距离）；变倍不参与。"""
        return math.hypot(self.pan, self.tilt)
