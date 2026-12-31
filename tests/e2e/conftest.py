"""e2e fixtures：设备接口客户端 + 浏览器会话（session 级复用）。

资源编排（测试统一走 pytest 后由本文件负责）：
浏览器启动/登录/进预览/速度固定整个 session 只做一次，
方向与变倍用例共享同一登录会话（pytest 默认按序串行，符合物理设备的状态依赖）。
新采样链路（PtzPoller 专线程常驻采样）同样 session 级起停一次：
等停/取现值经 StopDetector/PtzStore 走常驻采样，而非逐次轮询设备。

报告侧：用例通过 reporting.artifacts 登记失败证据，由本 conftest 的
pytest_runtest_makereport 钩子统一附加到 Allure（setup/call/teardown 失败均覆盖，
并兜底截图、页面信息与 loguru 日志切片）。
"""

import re
from pathlib import Path
from urllib.parse import urlparse

import allure
import pytest
from playwright.sync_api import sync_playwright
from playwright.async_api import async_playwright

from browser.login.login_page import LoginPage
from browser.preview.preview_page import PreviewPage
from browser.runtime import AsyncObjectProxy, BrowserRuntime
from cases.ptz_api_case import MOVE_SPEED
from client.ptz_client import PtzClient
from config import cfg
from config.logger import effective_level, logger
from consumers import StopDetector
from core.ptz import MirrorTracker
from devices.ptz import PtzPoller
from devices.rtsp import RtspStreamPoller
from devices.watchdog import WatchdogService
from reporting import (
    case_evidence_root,
    clear_artifacts,
    evidence_dir,
    record_artifact,
    take_artifacts,
)
_ACTIVE_PAGE = None
_ACTIVE_STOP = None       # StopController（watchdog 触发置位，pytest 钩子消费）
_WATCHDOG_SERVICE = None  # WatchdogService（watchdog_service 夹具暴露给用例）
_LOG_LINES: list[str] = []
_LOG_SINK_ID: int | None = None


def _safe_name(text: str) -> str:
    """把 nodeid 规整为可用于 Windows 文件名的片段。"""
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", text).strip("_")
    return cleaned[:80] or "test"


def _attach_artifact(artifact) -> None:
    """把登记的单个证据文件附加到 Allure（无上下文时静默跳过）。"""
    try:
        types = {
            "image/png": allure.attachment_type.PNG,
            "application/json": allure.attachment_type.JSON,
            "text/plain": allure.attachment_type.TEXT,
        }
        allure.attach.file(
            str(artifact.path),
            name=artifact.name,
            attachment_type=types.get(artifact.mime, allure.attachment_type.TEXT),
        )
    except Exception as e:
        logger.debug(f"跳过 Allure 附加 {artifact.name}: {e}")


def _attach_path(path: Path, name: str, mime: str) -> None:
    """按路径临时附加单个证据文件。"""
    try:
        types = {
            "image/png": allure.attachment_type.PNG,
            "application/json": allure.attachment_type.JSON,
            "text/plain": allure.attachment_type.TEXT,
        }
        allure.attach.file(
            str(path),
            name=name,
            attachment_type=types.get(mime, allure.attachment_type.TEXT),
        )
    except Exception as e:
        logger.debug(f"跳过 Allure 附加 {name}: {e}")


def _attach_text(body: str, name: str) -> None:
    """附加文本内容（页面信息/日志切片）。"""
    try:
        allure.attach(body, name=name, attachment_type=allure.attachment_type.TEXT)
    except Exception as e:
        logger.debug(f"跳过 Allure 文本附加 {name}: {e}")


def _fallback_screenshot(item, phase: str) -> Path | None:
    """用例失败时对当前页面兜底截图（setup 阶段由 preview 夹具自行处理）。"""
    page = _ACTIVE_PAGE
    if page is None:
        return None
    try:
        out_dir = evidence_dir(case_evidence_root("ptz_api_case"))
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"fail_{phase}_{_safe_name(item.nodeid)}.png"
        page.screenshot(path=str(path), full_page=True)
        return path
    except Exception as e:
        logger.debug(f"失败兜底截图失败: {e}")
        return None


