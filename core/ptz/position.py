# -*- coding: utf-8 -*-
"""云台位置数据模型：一次接口采样（原生读数）。

不做任何跨轴/跨采样计算：线性相减在环绕坐标（pan/tilt 各 360° 圆）下会产生
+340° 这类假位移，差值一律走 kinematics.PtzKinematics 的换算/判定方法。
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class PtzPosition:
    """一次云台位置采样（接口原生读数，物理含义见 PtzKinematics）。

    原生单位换算：1° = 100 原生单位（0.01°/单位）；
      pan  水平，0~36000 对应 0~360°（环绕）；
      tilt 俯仰，垂直整圆 0~36000（0°=水平、上仰为正：上仰 0~9000 即 0~+90°，
           下俯以圆周角表示，机械下限为下俯 30°=33000）；
      zoom 变倍原生读数，0~16384 对应实际倍数 1~25（换算见
           PtzKinematics.zoom_factor；倍率不是角度，不能用 delta_deg 判断）。
    timestamp_ms 为采样时间戳（毫秒，与浏览器动作打标/采帧时间戳同一时钟）。
    """

    pan: float
    tilt: float
    zoom: float
    timestamp_ms: float | None = None
