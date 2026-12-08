# -*- coding: utf-8 -*-
"""云台运动判定：按方向期望校验带符号位移（供断言层复用）。

除“有位移”外还校验**方向**：方向键按反、云台自动翻转后方向错乱这类问题，
只看偏移量是发现不了的，带符号判定能直接抓住。

角度轴（pan/tilt）与变倍轴（zoom）的量纲不同，判定分开：
  - check_motion：角度位移（°），环绕边界自动按最短路径换算；
  - check_zoom：变倍位移（原生 Z 0~16384），放大=Z 增大、缩小=Z 减小，
    幅度阈值按**Z 原生增量**判定；实际倍数（1~25x）只按线性关系折算展示。
"""

import math
from dataclasses import dataclass

from .kinematics import ZOOM, PtzKinematics, PtzPosition


@dataclass(frozen=True)
class MotionCheckResult:
    """方向判定结果：ok=方向与幅度均达标；delta_deg=实测带符号角度位移。"""

    ok: bool
    axis: str
    expected_sign: int
    delta_deg: float
    min_delta_deg: float

    def summary(self) -> str:
        """一句话判定摘要（含方向与幅度），供日志与断言消息复用。"""
        if self.delta_deg > 0:
            actual = "增加"
        elif self.delta_deg < 0:
            actual = "减少"
        else:
            actual = "无变化"
        expect = "+" if self.expected_sign > 0 else "-"
        state = "达标" if self.ok else "未达标"
        return (f"云台 {self.axis} 位移{state}: 实测 {self.delta_deg:+.2f}°"
                f"（{actual}方向），期望 {expect} 方向且幅度 >= "
                f"{self.min_delta_deg:.1f}°")


def check_motion(before: PtzPosition, after: PtzPosition, *,
                 axis: str, expected_sign: int, min_delta_deg: float,
                 kinematics: PtzKinematics | None = None) -> MotionCheckResult:
    """校验 after-before 的带符号角度位移方向正确且幅度达到阈值。

    参数：
      axis: "pan"（水平）/"tilt"（俯仰）
      expected_sign: +1 期望角度增大，-1 期望角度减小
      min_delta_deg: 期望方向上的最小角度幅度（速度/时长不同请用不同阈值）
    环绕边界（pan/tilt 各为 360° 圆）自动按最短路径换算，不会误判成 180°+ 假位移。
    变倍不是角度量，请改用 check_zoom()。
    """
    if axis == ZOOM:
        raise ValueError("变倍位移不是角度量，请用 check_zoom() 判定")
    k = kinematics or PtzKinematics()
    delta = k.delta_deg(before, after, axis)
    directional = delta * expected_sign       # 投影到期望方向，越大越达标
    ok = directional >= min_delta_deg
    return MotionCheckResult(ok=ok, axis=axis, expected_sign=expected_sign,
                             delta_deg=delta, min_delta_deg=min_delta_deg)


@dataclass(frozen=True)
class ZoomCheckResult:
    """变倍判定结果：ok=方向与幅度均达标。

    delta_raw 为 after-before 的带符号 Z 原生增量（正=放大，负=缩小）；
    delta_factor 及前后倍数只按线性关系折算，用于日志/证据可读展示。
    """

    ok: bool
    expected_sign: int
    delta_raw: float
    delta_factor: float
    before_factor: float
    after_factor: float
    min_delta_raw: float

    @property
    def direction(self) -> str:
        """变化方向：放大 / 缩小 / 无变化（按 Z 原生增量）。"""
        if self.delta_raw > 0:
            return "放大"
        if self.delta_raw < 0:
            return "缩小"
        return "无变化"

    @property
    def ratio(self) -> float:
        """倍率比 after/before（>1 放大、<1 缩小；1 表示不变）。"""
        if self.before_factor <= 0:
            return math.inf
        return self.after_factor / self.before_factor

    def summary(self) -> str:
        """一句话判定摘要（Z 增量为主，线性倍数仅作展示），供日志/断言复用。"""
        expect = "放大" if self.expected_sign > 0 else "缩小"
        state = "达标" if self.ok else "未达标"
        return (f"云台变倍{state}: 原生 Z {self.delta_raw:+.0f}"
                f"（线性 {self.before_factor:.2f}x -> "
                f"{self.after_factor:.2f}x，{self.direction}），"
                f"期望{expect}且 Z 增量 >= {self.min_delta_raw:.0f}")


def check_zoom(before: PtzPosition, after: PtzPosition, *,
               expected_sign: int, min_delta_raw: float,
               kinematics: PtzKinematics | None = None) -> ZoomCheckResult:
    """按 Z 原生增量校验变倍方向与幅度（线性关系仅用于折算展示倍数）。

    接口 Z 范围 0~16384，对应实际倍数 1~25；判定直接比较前后 Z：
      expected_sign: +1 期望放大（Z 增大），-1 期望缩小（Z 减小）
      min_delta_raw: 期望方向上的最小 Z 增量（原生读数，0~16384 标尺）
    ok 要求朝期望方向的 Z 增量 >= min_delta_raw 且严格大于 0；
    端点被钳制（读数越界）时不会因读数假增量而误判达标。
    """
    k = kinematics or PtzKinematics()
    delta_raw = k.zoom_delta_raw(before, after)
    before_factor = k.zoom_factor(before.zoom)
    after_factor = k.zoom_factor(after.zoom)
    delta_factor = after_factor - before_factor
    directional_raw = delta_raw * expected_sign
    ok = directional_raw > 0 and directional_raw >= min_delta_raw
    return ZoomCheckResult(ok=ok, expected_sign=expected_sign,
                           delta_raw=delta_raw, delta_factor=delta_factor,
                           before_factor=before_factor,
                           after_factor=after_factor,
                           min_delta_raw=min_delta_raw)


def is_zoomed_in(before: PtzPosition, after: PtzPosition, *,
                 eps_raw: float = 0.0) -> bool:
    """after 相比 before 是否放大（Z 原生增量增加超过 eps_raw）。

    纯方向判断，不设倍数阈值：Z 增大即放大、减小即缩小；
    需要最小行程时用 check_zoom(..., min_delta_raw=...)。
    """
    return after.zoom - before.zoom > eps_raw
