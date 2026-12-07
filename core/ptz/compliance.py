# -*- coding: utf-8 -*-
"""云台运动判定：按方向期望校验带符号角度位移（供断言层复用）。

除“有位移”外还校验**方向**：方向键按反、云台自动翻转后方向错乱这类问题，
只看偏移量是发现不了的，带符号判定能直接抓住。
"""

from dataclasses import dataclass

from .kinematics import PtzKinematics, PtzPosition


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
      axis: "pan"（水平）/"tilt"（俯仰）/"zoom"（变倍）
      expected_sign: +1 期望角度增大，-1 期望角度减小
      min_delta_deg: 期望方向上的最小角度幅度（速度/时长不同请用不同阈值）
    环绕边界（pan 360°、tilt 330°）自动按最短路径换算，不会误判成 180°+ 假位移。
    """
    k = kinematics or PtzKinematics()
    delta = k.delta_deg(before, after, axis)
    directional = delta * expected_sign       # 投影到期望方向，越大越达标
    ok = directional >= min_delta_deg
    return MotionCheckResult(ok=ok, axis=axis, expected_sign=expected_sign,
                             delta_deg=delta, min_delta_deg=min_delta_deg)
