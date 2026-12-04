# -*- coding: utf-8 -*-
"""预览页用例：一条用例对应一个函数，main 统一编排调用。

页面操作经 PreviewPage 的功能块组件发起：
  preview.ptz / preview.speed / preview.extend / preview.tools
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from config import cfg
from config.logger import logger
from browser.login.login_page import LoginPage
from browser.preview.preview_page import PreviewPage

STEP_DELAY_MS = 3000


def step(page, msg: str) -> None:
    """执行一个操作并停顿约 3 秒。"""
    logger.info(msg)
    page.wait_for_timeout(STEP_DELAY_MS)


def test_ptz_direction(preview: PreviewPage) -> None:
    preview.ptz.hold_zoom(5000)
    step(preview.page, "长按变倍缩小 5 秒")
    duration_ms = 2000
    """用例：云台 8 方向移动与长按。"""
    step(preview.page, f"开始 8 方向各长按 {duration_ms/1000} 秒")
    preview.ptz.press_all(duration_ms)


def test_ptz_speed(preview: PreviewPage) -> None:
    """用例：云台速度调节与边界。"""

    preview.speed.speed_panel(rounds=10)
    step(preview.page, "速度面板左右滑动 10 轮")
    preview.speed.set(8)
    step(preview.page, "速度 钳制到 8")
    for _ in range(7):
        preview.speed.decrease(1)
        step(preview.page, "逐级减小速度 1 档")
        preview.ptz.move_and_hold("left", 3000)
        step(preview.page, "长按方向键左键 3 秒")

    preview.speed.set(8)
    step(preview.page, "速度 钳制到 8")


def test_ptz_lens(preview: PreviewPage) -> None:
    """用例：变倍/聚焦/光圈。"""
    multiplier = 4
    preview.ptz.zoom(multiplier)
    step(preview.page, f"变倍放大 {multiplier} 档")
    preview.ptz.zoom(-multiplier)
    step(preview.page, f"变倍缩小 {multiplier} 档")
    preview.ptz.focus(multiplier)
    step(preview.page, f"聚焦近焦 {multiplier} 档")
    preview.ptz.focus(-multiplier)
    step(preview.page, f"聚焦远焦 {multiplier} 档")
    preview.ptz.iris(-multiplier)
    step(preview.page, f"光圈减小 {multiplier} 档")
    preview.ptz.iris(multiplier)
    step(preview.page, f"光圈增大 {multiplier} 档")



def test_preset(preview: PreviewPage) -> None:
    """用例：随机变倍转向后设置预置点，再依次调用。"""
    directions = list(preview.ptz.DIRECTIONS)
    for index in ("1", "2", "3"):
        preview.ptz.zoom(random.choice((-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6)))
        step(preview.page, "随机变倍")
        preview.ptz.move(random.choice(directions), count=random.randint(3, 7))
        step(preview.page, "随机转向")
        preview.ptz.preset_set(index)
        step(preview.page, f"设置预置点 {index}")
    for index in ("1", "2", "3"):
        preview.ptz.preset_call(index)
        step(preview.page, f"调用预置点 {index}")


def test_tool_box(preview: PreviewPage) -> None:
    """用例：视频工具箱功能。"""
    preview.tools.set_size("default")
    step(preview.page, "视频尺寸全屏")
    preview.tools.set_size("original")
    step(preview.page, "视频尺寸原始")
    preview.tools.set_size("fit")
    step(preview.page, "视频尺寸自适应")


def test_extend(preview: PreviewPage) -> None:
    """用例：扩展功能。"""
    preview.extend.open()
    step(preview.page, "打开扩展功能面板")

    preview.extend.use_3d()
    step(preview.page, "3D 定位")
    preview.tools.draw_box()
    step(preview.page, "3D 定位画框")
    preview.ptz.hold_zoom(5000)
    step(preview.page, "长按变倍缩小 5 秒")

    preview.extend.area_focus()
    step(preview.page, "区域聚焦")
    preview.tools.draw_box()
    step(preview.page, "区域聚焦画框")

    preview.extend.zone_exposure()
    step(preview.page, "区域曝光")
    preview.tools.draw_box()
    step(preview.page, "区域曝光画框")

    preview.extend.auto_scan()
    step(preview.page, "自动扫描")
    preview.extend.voice()
    step(preview.page, "语音对讲")
    preview.extend.auto_scan()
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
        test_ptz_lens(preview)
        test_ptz_direction(preview)
        test_ptz_speed(preview)
        test_preset(preview)
        test_extend(preview)
        test_tool_box(preview)


        logger.success("预览页全部用例执行完成")
        browser.close()


if __name__ == "__main__":
    main()