def _capture_setup_failure(page, exc: Exception) -> None:
    """preview 夹具 setup 失败时先截图留证再关闭浏览器。"""
    try:
        out_dir = evidence_dir(case_evidence_root("ptz_api_case"))
        out_dir.mkdir(parents=True, exist_ok=True)
        png = out_dir / "fail_setup_screenshot.png"
        page.screenshot(path=str(png), full_page=True)
        record_artifact(png, name="fail_setup_screenshot", mime="image/png")
        info = out_dir / "fail_setup_page_info.txt"
        info.write_text(
            "\n".join(
                [
                    "phase=setup",
                    f"url={page.url}",
                    f"title={page.title()}",
                    f"error={exc}",
                ]
            ),
            encoding="utf-8",
        )
        record_artifact(info, name="fail_setup_page_info", mime="text/plain")
    except Exception as e:
        logger.debug(f"setup 失败留证失败: {e}")


def _attach_page_info(item, report, artifacts) -> None:
    """附加失败阶段/页面 URL/标题/异常摘要（setup 已有页面信息时不重复）。"""
    if any(a.name == "fail_setup_page_info" for a in artifacts):
        return
    lines = [
        f"phase={report.when}",
        f"nodeid={item.nodeid}",
        f"outcome={report.outcome}",
    ]
    page = _ACTIVE_PAGE
    if page is not None:
        try:
            lines.append(f"url={page.url}")
        except Exception:
            pass
        try:
            lines.append(f"title={page.title()}")
        except Exception:
            pass
    if report.failed:
        error_text = getattr(report, "longreprtext", str(report.longrepr))
        lines.append(f"error={error_text[:2000]}")
    _attach_text("\n".join(lines), f"page_info_{report.when}")


def _attach_logs(phase: str) -> None:
    """附加当前用例的 loguru 日志切片（最多保留最后 300 行/30000 字符）。"""
    if not _LOG_LINES:
        return
    text = "\n".join(_LOG_LINES[-300:])
    if len(text) > 30000:
        text = text[-30000:]
    _attach_text(text, f"loguru_{phase}")


def pytest_addoption(parser):
    """看门狗停止演示开关（演示会真实终止会话，默认跳过）。"""
    parser.addoption(
        "--watchdog-stop-demo", action="store_true", default=False,
        help="启用看门狗停止演示用例（页面无图 -> 终止会话）")


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "watchdog_stop: 看门狗停止演示（默认跳过，--watchdog-stop-demo 启用）")


def pytest_collection_modifyitems(config, items):
    """默认跳过停止演示用例（避免正常 e2e 会话被终止）。"""
    if config.getoption("--watchdog-stop-demo"):
        return
    skip = pytest.mark.skip(reason="停止演示默认跳过：--watchdog-stop-demo 启用")
    for item in items:
        if "watchdog_stop" in item.keywords:
            item.add_marker(skip)


def pytest_sessionstart(session) -> None:
    """会话级日志收集 sink：保留环形缓冲，失败时随报告附加切片。"""
    global _LOG_SINK_ID

    def _sink(message):
        _LOG_LINES.append(str(message).rstrip())
        if len(_LOG_LINES) > 2000:
            del _LOG_LINES[:500]

    _LOG_SINK_ID = logger.add(
        _sink,
        level=effective_level(),
        format="{time:HH:mm:ss.SSS} | {level: <7} | {message}",
    )


def pytest_sessionfinish(session, exitstatus) -> None:
    """会话结束移除日志 sink。"""
    global _LOG_SINK_ID
    if _LOG_SINK_ID is not None:
        try:
            logger.remove(_LOG_SINK_ID)
        except ValueError:
            pass
        _LOG_SINK_ID = None


def pytest_runtest_logstart(nodeid, location) -> None:
    """每个用例开始时重置证据收集器与日志切片。"""
    clear_artifacts()
    _LOG_LINES.clear()


