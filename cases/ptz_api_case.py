"""云台接口判定用例：登录 -> 进预览 -> UI 触发转动/变倍 -> 接口断言。

链路（对应 web.md 分层；等停/取现值双路径）：
  browser    PreviewPage.ptz.move_and_hold() / hold_zoom()  UI 触发转动/变倍（自动打标）
  client     PtzClient.get_position()           接口查询云台位置（XCoord/YCoord/CZoom 纯文本）
  core       PtzKinematics 原生读数<->角度/倍数换算（0.01°/单位；pan/tilt 各为 360° 圆，
             tilt 0°=水平、上仰为正、下俯为圆周角如 33000=下俯 30°；
             CZoom 0~16384 与 1~25x 为线性关系，倍数仅供展示）
             check_motion 带符号角度位移判定（方向 + 幅度）
             check_zoom   变倍判定（按 Z 原生增量：增大=放大、减小=缩小，幅度阈值同为 Z 增量）
  assertions assert_ptz_moved 组合指标与 config 阈值

等停/取现值双路径（move_and_assert/zoom_and_assert 的 detector/store 参数）：
  - e2e（新采样链路）：传 StopDetector + PtzStore——等停走常驻采样的快/慢
    路径（快路径免重采；慢路径登记 PRECISION 催生产），现值取 store.latest()；
    动作与等停期间登记 ACTIVE(500ms) 采样（_action_sampling），避免长按落在
    IDLE 采样缝隙里被快路径误判为“已停止”；
  - 脚本直跑（旧同步链路，缺省）：assert_ptz_stopped + get_position 原样保留。

判定哲学（镜像容忍）：过/不过只看**幅度**（|Δ| >= 阈值）；方向与预期
相反不判错——标注为镜像（left/right 整对反=左右镜像、up/down 整对反=
上下镜像、全反=云台镜像、zoom 反=变倍反向），仅**单边反向**（不成对、
无法归类镜像）判失败；限位/端点导致的幅度不足保留“非故障”诊断。

限位守卫：俯仰为 360° 垂直圆（0°=水平、上仰为正），上仰上限 +90°（原生 9000）、
下俯下限 −30°（原生 33000）。若 up/down 测试起始位置已逼近限位（距限位不足最小行程），
先自动反向让出行程再测，避免把“顶到限位”误判为故障；断言层也会给出明确诊断。
变倍端点守卫：起始已到最大/最小倍数时，先反向变倍让出行程再测（同理）。

断言失败时留存现场（页面截图 + 原始读数/角度/倍数/打标 JSON），
e2e 经 reporting 登记后由 conftest 统一附加到 Allure；
直跑脚本写入 reports/ptz_api_case/<run_id>/（runner 运行时写入本次 run/evidence/）。

前置确认：site.url（Web UI）与 device_api.base_url（接口）需指向同一台球机，
否则“UI 转的是这台、接口查的是那台”，断言必然失败。
"""

import sys
from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from assertions.ptz import assert_ptz_moved, assert_ptz_stopped
from browser.login.login_page import LoginPage
from browser.preview.preview_page import PreviewPage
from client.base_client import TransportError
from client.ptz_client import PtzClient
from config import cfg
from config.logger import logger
from consumers import StopDetector, archive_samples
from core.polling import SamplingLevel
from core.ptz import MirrorTracker, PtzKinematics, PtzPosition
from core.vision.evidence import EvidenceStore
from devices.ptz import PtzStore
from reporting import evidence_dir, record_artifact, step

MOVE_DURATION_MS = 3000  # 每个方向 UI 长按时长（毫秒）
MOVE_SPEED = 8  # 标定速度：阈值按此速度标定，改动需同步 thresholds.ptz
PREPARE_MAX_ATTEMPTS = 3  # 上仰上限/变倍端点守卫：最多让行程次数
DIRECTIONS = ("left", "right", "up", "down")  # 依次验证的方向
ZOOM_HOLD_MS = 2000  # 每个变倍方向 UI 长按时长（毫秒）
ZOOM_DIRECTIONS = ("zoom_out", "zoom_in")  # 依次验证的变倍方向（先缩小再放大）
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = PROJECT_ROOT / "reports" / "ptz_api_case"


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


