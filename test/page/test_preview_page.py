# -*- coding: utf-8 -*-
"""预览页操作测试：一条用例对应一个函数，main 统一调用。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from playwright.sync_api import sync_playwright

from config import cfg
from config.logger import logger
from pages.login.login_page import LoginPage
from pages.preview.preview_page import PreviewPage

STEP_DELAY_MS = 3000


def step(page, msg: str) -> None:
    """执行一个操作并停顿约 3 秒。"""
    logger.info(msg)
    page.wait_for_timeout(STEP_DELAY_MS)



def test_ptz_direction(preview: PreviewPage) -> None:
    """用例：云台 8 方向移动与长按。"""
    for direction in preview._PTZ_DIR:
        preview.ptz_move(direction, count=2)
        step(preview.page, f"云台{direction} 移动")
    preview.ptz_press_all(1000)
    step(preview.page, "8 方向各长按 1 秒")


def test_ptz_lens(preview: PreviewPage) -> None:
    """用例：变倍/聚焦/光圈。"""
    preview.ptz_zoom(6)
    step(preview.page, "变倍放大 6 档")
    preview.ptz_zoom(-6)
    step(preview.page, "变倍缩小 6 档")
    preview.ptz_focus(5)
    step(preview.page, "聚焦近焦 5 档")
    preview.ptz_focus(-5)
    step(preview.page, "聚焦远焦 5 档")
    preview.ptz_iris(2)
    step(preview.page, "光圈增大 2 档")
    preview.ptz_iris(-2)
    step(preview.page, "光圈减小 2 档")


def test_ptz_speed(preview: PreviewPage) -> None:
    """用例：云台速度调节与边界。"""
    preview.ptz_speed_panel(rounds=5)
    step(preview.page, "速度面板左右滑动 5 轮")
    preview.increase_speed(2)
    step(preview.page, "增大速度 2 档")
    preview.decrease_speed(1)
    step(preview.page, "减小速度 1 档")
    preview.set_speed(5)
    step(preview.page, "调整速度到 5")
    preview.set_speed(0)
    step(preview.page, "速度设 0 钳制到 1")
    preview.set_speed(99)
    step(preview.page, "速度设 99 钳制到 8")


def test_preset(preview: PreviewPage) -> None:
    """用例：预置点设置与调用。"""
    preview.preset_set("1")
    step(preview.page, "设置预置点 1")
    preview.preset_call("1")
    step(preview.page, "调用预置点 1")


def test_extend(preview: PreviewPage) -> None:
    """用例：扩展功能。"""
    preview.open_extend()
    step(preview.page, "打开扩展功能面板")
    preview.extend_3d()
    step(preview.page, "3D 定位")
    preview.extend_area_focus()
    step(preview.page, "区域聚焦")
    preview.extend_zone_exposure()
    step(preview.page, "区域曝光")
    preview.extend_auto_scan()
    step(preview.page, "自动扫描")
    preview.extend_voice()
    step(preview.page, "语音对讲")
    preview.extend_auto_scan()
    step(preview.page, "自动扫描")

    


def main() -> None:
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
        step(page, "进入实时预览视图")

        test_ptz_direction(preview)
        test_ptz_lens(preview)
        test_ptz_speed(preview)
        test_preset(preview)
        test_extend(preview)

        logger.success("预览页全部用例执行完成")
        browser.close()


if __name__ == "__main__":
    main()