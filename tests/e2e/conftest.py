# -*- coding: utf-8 -*-
"""e2e fixtures：设备接口客户端 + 浏览器会话（session 级复用）。

对应 cases/ptz_api_case.py::main() 的资源编排逻辑：
浏览器启动/登录/进预览/速度固定整个 session 只做一次，
方向与变倍用例共享同一登录会话（pytest 默认按序串行，符合物理设备的状态依赖）。
新采样链路（PtzPoller 专线程常驻采样）同样 session 级起停一次：
等停/取现值经 StopDetector/PtzStore 走常驻采样，而非逐次轮询设备。
"""

from pathlib import Path
from urllib.parse import urlparse

import pytest
from playwright.sync_api import sync_playwright

from browser.login.login_page import LoginPage
from browser.preview.preview_page import PreviewPage
from cases.ptz_api_case import MOVE_SPEED
from client.ptz_client import PtzClient
from config import cfg
from config.logger import logger
from consumers import StopDetector
from core.ptz import MirrorTracker
from devices.ptz import PtzPoller


@pytest.fixture(scope="session")
def ptz_api() -> PtzClient:
    """设备接口客户端（Web UI 与接口须指向同一台球机，否则断言无意义）。"""
    site_host = urlparse(cfg.site.url).hostname
    api_host = urlparse(cfg.device_api.base_url).hostname
    if site_host != api_host:
        logger.warning(f"站点 {site_host} 与接口主机 {api_host} 不一致，"
                       "请确认是同一台球机，否则断言无意义")
    return PtzClient.from_config()


@pytest.fixture(scope="session")
def ptz_sampler(ptz_api: PtzClient):
    """新采样链路：专线程常驻采样整个会话（query 复用 ptz_api 的客户端）。

    PtzPoller 一次性生命周期与 session 作用域天然匹配：起停各一次；
    空闲期以 IDLE 心跳采样，保持缓存新鲜与断连感知。
    """
    with PtzPoller(query=ptz_api.get_position) as ptz:
        yield ptz


@pytest.fixture()
def stop_detector(ptz_sampler: PtzPoller) -> StopDetector:
    """判停消费方：每用例新建（需求登记随用例进出释放，节奏自动回落）。"""
    return StopDetector(ptz_sampler.store, ptz_sampler.manager)


@pytest.fixture(scope="session")
def mirror() -> MirrorTracker:
    """镜像观测收集器（session 级）：各方向用例判定通过后记录，汇总用例成对归类。"""
    return MirrorTracker()


@pytest.fixture(scope="session")
def preview() -> PreviewPage:
    """登录内网站点并进入实时预览，云台速度固定到阈值标定基准。"""
    logger.info("启动浏览器（系统 Chrome）并登录内网站点")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=cfg.site.headless)
        try:
            context = browser.new_context(
                ignore_https_errors=cfg.site.ignore_https_errors)
            page = context.new_page()

            login = LoginPage(page, url=cfg.site.url, name="login")
            login.goto()
            login.wait_ready()
            assert login.login(cfg.login.username, cfg.login.password), \
                "登录失败，终止"

            view = PreviewPage(page, url=cfg.site.url, name="preview")
            view.open()
            view.speed.set(MOVE_SPEED)
            logger.info(f"进入实时预览，云台速度固定为 {MOVE_SPEED}（标定基准）")
            yield view
        finally:
            browser.close()


def pytest_sessionfinish(session, exitstatus) -> None:
    """写 Allure 环境信息：报告首页环境区显示站点/接口/阈值等关键配置。

    仅在带 --alluredir 运行时生效；单测直跑（未加载本 conftest）不受影响。
    值只写 ASCII：Allure 按 Java Properties（ISO-8859-1）读取，非 ASCII 会乱码。
    """
    alluredir = session.config.getoption("--alluredir", default=None)
    if not alluredir:
        return
    t = cfg.thresholds.ptz
    lines = [
        f"site.url={cfg.site.url}",
        f"device_api.base_url={cfg.device_api.base_url}",
        f"browser=chrome({'headless' if cfg.site.headless else 'headed'})",
        f"ptz.speed={MOVE_SPEED}",
        f"ptz.min_delta_deg={t.min_delta_deg}",
        f"ptz.zoom_min_delta_raw={t.zoom_min_delta_raw}",
        f"ptz.stop_count={t.stop_count} @ {t.poll_interval_ms}ms",
    ]
    out = Path(alluredir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.properties").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
