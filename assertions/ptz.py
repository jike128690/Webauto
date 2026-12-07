# -*- coding: utf-8 -*-
"""云台断言：组合 core.ptz 判定结果与 config 阈值。"""

from collections.abc import Callable

from config import cfg
from config.logger import logger
from core.ptz import PtzKinematics, PtzPosition, check_motion, wait_until_stopped


def _kinematics() -> PtzKinematics:
    """按 config 的 ptz_kinematics 段构建换算关系。"""
    k = cfg.ptz_kinematics
    return PtzKinematics(raw_per_deg=k.raw_per_deg,
                         pan_wrap_deg=k.pan_wrap_deg,
                         tilt_wrap_deg=k.tilt_wrap_deg,
                         tilt_up_limit_deg=k.tilt_up_limit_deg)


def assert_ptz_moved(before: PtzPosition, after: PtzPosition,
                     direction: str) -> None:
    """断言某个方向键产生了“方向正确 + 幅度达标”的角度位移。

    方向期望与轴映射取自 config thresholds.ptz.directions；
    方向反了或幅度不足都抛 AssertionError（未达标时附完整判定摘要）。

    上仰上限守卫：若 up 方向未达标且起始位置距上仰上限不足最小幅度，
    说明是“顶到上限无法再转”，属环境限制而非故障，错误信息会明确提示。
    """
    t = cfg.thresholds.ptz
    k = _kinematics()
    spec = t.directions[direction]
    axis, sign = str(spec.axis), int(spec.sign)
    result = check_motion(before, after, axis=axis, expected_sign=sign,
                          min_delta_deg=t.min_delta_deg, kinematics=k)
    logger.info(f"[{direction}] {result.summary()}")
    if result.ok:
        return

    # 上仰上限诊断：必为正方向朝 tilt 上限的方向键(up)
    if axis == "tilt" and sign > 0:
        room = k.up_limit_distance_deg(before)
        if room < t.min_delta_deg:
            raise AssertionError(
                f"[{direction}] 判定未达标：起始位置距上仰上限仅 "
                f"{room:.2f}°(< {t.min_delta_deg:.1f}°)，云台顶到上限无法产生"
                f"预期行程（非故障；可先下俯让出行程）。{result.summary()}")

    raise AssertionError(f"[{direction}] 云台运动判定未达标: "
                         f"{result.summary()}")


def assert_ptz_stopped(query: Callable[[], PtzPosition]) -> None:
    """断言轮询后云台已停止（收敛参数取自配置；超时抛 AssertionError）。"""
    t = cfg.thresholds.ptz
    k = _kinematics()
    try:
        samples = wait_until_stopped(query,
                                     interval_ms=t.poll_interval_ms,
                                     timeout_ms=t.poll_timeout_ms,
                                     eps_deg=t.stop_eps_deg,
                                     count=t.stop_count,
                                     kinematics=k)
        logger.info(f"云台已停止（{len(samples)} 次采样收敛）")
    except TimeoutError as e:
        raise AssertionError(
            f"云台未在 {t.poll_timeout_ms}ms 内停止: {e}") from e
