# -*- coding: utf-8 -*-
"""云台坐标换算与运动学：接口原生读数 <-> 物理量，环绕(wrap)感知的带符号位移。

物理坐标系（设备规格）：
  - 角度：1° = 100 原生单位（0.01°/单位）；
  - 水平 pan：一周 360° 对应原生 0~36000，环绕（359.99° 之后回到 0°）；
  - 俯仰 tilt：垂直整圆 360° 对应原生 0~36000（0°=水平，向上为正）；
    上仰区间 0~+90° 对应原生 0~9000（9000 即上仰上限，实测按键 3 秒精确停在此值）；
    下俯以圆周角表示，机械下限为下俯 30°（原生 33000=360−30），
    实测 34911 即下俯 10.89°（带符号角度见 tilt_signed_deg）。
  - 变倍 zoom：原生读数 0~16384 对应实际倍数 1~25（线性标定），
    放大=读数增大、缩小=读数减小；变倍不环绕，不做最短路径折算。
    放大/缩小与幅度判定以**原生读数增量**为准，实际倍数只按线性关系折算展示。

因此角度轴不能直接做线性相减：跨 0/36000 边界时会得到 +358° 之类的假位移。
所有角度位移一律取“环绕最短路径”的带符号角度（范围 -周期/2 ~ +周期/2）。
"""

import math
from dataclasses import dataclass

from .position import PtzPosition

PAN = "pan"
TILT = "tilt"
ZOOM = "zoom"


