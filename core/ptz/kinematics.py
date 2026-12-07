# -*- coding: utf-8 -*-
"""云台坐标换算与运动学：接口原生读数 <-> 物理角度，环绕(wrap)感知的带符号位移。

物理坐标系（设备规格）：
  - 单位：1° = 100 原生单位（0.01°/单位）；
  - 水平 pan：一周 360° 对应原生 0~36000，环绕（359.99° 之后回到 0°）；
  - 俯仰 tilt：循环周期 330° 对应原生 0~33000，环绕；
    上仰区间 0~90° 对应原生 0~9000（9000 即上仰上限，实测按键 3 秒精确停在此值）；
    下俯区间在 330° 周期的另一端（实测原始读数可能带 33000 偏移，如 34911）。

因此不能直接做线性相减：跨 0/33000 边界时会得到 +340° 之类的假位移。
所有位移一律取“环绕最短路径”的带符号角度（范围 -周期/2 ~ +周期/2）。
"""

import math
from dataclasses import dataclass, field

from .position import PtzPosition

PAN = "pan"
TILT = "tilt"
ZOOM = "zoom"


@dataclass(frozen=True)
class PtzKinematics:
    """原生读数与物理角度的换算关系（默认值即设备规格，可由 config 覆盖）。"""

    raw_per_deg: float = 100.0        # 1° = 100 原生单位
    pan_wrap_deg: float = 360.0       # 水平一周 360°
    tilt_wrap_deg: float = 330.0      # 俯仰循环周期 330°
    tilt_up_limit_deg: float = 90.0   # 上仰上限 90°（原生 9000）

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

    def to_deg(self, raw: float) -> float:
        """原生读数 -> 角度（不做环绕归一）。"""
        return raw / self.raw_per_deg

    def pan_deg(self, pos: PtzPosition) -> float:
        """水平角度（0~360°，已归一）。"""
        return (pos.pan % self.pan_wrap_raw) / self.raw_per_deg

    def tilt_deg(self, pos: PtzPosition) -> float:
        """俯仰位置在 330° 周期内的归一角度（0~330°）。"""
        return (pos.tilt % self.tilt_wrap_raw) / self.raw_per_deg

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
            ZOOM: after.zoom - before.zoom,  # 变倍是倍率差，不环绕
        }[axis]

    def delta_deg(self, before: PtzPosition, after: PtzPosition,
                  axis: str) -> float:
        """某轴在 after-before 的带符号角度位移（越界时自动按最短路径环绕）。"""
        return self.delta_raw(before, after, axis) / self.raw_per_deg

    def displacement_deg(self, before: PtzPosition,
                        after: PtzPosition) -> float:
        """水平+俯仰综合角位移（欧氏范数，用于判停/粗判定；变倍不参与）。"""
        return math.hypot(self.delta_deg(before, after, PAN),
                          self.delta_deg(before, after, TILT))

    def up_limit_distance_deg(self, pos: PtzPosition) -> float:
        """从当前位置沿上仰方向到上仰上限的正向距离（°，0 表示已在上限）。

        俯仰 330° 环绕：上限固定在原生 9000（上仰 90°），
        当前位置到上限的“还能往上走多远”= (上限 - 当前位置) mod 周期。
        典型值：9000 -> 0°（已在上限）、197 -> 88.03°、
        34911(归一 1911) -> 70.89°。
        """
        delta_raw = (self.tilt_up_limit_raw
                     - (pos.tilt % self.tilt_wrap_raw)) % self.tilt_wrap_raw
        return delta_raw / self.raw_per_deg

    def describe(self, pos: PtzPosition) -> str:
        """位置的可读描述：角度 + 原始读数（日志/证据复用）。"""
        return (f"pan={self.pan_deg(pos):.2f}°({pos.pan:.0f}) "
                f"tilt={self.tilt_deg(pos):.2f}°({pos.tilt:.0f}) "
                f"zoom={pos.zoom:.2f}")
