# -*- coding: utf-8 -*-
"""停止路径演示：页面无图 -> 连续 2 个窗口判定 -> 终止测试会话。

默认跳过（会真实终止 pytest 会话），显式启用：
    pytest tests/e2e/manual --watchdog-stop-demo -m e2e

流程：导航到 about:blank 使预览元素消失 -> 截图采样全失败 ->
warmup 窗口跳过 -> 第 2、3 个窗口连续无图 -> StopController 触发 ->
页面上下文被关闭（当前用例不再操作页面） -> 会话在下一用例边界退出。
"""

import time

import allure
import pytest

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.watchdog_stop,
]

TRIGGER_TIMEOUT_S = 60   # warmup 1 窗口 + 判定 2 窗口 + 采样余量


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("网页预览看门狗")
@allure.story("无图停止")
@allure.severity(allure.severity_level.BLOCKER)
@allure.title("页面无图时看门狗终止会话（演示，需显式启用）")
def test_watchdog_stops_session_when_no_video(watchdog_service, preview):
    """导航离开预览页模拟无图，验证看门狗按连续窗口触发停止。"""
    stop = watchdog_service.stop_controller

    with allure.step("导航到空白页模拟预览无图"):
        preview.page.goto("about:blank")

    with allure.step(f"等待看门狗触发停止（连续 {2} 个无图窗口，"
                    f"<= {TRIGGER_TIMEOUT_S}s）"):
        triggered = stop.wait(timeout_s=TRIGGER_TIMEOUT_S)

    assert triggered, (
        f"{TRIGGER_TIMEOUT_S}s 内看门狗未触发停止；"
        f"当前判定: {watchdog_service.latest_verdict}")
    allure.attach(stop.reason, name="停止原因",
                  attachment_type=allure.attachment_type.TEXT)
    verdict = watchdog_service.latest_verdict
    if verdict is not None:
        allure.attach(verdict.diagnose(), name="末次窗口判定",
                      attachment_type=allure.attachment_type.TEXT)