def _make_stop_and_read(
    ptz_api: PtzClient,
    detector: StopDetector | None = None,
    store: PtzStore | None = None,
) -> Callable[[], PtzPosition]:
    """构建“等停并取现值”操作：e2e 传 detector/store 走新采样链路。

    - 新链路：等停走 StopDetector 快/慢路径，现值取 store.latest()
      （不带年龄预算——assert_stopped 刚确认窗口收敛且新鲜；
      stale/空则 StaleSampleError 直接上抛，由调用方面对）；
    - 旧同步链路（脚本直跑，缺省）：assert_ptz_stopped + get_position。
    """
    if (detector is None) != (store is None):
        raise ValueError("detector 与 store 必须成对传入（新链路）或不传（旧链路）")

    if detector is not None:

        def read_via_poller() -> PtzPosition:
            detector.assert_stopped()
            return store.latest().position

        return read_via_poller

    def read_directly() -> PtzPosition:
        assert_ptz_stopped(ptz_api.get_position)
        return ptz_api.get_position()

    return read_directly


def _action_sampling(
    detector: StopDetector | None, direction: str
) -> AbstractContextManager:
    """UI 动作期间登记 ACTIVE 采样（旧同步链路无 manager 时为空操作）。

    长按动作（2~3 秒）期间若 poller 仍停在 IDLE(2000ms) 档，动作可能整个
    落在两拍采样之间：判停快路径会把动作前的静止窗口当成“已停止”，
    after 取到旧样本导致误判。登记 ACTIVE(500ms) 后动作期间有运动样本，
    快路径新鲜度预算也收紧为 2×500=1000ms；慢路径的 PRECISION(200ms)
    仍优先于 ACTIVE（fastest_level 取最快）。
    """
    if detector is None:
        return nullcontext()
    return detector.manager.sampling_at(
        SamplingLevel.ACTIVE, purpose=f"{direction}动作"
    )


def _ensure_up_room(
    stop_and_read: Callable[[], PtzPosition],
    preview: PreviewPage,
    k: PtzKinematics,
    pos: PtzPosition,
) -> PtzPosition:
    """上仰上限守卫：up 起始距上限不足最小行程时，先下俯让出行程（非故障）。

    俯仰为 360° 垂直圆（0°=水平、上仰为正），上仰上限 +90°（原生 9000）。
    起始就在上限/逼近上限时，按 up 不可能产生预期行程；
    先执行一次下俯预留行程，再测 up 才有意义。
    """
    min_delta = cfg.thresholds.ptz.min_delta_deg
    for attempt in range(PREPARE_MAX_ATTEMPTS):
        room = k.up_limit_distance_deg(pos)
        if room >= min_delta:
            if attempt:
                logger.info(f"已为 up 预留行程：距上仰上限 {room:.2f}°")
            return pos
        logger.warning(
            f"起始位置距上仰上限仅 {room:.2f}°"
            f"(< {min_delta:.1f}°)，云台顶到上限无法上仰；"
            "先执行一次下俯预留行程（非故障）"
        )
        preview.ptz.move_and_hold("down", duration_ms=MOVE_DURATION_MS)
        pos = stop_and_read()
        logger.info(
            f"预留后位置: {k.describe(pos)}, "
            f"距上仰上限 {k.up_limit_distance_deg(pos):.2f}°"
        )
    room = k.up_limit_distance_deg(pos)
    if room < min_delta:
        logger.warning(
            f"{PREPARE_MAX_ATTEMPTS} 次下俯后距上仰上限仍仅 "
            f"{room:.2f}°，up 判定可能受上限限制"
        )
    return pos


