# -*- coding: utf-8 -*-
"""预览看门狗 e2e：常驻采样 + 窗口判定结论验证（健康路径，默认收集）。

停止路径（页面无图 -> 会话终止）见 manual/test_watchdog_stop_demo.py：
演示用例默认跳过，需要 --watchdog-stop-demo 显式启用。
"""

import time

import allure
import pytest

from config import cfg

pytestmark = [pytest.mark.e2e]

VERDICT_TIMEOUT_MS = 80000   # 最长等到第 2 个判定窗口（warmup 1 + 判定 1）
FIRST_SAMPLE_TIMEOUT_MS = 10000  # 等看门狗首拍落地（启动后第一拍需 ~1 个采样周期）


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("网页预览看门狗")
@allure.story("常驻采样")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("看门狗双通道常驻采样与窗口判定")
def test_watchdog_samples_and_verdicts(watchdog_service):
    """双通道持续采样且页面窗口判定为有图（RTSP 通道仅诊断）。"""
    with allure.step("页面通道持续采样（最新帧新鲜）"):
        fresh_window = cfg.watchdog.page_interval_ms * 4 + 1000
        deadline = time.monotonic() + FIRST_SAMPLE_TIMEOUT_MS / 1000
        while not watchdog_service.page_store.is_fresh(fresh_window):
            if time.monotonic() >= deadline:
                pytest.fail("页面通道采样停滞：最新样本超出新鲜窗口")
            time.sleep(0.5)

    with allure.step(f"等待首个窗口判定结论（<= {VERDICT_TIMEOUT_MS}ms）"):
        deadline = time.monotonic() + VERDICT_TIMEOUT_MS / 1000
        verdict = watchdog_service.latest_verdict
        while verdict is None and time.monotonic() < deadline:
            time.sleep(1.0)
            verdict = watchdog_service.latest_verdict
    assert verdict is not None, "看门狗在预期时间内未产生窗口判定"
    allure.attach(verdict.diagnose(), name="窗口判定结论",
                  attachment_type=allure.attachment_type.TEXT)

    with allure.step("页面窗口判定为有图"):
        assert verdict.page_ok, f"页面无图: {verdict.diagnose()}"
