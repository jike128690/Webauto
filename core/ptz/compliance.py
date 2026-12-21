"""云台运动判定：幅度主判定 + 方向辅助标注（供断言层复用）。

镜像容忍哲学：过/不过只看**活动量**（位移绝对值是否超过阈值）；
方向与预期相反不判错——球机可能镜像安装（如倒装），反向观测交给
core/ptz/mirror.MirrorTracker 成对归类（左右镜像/上下镜像/云台镜像），
仅“单边反向”（不成对、无法归类）由用例层判失败。

角度轴（pan/tilt）与变倍轴（zoom）的量纲不同，判定分开：
  - check_motion：角度幅度（°），环绕边界自动按最短路径换算；
  - check_zoom：变倍幅度（原生 Z 0~16384）按**Z 原生增量**判定；
    实际倍数（1~25x）只按线性关系折算展示。
"""

import math
from dataclasses import dataclass

from .kinematics import ZOOM, PtzKinematics, PtzPosition


@dataclass(frozen=True)
class MotionCheckResult:
    """角度判定结果：ok=幅度达标（|Δ| >= 阈值，不看方向）。

    delta_deg=实测带符号角度位移；reversed=方向与预期相反（辅助标注，
    不影响 ok——镜像归类交给 MirrorTracker 成对判定）。
    """

    ok: bool
    axis: str
    expected_sign: int
    delta_deg: float
    min_delta_deg: float

    @property
    def reversed(self) -> bool:
        """方向辅助判定：实测位移与期望符号相反（正负号对调）。"""
        return self.delta_deg * self.expected_sign < 0

    def summary(self) -> str:
        """一句话判定摘要（幅度主判定 + 方向辅助），供日志与断言复用。"""
        state = "达标" if self.ok else "未达标"
        note = (
            "方向与预期相反（疑似镜像，待对侧成对确认）"
            if self.reversed
            else "方向与预期相符"
        )
        return (
            f"云台 {self.axis} 幅度{state}: 实测 {abs(self.delta_deg):.2f}°"
            f"（带符号 {self.delta_deg:+.2f}°，阈值 >= "
            f"{self.min_delta_deg:.1f}°），{note}"
        )


def check_motion(
    before: PtzPosition,
    after: PtzPosition,
    *,
    axis: str,
    expected_sign: int,
    min_delta_deg: float,
    kinematics: PtzKinematics | None = None,
) -> MotionCheckResult:
    """校验 after-before 的角度**幅度**达标（方向仅作辅助标注）。

    参数：
      axis: "pan"（水平）/"tilt"（俯仰）
      expected_sign: +1 期望角度增大，-1 期望角度减小（供 reversed 判定）
      min_delta_deg: 最小角度幅度（速度/时长不同请用不同阈值）
    ok = |Δ| >= min_delta_deg，不看方向；方向相反经结果对象 reversed 标注，
    由 MirrorTracker 成对归类镜像。环绕边界（pan/tilt 各为 360° 圆）自动按
    最短路径换算，不会误判成 180°+ 假位移。变倍不是角度量，请改用 check_zoom()。
    """
    if axis == ZOOM:
        raise ValueError("变倍位移不是角度量，请用 check_zoom() 判定")
    k = kinematics or PtzKinematics()
    delta = k.delta_deg(before, after, axis)
    ok = abs(delta) >= min_delta_deg  # 幅度主判定：不看方向
    return MotionCheckResult(
        ok=ok,
        axis=axis,
        expected_sign=expected_sign,
        delta_deg=delta,
        min_delta_deg=min_delta_deg,
    )


@dataclass(frozen=True)
class ZoomCheckResult:
    """变倍判定结果：ok=幅度达标（|ΔZ| >= 阈值，不看方向）。

    delta_raw 为带符号 Z 原生增量（正=放大，负=缩小）；reversed=方向与
    预期相反（辅助标注，不影响 ok）；delta_factor 及前后倍数只按线性
    关系折算，用于日志/证据可读展示。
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
    def reversed(self) -> bool:
        """方向辅助判定：Z 增量与期望符号相反（想放大按成了缩小，或反之）。"""
        return self.delta_raw * self.expected_sign < 0

    @property
    def ratio(self) -> float:
        """倍率比 after/before（>1 放大、<1 缩小；1 表示不变）。"""
        if self.before_factor <= 0:
            return math.inf
        return self.after_factor / self.before_factor

    def summary(self) -> str:
        """一句话判定摘要（幅度主判定 + 方向辅助），供日志/断言复用。"""
        state = "达标" if self.ok else "未达标"
        note = "方向与预期相反（变倍反向，标注）" if self.reversed else "方向与预期相符"
        return (
            f"云台变倍幅度{state}: 实测 Z 增量 {abs(self.delta_raw):.0f}"
            f"（阈值 >= {self.min_delta_raw:.0f}），{note}；"
            f"线性 {self.before_factor:.2f}x -> {self.after_factor:.2f}x"
            f"（{self.direction}）"
        )


def check_zoom(
    before: PtzPosition,
    after: PtzPosition,
    *,
    expected_sign: int,
    min_delta_raw: float,
    kinematics: PtzKinematics | None = None,
) -> ZoomCheckResult:
    """按 Z 原生增量校验变倍**幅度**达标（方向仅作辅助标注）。

    接口 Z 范围 0~16384，对应实际倍数 1~25；判定直接比较前后 Z：
      expected_sign: +1 期望放大（Z 增大），-1 期望缩小（Z 减小）
      min_delta_raw: 最小 Z 增量（原生读数，0~16384 标尺）
    ok = |ΔZ| >= min_delta_raw，不看方向；方向相反经结果对象 reversed
    标注（变倍反向，不判错）。
    """
    k = kinematics or PtzKinematics()
    delta_raw = k.zoom_delta_raw(before, after)
    before_factor = k.zoom_factor(before.zoom)
    after_factor = k.zoom_factor(after.zoom)
    delta_factor = after_factor - before_factor
    ok = abs(delta_raw) >= min_delta_raw  # 幅度主判定：不看方向
    return ZoomCheckResult(
        ok=ok,
        expected_sign=expected_sign,
        delta_raw=delta_raw,
        delta_factor=delta_factor,
        before_factor=before_factor,
        after_factor=after_factor,
        min_delta_raw=min_delta_raw,
    )


def is_zoomed_in(
    before: PtzPosition, after: PtzPosition, *, eps_raw: float = 0.0
) -> bool:
    """after 相比 before 是否放大（Z 原生增量增加超过 eps_raw）。

    纯方向判断，不设倍数阈值：Z 增大即放大、减小即缩小；
    需要最小行程时用 check_zoom(..., min_delta_raw=...)。
    """
    return after.zoom - before.zoom > eps_raw