def pytest_runtest_protocol(item, nextitem):
    """watchdog 已触发停止时，不再运行下一个用例，立即终止会话。"""
    stop = _ACTIVE_STOP
    if stop is not None and stop.triggered():
        pytest.exit(f"预览看门狗终止会话: {stop.reason}", returncode=1)
    return None   # 继续默认执行协议


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """任何阶段失败都附加证据：登记产物 + 兜底截图 + 页面信息 + 日志切片。"""
    outcome = yield
    report = outcome.get_result()
    if not report.failed:
        return
    artifacts = take_artifacts()
    for artifact in artifacts:
        _attach_artifact(artifact)
    if not any(a.mime == "image/png" for a in artifacts):
        shot = _fallback_screenshot(item, report.when)
        if shot is not None:
            _attach_path(shot, f"fail_{report.when}_screenshot", "image/png")
    _attach_page_info(item, report, artifacts)
    _attach_logs(report.when)


@pytest.fixture(scope="session")
def ptz_api() -> PtzClient:
    """设备接口客户端（Web UI 与接口须指向同一台球机，否则断言无意义）。"""
    site_host = urlparse(cfg.site.url).hostname
    api_host = urlparse(cfg.device_api.base_url).hostname
    if site_host != api_host:
        logger.warning(
            f"站点 {site_host} 与接口主机 {api_host} 不一致，"
            "请确认是同一台球机，否则断言无意义"
        )
    return PtzClient.from_config()


@pytest.fixture(scope="session")
def ptz_sampler(ptz_api: PtzClient):
    """新采样链路：专线程常驻采样整个会话（query 复用 ptz_api 的客户端）。

    PtzPoller 一次性生命周期与 session 作用域天然匹配：起停各一次；
    空闲期以 IDLE 心跳采样，保持缓存新鲜与断连感知。
    """
    with PtzPoller(query=ptz_api.get_position) as ptz:
        yield ptz


@pytest.fixture(scope="session")
def rtsp_info() -> RtspStreamPoller:
    """RTSP 流信息轮询（session 级，独立于浏览器轨道）：ffprobe 周期探流。

    流参数样本（编码/分辨率/码率/帧率/GOP + 原始 JSON）供用例断言与保存，
    并作为看门狗的 RTSP 交叉诊断数据源；探测失败按 stale 呈现，不阻塞会话。
    """
    info = cfg.rtsp.info
    with RtspStreamPoller(
        cfg.rtsp.url,
        interval_ms=info.interval_ms,
        query_timeout_ms=info.query_timeout_ms,
        keep_frames=info.keep_frames,
        gop_frames=info.gop_frames,
    ) as rtsp:
        yield rtsp


@pytest.fixture()
def stop_detector(ptz_sampler: PtzPoller) -> StopDetector:
    """判停消费方：每用例新建（需求登记随用例进出释放，节奏自动回落）。"""
    return StopDetector(ptz_sampler.store, ptz_sampler.manager)


@pytest.fixture(scope="session")
def mirror() -> MirrorTracker:
    """镜像观测收集器（session 级）：各方向用例判定通过后记录，汇总用例成对归类。"""
    return MirrorTracker()


def _preview_sync():
    """sync 轨（回退开关 runtime.mode=sync）：原同步 Playwright 逻辑。"""
    global _ACTIVE_PAGE
    logger.info("启动浏览器（系统 Chrome）并登录内网站点")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=cfg.site.headless)
        page = None
        try:
            context = browser.new_context(
                ignore_https_errors=cfg.site.ignore_https_errors
            )
            page = context.new_page()
            _ACTIVE_PAGE = page

            login = LoginPage(page, url=cfg.site.url, name="login")
            login.goto()
            login.wait_ready()
            assert login.login(cfg.login.username, cfg.login.password), "登录失败，终止"

            view = PreviewPage(page, url=cfg.site.url, name="preview")
            view.open()
            view.speed.set(MOVE_SPEED)
            logger.info(f"进入实时预览，云台速度固定为 {MOVE_SPEED}（标定基准）")
            yield view
        except Exception as exc:
            if page is not None:
                _capture_setup_failure(page, exc)
            raise
        finally:
            _ACTIVE_PAGE = None
            browser.close()