def _ensure_down_room(
    stop_and_read: Callable[[], PtzPosition],
    preview: PreviewPage,
    k: PtzKinematics,
    pos: PtzPosition,
) -> PtzPosition:
    """下俯下限守卫：down 起始距下限不足最小行程时，先上仰让出行程（非故障）。

    俯仰为 360° 垂直圆（0°=水平、上仰为正），下俯下限 −30°（原生 33000）。
    起始就在下限/逼近下限时，按 down 不可能产生预期行程；
    先执行一次上仰预留行程，再测 down 才有意义。
    （当前用例序列 down 紧跟 up、起始即上仰上限，距下限 120°，守卫通常不触发；
    保留以兼容单独执行 down 或调整顺序的情况。）
    """
    min_delta = cfg.thresholds.ptz.min_delta_deg
    for attempt in range(PREPARE_MAX_ATTEMPTS):
        room = k.down_limit_distance_deg(pos)
        if room >= min_delta:
            if attempt:
                logger.info(f"已为 down 预留行程：距下俯下限 {room:.2f}°")
            return pos
        logger.warning(
            f"起始位置距下俯下限仅 {room:.2f}°"
            f"(< {min_delta:.1f}°)，云台顶到下限无法下俯；"
            "先执行一次上仰预留行程（非故障）"
        )
        preview.ptz.move_and_hold("up", duration_ms=MOVE_DURATION_MS)
        pos = stop_and_read()
        logger.info(
            f"预留后位置: {k.describe(pos)}, "
            f"距下俯下限 {k.down_limit_distance_deg(pos):.2f}°"
        )
    room = k.down_limit_distance_deg(pos)
    if room < min_delta:
        logger.warning(
            f"{PREPARE_MAX_ATTEMPTS} 次上仰后距下俯下限仍仅 "
            f"{room:.2f}°，down 判定可能受下限限制"
        )
    return pos


def _ensure_zoom_room(
    stop_and_read: Callable[[], PtzPosition],
    preview: PreviewPage,
    k: PtzKinematics,
    pos: PtzPosition,
    direction: str,
) -> PtzPosition:
    """变倍端点守卫：距最大/最小倍数不足最小 Z 增量时，先反向变倍让出行程。

    变倍原生读数 0~16384 对应 1~25x；起始已在 1x/25x 端点时，
    继续朝端点方向长按不会产生 Z 增量，先反向让出行程再测才有意义。
    """
    t = cfg.thresholds.ptz
    sign = int(t.directions[direction].sign)
    reverse = "zoom_in" if sign < 0 else "zoom_out"
    for attempt in range(PREPARE_MAX_ATTEMPTS):
        room = k.zoom_headroom_raw(pos, sign)
        if room >= t.zoom_min_delta_raw:
            if attempt:
                logger.info(f"已为 {direction} 预留行程：距端点 {room:.0f}（Z 增量）")
            return pos
        logger.warning(
            f"[{direction}] 起始 {k.zoom_factor(pos.zoom):.2f}x "
            f"距端点仅剩 Z 增量 {room:.0f}"
            f"(< {t.zoom_min_delta_raw:.0f})，"
            f"先执行一次 {reverse} 让出行程（非故障）"
        )
        preview.ptz.hold_zoom(ZOOM_HOLD_MS, out=(reverse == "zoom_out"))
        pos = stop_and_read()
        logger.info(f"预留后位置: {k.describe(pos)}")
    room = k.zoom_headroom_raw(pos, sign)
    if room < t.zoom_min_delta_raw:
        logger.warning(
            f"{PREPARE_MAX_ATTEMPTS} 次反向变倍后距端点仍仅剩 "
            f"Z 增量 {room:.0f}，{direction} 判定可能受端点限制"
        )
    return pos


def zoom_and_assert(
    ptz_api: PtzClient,
    preview: PreviewPage,
    direction: str,
    *,
    detector: StopDetector | None = None,
    store: PtzStore | None = None,
    mirror: MirrorTracker | None = None,
) -> None:
    """单个变倍方向完整链路：等停 -> 记 before -> UI 长按变倍 -> 等停 -> 倍数断言。

    detector/store 成对传入走新采样链路（e2e）；缺省走旧同步链路（脚本直跑）。
    新链路在动作与等停期间登记 ACTIVE 采样（见 _action_sampling），
    避免长按落在 IDLE 采样缝隙里被快路径误判为“已停止”。
    mirror 传入时记录方向观测（幅度达标后），供镜像归类汇总。
    """
    k = _kinematics()
    stop_and_read = _make_stop_and_read(ptz_api, detector, store)

    with _action_sampling(detector, direction):
        # 1. 前置：确保云台静止并取现值（角度与变倍轴均收敛）
        with step("等停取初始位置"):
            pos = stop_and_read()

        # 变倍端点守卫：起始已在 1x/25x 端点时，先反向让出行程（环境限制，非故障）
        with step("变倍端点守卫（必要时先反向让出行程）"):
            pos = _ensure_zoom_room(stop_and_read, preview, k, pos, direction)

        before = pos
        logger.info(f"[{direction}] before: {k.describe(before)}")

        # 2. UI 长按变倍（按住“放大/缩小”按钮持续变倍）
        with step(f"UI 长按变倍 {direction} {ZOOM_HOLD_MS / 1000:.1f}s"):
            preview.ptz.hold_zoom(ZOOM_HOLD_MS, out=(direction == "zoom_out"))
            logger.debug(f"[{direction}] 动作打标: {preview.ptz.last_action}")
            logger.info(
                f"[{direction}] UI 长按变倍 {ZOOM_HOLD_MS / 1000:.1f} 秒完成，等待停止..."
            )

        # 3. 等待云台停止（变倍轴参与收敛判定）后记录 after
        with step("等停并记录 after"):
            after = stop_and_read()
            logger.info(f"[{direction}] after:  {k.describe(after)}")

    # 4. 接口断言：幅度达标即通过（方向反向由 MirrorTracker 标注归类）
    with step("接口幅度断言"):
        try:
            result = assert_ptz_moved(before, after, direction)
            if mirror is not None:
                mirror.record(direction, result.reversed)
            logger.success(f"[{direction}] 接口判定通过")
        except AssertionError as e:
            _save_evidence(preview, direction, before, after, str(e), k, store=store)
            raise


