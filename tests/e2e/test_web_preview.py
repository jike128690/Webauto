"""网页预览出图判定 e2e 用例：登录 -> 实时预览 -> 元素截图采样 -> OpenCV 判定。

与 tests/test_web_preview_poller.py 的伪帧注入不同，此处走真实链路：
  browser             preview 夹具登录并进入实时预览（session 级，与云台用例共享）
  media               ScreenshotFrameSource 对 #rtc_media_player 元素截图并 cv2 解码
  devices/web_preview WebPreviewPoller 同步采样 + OpenCV 健康判定 -> PreviewFrameStore

出图判定语义：
  1) 连续出图（BLOCKER）：连续 3 帧通过 OpenCV 健康判定（非空/尺寸/非黑屏/亮度）；
  2) 持续出图（CRITICAL）：5s 窗口内全部采样有效，且存在相邻帧差 > 0
     （排除"静止海报帧"——有信号但画面从不变化的假出图）。

失败诊断：TimeoutError / 断言信息自带最后一帧的失败原因；conftest 兜底整页截图
与页面信息随报告附加。注意 Playwright Page 非线程安全，采样由用例线程同步驱动。
"""

import allure
import cv2
import pytest

from browser.preview.preview_page import PreviewPage
from config import cfg
from config.logger import logger
from devices.web_preview import PreviewFrameHealth, WebPreviewPoller

pytestmark = pytest.mark.e2e

READY_CONSECUTIVE = 3  # 连续出图判定所需的有效帧数
WATCH_MS = 5000  # 持续出图观测窗口
FRESH_WINDOW_MS = 2000  # 就绪后最新帧新鲜度窗口（约为 4 个采样周期）


def _attach_frame(result: PreviewFrameHealth, name: str) -> None:
    """把采样帧编码为 PNG 附加到 Allure（无帧时跳过）。"""
    if result.frame is None:
        return
    ok, buf = cv2.imencode(".png", result.frame.image)
    if ok:
        allure.attach(buf.tobytes(), name=name, attachment_type=allure.attachment_type.PNG)


def _attach_metrics(result: PreviewFrameHealth, name: str) -> None:
    """附加单帧判定指标文本，报告内可直接查看判定依据。"""
    lines = [f"ok={result.ok}", f"reason={result.reason}"]
    lines += [f"{k}={v}" for k, v in result.metrics.items()]
    allure.attach("\n".join(lines), name=name, attachment_type=allure.attachment_type.TEXT)


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("网页预览出图")
@allure.story("出图判定")
@allure.severity(allure.severity_level.BLOCKER)
@allure.title("预览界面连续出图判定")
def test_preview_video_output(preview: PreviewPage):
    """登录进实时预览：连续 3 帧有效判定出图，并校验最新帧仍在新鲜窗口内。"""
    poller = WebPreviewPoller(preview.page, selector=PreviewPage.MEDIA_PLAYER)
    with allure.step(f"连续采样 {READY_CONSECUTIVE} 帧判定出图（超时 {cfg.timing.page_timeout_ms}ms）"):
        result = poller.wait_until_ready(
            timeout_ms=cfg.timing.page_timeout_ms,
            consecutive=READY_CONSECUTIVE,
        )
    logger.info(f"预览出图判定通过: {result.metrics}")
    _attach_frame(result, "出图判定帧")
    _attach_metrics(result, "出图判定指标")

    with allure.step(f"就绪后最新帧新鲜度校验（窗口 {FRESH_WINDOW_MS}ms）"):
        latest = poller.store.latest(max_age_ms=FRESH_WINDOW_MS)
        assert latest.ok, f"新鲜度校验失败: {latest.reason}"


@allure.epic("预览")
@allure.tag("real-device")
@allure.feature("网页预览出图")
@allure.story("持续出图")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("预览画面持续出图与活性判定")
def test_preview_continuous_output(preview: PreviewPage):
    """持续采样 5s：先确认出图，再要求窗口内全部有效、节奏达标且画面有变化。

    活性判定取相邻帧差（编码噪声即非零）：若 5s 内所有帧差为 0，说明画面像素
    从未变化，疑似静止海报帧/画面冻结，不算真正出图。
    """
    poller = WebPreviewPoller(preview.page, selector=PreviewPage.MEDIA_PLAYER)
    with allure.step("前置：确认出图（连续 2 帧有效）"):
        poller.wait_until_ready(timeout_ms=cfg.timing.page_timeout_ms, consecutive=2)

    with allure.step(f"持续采样 {WATCH_MS}ms"):
        results = poller.poll_for(WATCH_MS)
    assert results, f"{WATCH_MS}ms 内未采到任何帧"

    failed = [r for r in results if not r.ok]
    assert not failed, f"持续采样出现无效帧（{len(failed)}/{len(results)}）: {failed[-1].reason}"

    # 采样节奏下限：允许截图本身耗时与一个采样周期相当（下限 = 一半周期数）
    min_expected = max(3, int(WATCH_MS / 1000 / (poller.interval_s * 2)))
    assert len(results) >= min_expected, (
        f"采样节奏过低: {len(results)} 帧 < {min_expected} 帧（{WATCH_MS}ms 窗口）"
    )

    with allure.step("画面活性判定（相邻帧差 > 0，排除静止海报帧）"):
        diffs = [r.metrics.get("frame_diff") for r in results]
        diffs = [d for d in diffs if d is not None]
        allure.attach(
            "\n".join(f"{r.timestamp_ms:.0f}ms frame_diff={r.metrics.get('frame_diff')}" for r in results),
            name="相邻帧差序列",
            attachment_type=allure.attachment_type.TEXT,
        )
        assert diffs and max(diffs) > 0, (
            f"{WATCH_MS}ms 内所有相邻帧差为 0，画面像素从未变化，疑似画面冻结/静态海报帧"
        )

    _attach_frame(results[-1], "持续采样末帧")
    logger.info(f"持续出图 {len(results)} 帧，最大帧差 {max(diffs):.2f}")