@dataclass(frozen=True)
class PtzKinematics:
    """原生读数与物理量（角度/倍数）的换算关系（默认值即设备规格，可由 config 覆盖）。"""

    raw_per_deg: float = 100.0        # 1° = 100 原生单位
    pan_wrap_deg: float = 360.0       # 水平一周 360°
    tilt_wrap_deg: float = 360.0      # 俯仰垂直整圆 360°（0°=水平，上仰为正）
    tilt_up_limit_deg: float = 90.0   # 上仰上限 90°（原生 9000）
    tilt_down_limit_deg: float = 30.0  # 下俯下限（水平以下 30°，原生 33000）
    zoom_raw_max: float = 16384.0     # 变倍原生读数上限（0 为最小倍数）
    zoom_factor_min: float = 1.0      # 原生 0 对应的实际倍数
    zoom_factor_max: float = 25.0     # 原生 16384 对应的实际倍数

    @property
    def pan_wrap_raw(self) -> float:
        """水平环绕周期（原生单位）。"""
        return self.pan_wrap_deg * self.raw_per_deg

    @property
    def tilt_wrap_raw(self) -> float:
        """俯仰环绕周期（原生单位）。"""
        return self.tilt_wrap_deg * self.raw_per_deg

    @property
    def tilt_up_limit_raw(self) -> float:
        """上仰上限（原生单位）。"""
        return self.tilt_up_limit_deg * self.raw_per_deg

    @property
    def tilt_down_limit_raw(self) -> float:
        """下俯下限（原生单位；圆周角 = 整圆 − 下限角度，330° -> 33000）。"""
        return self.tilt_wrap_raw - self.tilt_down_limit_deg * self.raw_per_deg

    @property
    def zoom_factor_span(self) -> float:
        """最小倍数到最大倍数的跨度（25x 机型为 24）。"""
        return self.zoom_factor_max - self.zoom_factor_min

    def zoom_factor(self, raw: float) -> float:
        """变倍原生读数 -> 实际倍数（0 -> 1x、16384 -> 25x，线性标定）。

        读数超出 0~16384 时按端点钳制，避免越界读数换算出负倍数。
        该倍数仅用于日志/证据的可读展示与线性折算；放大/缩小与幅度判定
        一律以原生 Z 增量（zoom_delta_raw）为准（见 compliance.check_zoom）。
        """
        if self.zoom_raw_max <= 0 or self.zoom_factor_span <= 0:
            return self.zoom_factor_min
        ratio = min(max(raw, 0.0), self.zoom_raw_max) / self.zoom_raw_max
        return self.zoom_factor_min + ratio * self.zoom_factor_span

    def zoom_raw_for(self, factor: float) -> float:
        """实际倍数 -> 变倍原生读数（zoom_factor 的逆换算，用于标定/回放）。"""
        if self.zoom_factor_span <= 0:
            return 0.0
        ratio = (factor - self.zoom_factor_min) / self.zoom_factor_span
        return min(max(ratio, 0.0), 1.0) * self.zoom_raw_max

    def to_deg(self, raw: float) -> float:
        """原生读数 -> 角度（不做环绕归一）。"""
        return raw / self.raw_per_deg

    def pan_deg(self, pos: PtzPosition) -> float:
        """水平角度（0~360°，已归一）。"""
        return (pos.pan % self.pan_wrap_raw) / self.raw_per_deg

    def tilt_deg(self, pos: PtzPosition) -> float:
        """俯仰圆周角（0~360°，已归一；带符号角度用 tilt_signed_deg）。"""
        return (pos.tilt % self.tilt_wrap_raw) / self.raw_per_deg

    def tilt_signed_deg(self, pos: PtzPosition) -> float:
        """俯仰带符号角度（−180°~+180°；0°=水平，上仰为正、下俯为负）。

        圆周角超过 180°（下俯区间）折为负角：
        197 -> +1.97°、9000 -> +90°、33000 -> −30°、34911 -> −10.89°。
        """
        circle = (pos.tilt % self.tilt_wrap_raw) / self.raw_per_deg
        if circle > self.tilt_wrap_deg / 2:
            return circle - self.tilt_wrap_deg
        return circle

    def _signed_wrap(self, delta_raw: float, wrap_raw: float) -> float:
        """把原始差值折算为环绕最短路径的带符号差值（原生单位）。"""
        half = wrap_raw / 2
        return (delta_raw + half) % wrap_raw - half

    def delta_raw(self, before: PtzPosition, after: PtzPosition,
                  axis: str) -> float:
        """某轴在 after-before 的带符号原始位移（环绕最短路径，原生单位）。"""
        return {
            PAN: self._signed_wrap(after.pan - before.pan, self.pan_wrap_raw),
            TILT: self._signed_wrap(after.tilt - before.tilt, self.tilt_wrap_raw),
            ZOOM: after.zoom - before.zoom,  # 变倍是原生读数差，不环绕
        }[axis]

    def delta_deg(self, before: PtzPosition, after: PtzPosition,
                  axis: str) -> float:
        """某轴在 after-before 的带符号角度位移（越界时自动按最短路径环绕）。

        仅适用于 pan/tilt；变倍不是角度量，请用 zoom_delta_factor()。
        """
        if axis == ZOOM:
            raise ValueError("zoom 是变倍读数而非角度，请用 zoom_delta_factor()")
        return self.delta_raw(before, after, axis) / self.raw_per_deg

    def zoom_delta_raw(self, before: PtzPosition, after: PtzPosition) -> float:
        """变倍原生读数差（after-before；正=放大，负=缩小，不环绕）。"""
        return after.zoom - before.zoom

    def zoom_delta_factor(self, before: PtzPosition,
                          after: PtzPosition) -> float:
        """变倍实际倍数差（after-before；正=放大，负=缩小）。"""
        return self.zoom_factor(after.zoom) - self.zoom_factor(before.zoom)

    def zoom_headroom_raw(self, pos: PtzPosition, direction: int) -> float:
        """从当前位置沿 direction(+1 放大 / -1 缩小)到端点的剩余 Z 增量。

        以原生读数计：0 表示已顶到 16384/0 端点；变倍端点守卫与诊断按此值判定，
        不依赖倍数换算。
        """
        current = min(max(pos.zoom, 0.0), self.zoom_raw_max)
        endpoint = self.zoom_raw_max if direction > 0 else 0.0
        return max((endpoint - current) * (1 if direction > 0 else -1), 0.0)

    def zoom_headroom_factor(self, pos: PtzPosition, direction: int) -> float:
        """从当前位置沿 direction(+1 放大 / -1 缩小)到端点的剩余行程（实际倍数）。

        0 表示已顶到最大/最小倍数；供需要以“倍数”展示的诊断场景使用。
        """
        endpoint = self.zoom_factor_max if direction > 0 else self.zoom_factor_min
        distance = (endpoint - self.zoom_factor(pos.zoom))
        return max(distance * (1 if direction > 0 else -1), 0.0)

    def displacement_deg(self, before: PtzPosition,
                        after: PtzPosition) -> float:
        """水平+俯仰综合角位移（欧氏范数，用于判停/粗判定；变倍不参与）。"""
        return math.hypot(self.delta_deg(before, after, PAN),
                          self.delta_deg(before, after, TILT))

    def up_limit_distance_deg(self, pos: PtzPosition) -> float:
        """从当前位置沿上仰方向到上仰上限的正向距离（°，0 表示已在上限）。

        俯仰 360° 垂直圆：上限固定在原生 9000（上仰 +90°），
        当前位置到上限的“还能往上走多远”= (9000 - 当前读数) mod 36000。
        典型值：9000 -> 0°（已在上限）、197 -> 88.03°、
        34911（−10.89°）-> 100.89°、33000（下俯下限）-> 120°。
        """
        delta_raw = (self.tilt_up_limit_raw
                     - (pos.tilt % self.tilt_wrap_raw)) % self.tilt_wrap_raw
        return delta_raw / self.raw_per_deg

    def down_limit_distance_deg(self, pos: PtzPosition) -> float:
        """从当前位置沿下俯方向到下俯下限的正向距离（°，0 表示已在下限）。

        俯仰 360° 垂直圆：下限固定在原生 33000（下俯 −30°，圆周角 330°），
        当前位置到下限的“还能往下走多远”= (当前读数 - 33000) mod 36000。
        典型值：33000 -> 0°（已在下限）、197 -> 31.97°、
        34911（−10.89°）-> 19.11°、9000（上仰上限）-> 120°。
        """
        delta_raw = ((pos.tilt % self.tilt_wrap_raw)
                     - self.tilt_down_limit_raw) % self.tilt_wrap_raw
        return delta_raw / self.raw_per_deg

    def describe(self, pos: PtzPosition) -> str:
        """位置的可读描述：角度 + 原始读数 + 变倍实际倍数（日志/证据复用）。"""
        return (f"pan={self.pan_deg(pos):.2f}°({pos.pan:.0f}) "
                f"tilt={self.tilt_signed_deg(pos):+.2f}°({pos.tilt:.0f}) "
                f"zoom={pos.zoom:.0f}({self.zoom_factor(pos.zoom):.2f}x)")