@pytest.fixture(scope="session")
def preview(rtsp_info: RtspStreamPoller) -> PreviewPage:
    """登录内网站点并进入实时预览，云台速度固定到阈值标定基准。

    浏览器轨道由 config runtime.mode 决定：
        brt -> BrowserRuntime 专线程事件循环（async playwright + 预览看门狗）；
        sync -> 原同步 Playwright（回退开关，无看门狗）。
    """
    global _ACTIVE_PAGE, _ACTIVE_STOP, _WATCHDOG_SERVICE
    if cfg.runtime.mode != "brt":
        yield from _preview_sync()
        return

    logger.info("启动浏览器（系统 Chrome，BRT 轨）并登录内网站点")
    runtime = BrowserRuntime()
    runtime.start()
    pw = runtime.run(async_playwright().start())
    browser = runtime.run(
        pw.chromium.launch(channel="chrome", headless=cfg.site.headless))
    context = None
    page = None
    watchdog = None
    try:
        context = runtime.run(
            browser.new_context(ignore_https_errors=cfg.site.ignore_https_errors))
        async_page = runtime.run(context.new_page())
        page = AsyncObjectProxy(async_page, runtime)
        _ACTIVE_PAGE = page

        login = LoginPage(page, url=cfg.site.url, name="login")
        login.goto()
        login.wait_ready()
        assert login.login(cfg.login.username, cfg.login.password), "登录失败，终止"

        view = PreviewPage(page, url=cfg.site.url, name="preview")
        view.open()
        view.speed.set(MOVE_SPEED)
        logger.info(f"进入实时预览，云台速度固定为 {MOVE_SPEED}（标定基准）")

        if cfg.watchdog.enabled:
            watchdog = WatchdogService(
                runtime, async_page, context,
                rtsp_store=rtsp_info.store,
                page_interval_ms=cfg.watchdog.page_interval_ms,
                window_ms=cfg.watchdog.window_ms,
                min_valid_in_window=cfg.watchdog.min_valid_in_window,
                consecutive_windows=cfg.watchdog.consecutive_windows,
                warmup_windows=cfg.watchdog.warmup_windows,
                rtsp_min_valid=cfg.watchdog.rtsp_min_valid,
                evidence_root=case_evidence_root("watchdog"),
            )
            watchdog.start()
            _WATCHDOG_SERVICE = watchdog
            _ACTIVE_STOP = watchdog.stop_controller
        yield view
    except Exception as exc:
        if page is not None:
            _capture_setup_failure(page, exc)
        raise
    finally:
        _ACTIVE_PAGE = None
        _ACTIVE_STOP = None
        _WATCHDOG_SERVICE = None
        if watchdog is not None:
            watchdog.stop()
        closers = [browser.close, pw.stop]
        if context is not None:
            closers.insert(0, context.close)
        for close in closers:
            if runtime.is_running:
                try:
                    runtime.run(close(), timeout_s=15)
                except Exception as exc:
                    logger.warning(f"BRT 收尾步骤失败（继续下一项）: {exc}")
        runtime.stop()


@pytest.fixture(scope="session")
def watchdog_service(preview) -> WatchdogService:
    """预览看门狗服务（依赖 preview 保证 BRT/看门狗已按序建立）。

    watchdog 用例按字母序先于 preview 用例收集，若不依赖 preview 夹具，
    session 级 BRT 尚未启动时 _WATCHDOG_SERVICE 恒为 None 而被误判未启用。
    """
    if _WATCHDOG_SERVICE is None:
        pytest.skip("预览看门狗未启用（runtime.mode!=brt 或 watchdog.enabled=false）")
    return _WATCHDOG_SERVICE
