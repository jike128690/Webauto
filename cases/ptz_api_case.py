# -*- coding: utf-8 -*-
"""云台接口判定用例：登录 -> 进预览 -> UI 触发转动 -> 接口断言。

链路（对应 web.md 分层）：
  browser    PreviewPage.ptz.move_and_hold()   UI 长按方向键触发转动（组件自动打标）
  client     PtzClient.get_position()           接口查询云台位置（XCoord/YCoord/CZoom 纯文本）
  core       PtzKinematics 原生读数<->角度换算（0.01°/单位；pan 360°、tilt 330° 环绕）
             check_motion 带符号位移判定（方向 + 幅度）
  assertions assert_ptz_moved / assert_ptz_stopped  组合指标与 config 阈值

判定升级：不再只比偏移量，而是校验**方向**是否正确（方向键接反、云台自动翻转
这类问题只看幅度是发现不了的）。

上仰上限守卫：俯仰为 330° 环绕、上仰上限固定在 90°（原生 9000）。若 up 测试
起始位置已逼近上限（距上限不足最小行程），先自动下俯让出行程再测，避免把
“顶到上限”误判为故障；断言层也会对这种受限情况给出明确诊断。

断言失败时留存现场（页面截图 + 原始读数/角度/打标 JSON -> reports/ptz_api_case/）。

前置确认：site.url（Web UI）与 device_api.base_url（接口）需指向同一台球机，
否则“UI 转的是这台、接口查的是那台”，断言必然失败。
"""

import sys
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
from core.ptz import PtzKinematics, PtzPosition
from core.vision.evidence import EvidenceStore

MOVE_DURATION_MS = 3000                       # 每个方向 UI 长按时长（毫秒）
MOVE_SPEED = 8                                # 标定速度：阈值按此速度标定，改动需同步 thresholds.ptz
PREPARE_MAX_ATTEMPTS = 3                      # 上仰上限守卫：最多下俯让行程次数
DIRECTIONS = ("left", "right", "up", "down")  # 依次验证的方向
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = PROJECT_ROOT / "reports" / "ptz_api_case"


def _kinematics() -> PtzKinematics:
    """按 config 的 ptz_kinematics 段构建换算关系。"""
    k = cfg.ptz_kinematics
    return PtzKinematics(raw_per_deg=k.raw_per_deg,
                         pan_wrap_deg=k.pan_wrap_deg,
                         tilt_wrap_deg=k.tilt_wrap_deg,
                         tilt_up_limit_deg=k.tilt_up_limit_deg)


def _ensure_up_room(ptz_api: PtzClient, preview: PreviewPage,
                    k: PtzKinematics, pos: PtzPosition) -> PtzPosition:
    """上仰上限守卫：up 起始距上限不足最小行程时，先下俯让出行程（非故障）。

    俯仰为 330° 环绕、上仰上限固定在上仰 90°（原生 9000）。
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
        logger.warning(f"起始位置距上仰上限仅 {room:.2f}°"
                       f"(< {min_delta:.1f}°)，云台顶到上限无法上仰；"
                       "先执行一次下俯预留行程（非故障）")
        preview.ptz.move_and_hold("down", duration_ms=MOVE_DURATION_MS)
        assert_ptz_stopped(ptz_api.get_position)
        pos = ptz_api.get_position()
        logger.info(f"预留后位置: {k.describe(pos)}, "
                    f"距上仰上限 {k.up_limit_distance_deg(pos):.2f}°")
    room = k.up_limit_distance_deg(pos)
    if room < min_delta:
        logger.warning(f"{PREPARE_MAX_ATTEMPTS} 次下俯后距上仰上限仍仅 "
                       f"{room:.2f}°，up 判定可能受上限限制")
    return pos


def move_and_assert(ptz_api: PtzClient, preview: PreviewPage,
                    direction: str) -> None:
    """单个方向完整链路：等停 -> 记 before -> UI 转动 -> 等停 -> 记 after -> 方向断言。

    先等云台静止再记 before，避免上一次动作污染差值；
    up 方向额外走上仰上限守卫（必要时先下俯让行程）；
    断言失败时留存现场后重新抛出 AssertionError。
    """
    k = _kinematics()

    # 1. 前置：确保云台静止（轮询接口收敛判停，参数取自 config thresholds.ptz）
    assert_ptz_stopped(ptz_api.get_position)
    pos = ptz_api.get_position()

    # 上仰上限守卫：up 起始若逼近上限，先下俯让出行程（环境限制，非故障）
    if direction == "up":
        pos = _ensure_up_room(ptz_api, preview, k, pos)

    before = pos
    logger.info(f"[{direction}] before: {k.describe(before)}")

    # 2. UI 触发转动（move_and_hold 内部自动打标 t_start/t_end）
    preview.ptz.move_and_hold(direction, duration_ms=MOVE_DURATION_MS)
    logger.debug(f"[{direction}] 动作打标: {preview.ptz.last_action}")
    logger.info(f"[{direction}] UI 长按 {MOVE_DURATION_MS / 1000:.0f} 秒完成，"
                "等待停止...")

    # 3. 等待云台停止后记录 after
    assert_ptz_stopped(ptz_api.get_position)
    after = ptz_api.get_position()
    logger.info(f"[{direction}] after:  {k.describe(after)}")

    # 4. 接口断言：方向正确 + 角度幅度达标（阈值/方向期望取自 config）
    try:
        assert_ptz_moved(before, after, direction)
        logger.success(f"[{direction}] 接口判定通过")
    except AssertionError as e:
        _save_evidence(preview, direction, before, after, str(e), k)
        raise


def _save_evidence(preview: PreviewPage, direction: str,
                   before: PtzPosition, after: PtzPosition,
                   msg: str, k: PtzKinematics) -> None:
    """断言失败时留存现场：页面截图 + 原始/角度/打标数据 JSON（同目录归档）。"""
    store = EvidenceStore(EVIDENCE_DIR)
    preview.screenshot(f"fail_{direction}", save_dir=store.run_dir)
    store.save_json(f"fail_{direction}", {
        "reason": msg,
        "before": {"raw": asdict(before), "describe": k.describe(before)},
        "after": {"raw": asdict(after), "describe": k.describe(after)},
        "delta_deg": {
            "pan": k.delta_deg(before, after, "pan"),
            "tilt": k.delta_deg(before, after, "tilt"),
        },
        "action_log": preview.ptz.action_log,
    })
    logger.error(f"[{direction}] 证据已存至 {store.run_dir}")


def main() -> None:
    # 前置检查：Web UI 与接口需指向同一台球机
    site_host = urlparse(cfg.site.url).hostname
    api_host = urlparse(cfg.device_api.base_url).hostname
    if site_host != api_host:
        logger.warning(f"站点 {site_host} 与接口主机 {api_host} 不一致，"
                       "请确认是同一台球机，否则断言无意义")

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
        for direction in DIRECTIONS:
            try:
                move_and_assert(ptz_api, preview, direction)
            except AssertionError as e:
                failed.append(direction)
                logger.error(f"[{direction}] 用例失败: {e}")
            except TransportError as e:
                transport_err = e
                logger.error(f"设备接口异常，终止: {e}")
                break

        browser.close()

    if transport_err is not None:
        raise SystemExit(f"设备接口异常: {transport_err}")
    if failed:
        raise SystemExit(f"失败方向: {failed}")
    logger.success("全部方向接口判定通过")


if __name__ == "__main__":
    main()