def move_and_assert(
    ptz_api: PtzClient,
    preview: PreviewPage,
    direction: str,
    *,
    detector: StopDetector | None = None,
    store: PtzStore | None = None,
    mirror: MirrorTracker | None = None,
) -> None:
    """单个方向完整链路：等停 -> 记 before -> UI 转动 -> 等停 -> 记 after -> 方向断言。

    先等云台静止再记 before，避免上一次动作污染差值；
    up/down 方向额外走限位守卫（必要时先反向让行程）；
    断言失败时留存现场后重新抛出 AssertionError。
    detector/store 成对传入走新采样链路（e2e）；缺省走旧同步链路（脚本直跑）。
    新链路在动作与等停期间登记 ACTIVE 采样（见 _action_sampling），
    覆盖方向键及限位守卫里的长按动作。
    mirror 传入时记录方向观测（幅度达标后），供镜像归类汇总。
    """
    k = _kinematics()
    stop_and_read = _make_stop_and_read(ptz_api, detector, store)

    with _action_sampling(detector, direction):
        # 1. 前置：确保云台静止并取现值（收敛判停参数取自 config thresholds.ptz）
        with step("等停取初始位置"):
            pos = stop_and_read()

        # 限位守卫：up/down 起始若逼近上仰上限/下俯下限，先反向让出行程（环境限制，非故障）
        if direction in ("up", "down"):
            with step("限位守卫（必要时先反向让出行程）"):
                if direction == "up":
                    pos = _ensure_up_room(stop_and_read, preview, k, pos)
                if direction == "down":
                    pos = _ensure_down_room(stop_and_read, preview, k, pos)

        before = pos
        logger.info(f"[{direction}] before: {k.describe(before)}")

        # 2. UI 触发转动（move_and_hold 内部自动打标 t_start/t_end）
        with step(f"UI 长按 {direction} {MOVE_DURATION_MS / 1000:.0f}s"):
            preview.ptz.move_and_hold(direction, duration_ms=MOVE_DURATION_MS)
            logger.debug(f"[{direction}] 动作打标: {preview.ptz.last_action}")
            logger.info(
                f"[{direction}] UI 长按 {MOVE_DURATION_MS / 1000:.0f} 秒完成，等待停止..."
            )

        # 3. 等待云台停止后记录 after
        with step("等停并记录 after"):
            after = stop_and_read()
            logger.info(f"[{direction}] after:  {k.describe(after)}")

    # 4. 接口断言：幅度达标即通过（方向反向由 MirrorTracker 标注归类）
    with step("接口幅度断言"):
        try:
            result = assert_ptz_moved(before, after, direction)
            if mirror is not None:
                mirror.record(direction, result.reversed)
            logger.success(f"[{direction}] 接口判定通过")
        except AssertionError as e:
            _save_evidence(preview, direction, before, after, str(e), k, store=store)
            raise


