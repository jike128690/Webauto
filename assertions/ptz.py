"""云台断言：组合 core.ptz 判定结果与 config 阈值。"""

from collections.abc import Callable

from config import cfg
from config.logger import logger
from core.ptz import (
    MotionCheckResult,
    PtzKinematics,
    PtzPosition,
    ZoomCheckResult,
    check_motion,
    check_zoom,
    wait_until_stopped,
)


def _kinematics() -> PtzKinematics:
    """按 config 的 ptz_kinematics 段构建换算关系（角度 + 变倍）。"""
    k = cfg.ptz_kinematics
    return PtzKinematics(
        raw_per_deg=k.raw_per_deg,
        pan_wrap_deg=k.pan_wrap_deg,
        tilt_wrap_deg=k.tilt_wrap_deg,
        tilt_up_limit_deg=k.tilt_up_limit_deg,
        tilt_down_limit_deg=k.tilt_down_limit_deg,
        zoom_raw_max=k.zoom_raw_max,
        zoom_factor_min=k.zoom_factor_min,
        zoom_factor_max=k.zoom_factor_max,
    )


def _assert_ptz_zoomed(
    before: PtzPosition, after: PtzPosition, direction: str, sign: int, k: PtzKinematics
) -> ZoomCheckResult:
    """变倍断言：按 Z 原生增量判定幅度，并区分“顶到变倍端点”的限制。

    方向相反不判错：结果对象 reversed=True（调用方标注“变倍反向”）。
    """
    t = cfg.thresholds.ptz
    result = check_zoom(
        before,
        after,
        expected_sign=sign,
        min_delta_raw=t.zoom_min_delta_raw,
        kinematics=k,
    )
    # 方向相反时整行以 WARNING 呈现（镜像容忍：幅度达标即通过）
    (logger.warning if result.reversed else logger.info)(
        f"[{direction}] {result.summary()}"
    )
    if result.ok:
        return result

    # 端点诊断：期望方向剩余 Z 增量不足阈值 -> 设备已到最大/最小倍数（非故障）
    room = k.zoom_headroom_raw(before, sign)
    if room < t.zoom_min_delta_raw:
        limit = "最大倍数（Z=16384）" if sign > 0 else "最小倍数（Z=0）"
        raise AssertionError(
            f"[{direction}] 判定未达标：起始 {result.before_factor:.2f}x 距"
            f"{limit}仅剩 Z 增量 {room:.0f}(< {t.zoom_min_delta_raw:.0f})，"
            f"变倍已到设备端点无法产生预期行程"
            f"（非故障；可先反向变倍让出行程）。{result.summary()}"
        )

    raise AssertionError(f"[{direction}] 云台变倍判定未达标: {result.summary()}")


def assert_ptz_moved(
    before: PtzPosition, after: PtzPosition, direction: str
) -> MotionCheckResult | ZoomCheckResult:
    """断言某个方向动作产生了“幅度达标”的位移（方向仅辅助标注）。

    过/不过只看幅度（|Δ| >= min_delta_deg / |ΔZ| >= zoom_min_delta_raw，
    阈值与轴映射取自 config thresholds.ptz.directions）；方向与预期相反
    **不判错**——返回结果对象的 reversed=True 供上层（MirrorTracker）
    做成对镜像归类，日志以 WARNING 级标注；仅幅度不足抛 AssertionError。

    限位守卫：若 up/down 幅度不足且起始位置距上仰上限（+90°）/下俯下限
    （−30°）不足最小幅度，说明是“顶到限位无法再转”，属环境限制而非故障；
    变倍同理：距最大/最小倍数不足时提示端点受限。
    """
    t = cfg.thresholds.ptz
    k = _kinematics()
    spec = t.directions[direction]
    axis, sign = str(spec.axis), int(spec.sign)

    if axis == "zoom":
        return _assert_ptz_zoomed(before, after, direction, sign, k)

    result = check_motion(
        before,
        after,
        axis=axis,
        expected_sign=sign,
        min_delta_deg=t.min_delta_deg,
        kinematics=k,
    )
    # 方向相反时整行以 WARNING 呈现（镜像容忍：幅度达标即通过）
    (logger.warning if result.reversed else logger.info)(
        f"[{direction}] {result.summary()}"
    )
    if result.ok:
        return result

    # 上仰上限诊断：必为正方向朝 tilt 上限的方向键(up)
    if axis == "tilt" and sign > 0:
        room = k.up_limit_distance_deg(before)
        if room < t.min_delta_deg:
            raise AssertionError(
                f"[{direction}] 判定未达标：起始位置距上仰上限仅 "
                f"{room:.2f}°(< {t.min_delta_deg:.1f}°)，云台顶到上限无法产生"
                f"预期行程（非故障；可先下俯让出行程）。{result.summary()}"
            )

    # 下俯下限诊断：必为负方向朝 tilt 下限的方向键(down)
    if axis == "tilt" and sign < 0:
        room = k.down_limit_distance_deg(before)
        if room < t.min_delta_deg:
            raise AssertionError(
                f"[{direction}] 判定未达标：起始位置距下俯下限"
                f"（−{k.tilt_down_limit_deg:.0f}°）仅 {room:.2f}°"
                f"(< {t.min_delta_deg:.1f}°)，云台顶到下限无法产生"
                f"预期行程（非故障；可先上仰让出行程）。{result.summary()}"
            )

    raise AssertionError(f"[{direction}] 云台运动判定未达标: {result.summary()}")


def assert_ptz_stopped(query: Callable[[], PtzPosition]) -> None:
    """断言轮询后云台已停止（角度与变倍轴均收敛；参数取自配置）。"""
    t = cfg.thresholds.ptz
    k = _kinematics()
    try:
        samples = wait_until_stopped(
            query,
            interval_ms=t.poll_interval_ms,
            timeout_ms=t.poll_timeout_ms,
            eps_deg=t.stop_eps_deg,
            eps_raw=t.zoom_stop_eps_raw,
            count=t.stop_count,
            kinematics=k,
        )
        logger.info(f"云台已停止（{len(samples)} 次采样收敛）")
    except TimeoutError as e:
        raise AssertionError(f"云台未在 {t.poll_timeout_ms}ms 内停止: {e}") from e
