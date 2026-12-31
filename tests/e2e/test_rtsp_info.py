# -*- coding: utf-8 -*-
"""RTSP 流参数轮询 e2e：常驻探流 -> 样本保存与双通道交叉记录。

流参数（编码/Profile/分辨率/码率/帧率/GOP + ffprobe 原始 JSON）随样本保存，
供用例断言、Allure 证据留存，并作为看门狗 RTSP 交叉诊断数据源
（页面无图 + RTSP 流正常 = 浏览器层问题；两路皆异常 = 设备侧问题）。
"""

import time

import allure
import pytest

from browser.preview.preview_page import PreviewPage
from config import cfg
from devices.rtsp import raw_json_text
from devices.web_preview import WebPreviewPoller

pytestmark = pytest.mark.e2e

READY_TIMEOUT_MS = 45000  # 首拍探流含 RTSP 握手（1~3s）+ 周期余量
GOP_TIMEOUT_S = 90  # GOP 估算需读 300 帧（25fps 流约 12s + 握手余量）


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("RTSP 流参数")
@allure.story("流参数轮询")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("RTSP 流参数采样与字段保存")
def test_rtsp_stream_info_ready(rtsp_info):
    """流参数就绪：样本新鲜且关键字段完整，参数表与原始 JSON 附报告。"""
    interval = cfg.rtsp.info.interval_ms
    with allure.step(f"等待首个流参数样本（周期 {interval}ms，超时 {READY_TIMEOUT_MS}ms）"):
        deadline = time.monotonic() + READY_TIMEOUT_MS / 1000
        latest = None
        while time.monotonic() < deadline:
            try:
                latest = rtsp_info.store.latest(max_age_ms=interval * 3)
                break
            except Exception:
                time.sleep(1.0)
    assert latest is not None, (
        f"{READY_TIMEOUT_MS}ms 内 RTSP 流参数样本不可用（探测持续失败，"
        f"store: {rtsp_info.store.stale_reason or '空'}）"
    )

    with allure.step("关键字段断言（编码/分辨率/帧率）"):
        assert latest.codec, f"编码格式缺失: {latest.describe()}"
        assert latest.width and latest.height, "流分辨率缺失"
        assert latest.r_frame_rate and latest.r_frame_rate > 0, "实时帧率缺失"

    allure.attach(latest.describe(), name="RTSP 流参数",
                  attachment_type=allure.attachment_type.TEXT)
    allure.attach(raw_json_text(latest), name="ffprobe 原始 JSON",
                  attachment_type=allure.attachment_type.JSON)


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("RTSP 流参数")
@allure.story("GOP 估算")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("RTSP GOP（I帧间隔）后台估算")
def test_rtsp_gop_estimated(rtsp_info):
    """cfg.rtsp.info.gop_frames>0 时，启动后 GOP 后台估算完成并写入样本。"""
    if not cfg.rtsp.info.gop_frames:
        pytest.skip("GOP 估算未启用（cfg.rtsp.info.gop_frames=0）")
    with allure.step(f"等待后台 GOP 估算完成（<= {GOP_TIMEOUT_S}s）"):
        deadline = time.monotonic() + GOP_TIMEOUT_S
        while rtsp_info.gop_frames is None and time.monotonic() < deadline:
            time.sleep(2.0)
    assert rtsp_info.gop_frames is not None, (
        f"{GOP_TIMEOUT_S}s 内 GOP 估算未完成（读帧探测失败或 I 帧不足）"
    )
    allure.attach(
        f"I帧间隔(GOP): 平均每 {rtsp_info.gop_frames} 帧一个 I 帧",
        name="GOP 估算结果",
        attachment_type=allure.attachment_type.TEXT,
    )


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("RTSP 流参数")
@allure.story("双通道交叉")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("RTSP 流分辨率与页面截图交叉记录")
def test_rtsp_info_cross_check_with_preview(rtsp_info, preview: PreviewPage):
    """RTSP 原始流分辨率 vs 页面截图分辨率（只记录不强等：WebRTC 可能缩放显示）。"""
    interval = cfg.rtsp.info.interval_ms
    rtsp_latest = rtsp_info.store.latest(max_age_ms=interval * 3)

    poller = WebPreviewPoller(preview.page, selector=PreviewPage.MEDIA_PLAYER)
    frame = poller.sample_once()
    assert frame.ok, f"页面通道无图: {frame.reason}"

    text = (
        f"RTSP 流: {rtsp_latest.width}x{rtsp_latest.height} "
        f"({rtsp_latest.codec}, {rtsp_latest.bit_rate_kbps}Kbps)\n"
        f"页面截图: {frame.metrics.get('width')}x{frame.metrics.get('height')}"
    )
    allure.attach(text, name="分辨率交叉记录",
                  attachment_type=allure.attachment_type.TEXT)
    assert rtsp_latest.width and rtsp_latest.height