def _save_evidence(
    preview: PreviewPage,
    direction: str,
    before: PtzPosition,
    after: PtzPosition,
    msg: str,
    k: PtzKinematics,
    store: PtzStore | None = None,
) -> None:
    """断言失败时留存现场：页面截图 + 原始/角度/打标数据 JSON（同目录归档）。

    证据先落盘，再登记给 conftest 附加到 Allure：
    e2e 经 pytest 运行时由 tests/e2e/conftest.py 统一附加；
    脚本直跑无收集器时仅落盘（证据目录按 run_id 隔离）。
    新链路（store 非空）追加整段采样窗口归档（序号/时间戳/stale 随档）。
    """
    ev = EvidenceStore(evidence_dir(EVIDENCE_DIR))
    png_path = preview.screenshot(f"fail_{direction}", save_dir=ev.run_dir)
    json_path = ev.save_json(
        f"fail_{direction}",
        {
            "reason": msg,
            "before": {"raw": asdict(before), "describe": k.describe(before)},
            "after": {"raw": asdict(after), "describe": k.describe(after)},
            "delta_deg": {
                "pan": k.delta_deg(before, after, "pan"),
                "tilt": k.delta_deg(before, after, "tilt"),
            },
            "zoom": {
                "before_factor": k.zoom_factor(before.zoom),
                "after_factor": k.zoom_factor(after.zoom),
                "delta_raw": k.zoom_delta_raw(before, after),
                "delta_factor": k.zoom_delta_factor(before, after),
            },
            "action_log": preview.ptz.action_log,
        },
    )
    record_artifact(
        png_path, name=f"fail_{direction}_screenshot", mime="image/png"
    )
    record_artifact(
        json_path, name=f"fail_{direction}_data", mime="application/json"
    )
    if store is not None:
        # 新链路：采样窗口整段随档（含 stale 状态与样本序号）
        samples_path = archive_samples(
            ev, store, f"fail_{direction}_samples", reason=msg
        )
        record_artifact(
            samples_path,
            name=f"fail_{direction}_samples",
            mime="application/json",
        )
    logger.error(f"[{direction}] 证据已存至 {ev.run_dir}")


def main() -> None:
    # 前置检查：Web UI 与接口需指向同一台球机
    site_host = urlparse(cfg.site.url).hostname
    api_host = urlparse(cfg.device_api.base_url).hostname
    if site_host != api_host:
        logger.warning(
            f"站点 {site_host} 与接口主机 {api_host} 不一致，"
            "请确认是同一台球机，否则断言无意义"
        )

    ptz_api = PtzClient.from_config()
    logger.info("启动浏览器（系统 Chrome）并登录内网站点")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=cfg.site.headless)
        context = browser.new_context(ignore_https_errors=cfg.site.ignore_https_errors)
        page = context.new_page()

        login = LoginPage(page, url=cfg.site.url, name="login")
        login.goto()
        login.wait_ready()
        if not login.login(cfg.login.username, cfg.login.password):
            logger.error("登录失败，终止")
            browser.close()
            return
        logger.success("登录成功")

        preview = PreviewPage(page, url=cfg.site.url, name="preview")
        preview.open()
        logger.info("进入实时预览视图，开始接口判定")

        # 固定速度到标定基准（阈值按 速度8 × 3秒 长按的实测偏移标定）
        preview.speed.set(MOVE_SPEED)
        logger.info(f"云台速度固定为 {MOVE_SPEED}（标定基准）")

        failed: list[str] = []
        transport_err: TransportError | None = None
        mirror = MirrorTracker()
        runners = [(d, move_and_assert) for d in DIRECTIONS]
        runners += [(d, zoom_and_assert) for d in ZOOM_DIRECTIONS]
        for direction, runner in runners:
            try:
                runner(ptz_api, preview, direction, mirror=mirror)
            except AssertionError as e:
                failed.append(direction)
                logger.error(f"[{direction}] 用例失败: {e}")
            except TransportError as e:
                transport_err = e
                logger.error(f"设备接口异常，终止: {e}")
                break

        browser.close()

    # 镜像归类：成对反向仅标注；单边反向（不成对、无法归类）判失败
    if transport_err is None:
        for finding in mirror.findings():
            logger.info(f"镜像检测：{finding}")
        for direction in mirror.single_sided():
            if direction not in failed:
                failed.append(direction)
                logger.error(f"[{direction}] 单边反向（不成对，无法归类镜像），判失败")

    if transport_err is not None:
        raise SystemExit(f"设备接口异常: {transport_err}")
    if failed:
        raise SystemExit(f"失败方向: {failed}")
    logger.success("全部方向/变倍接口判定通过")


if __name__ == "__main__":
    main()
