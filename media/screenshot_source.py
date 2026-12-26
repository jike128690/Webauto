# -*- coding: utf-8 -*-
"""页面截图帧源（PoC）：Playwright Page.screenshot / locator.screenshot 序列采帧。

作为视频流接入前的最小可行通道（web.md 落地建议第 2 条）：
每帧一次截图（元素或整页），时间戳与图像在同一 capture() 内取得。
速率受页面渲染影响，仅用于亮度/帧差等粗粒度指标，不承诺实时性。
"""

import time

import cv2
import numpy as np
from playwright.sync_api import Page

from .base import Frame, FrameSource


class ScreenshotFrameSource(FrameSource):
    """Playwright 页面截图帧源：一次 capture() = 一张截图。

    两种取景方式（整页为保留的原始通道，元素截取为预览链路默认）：
      - selector=None：整页截图（原始方式，失败诊断/全景比对用）；
      - selector="#rtc_media_player"：只截该 video 元素，
        只取视频画面不掺页面 chrome（PreviewFrame 链路默认用法）。
    注意：Playwright Page 必须在创建它的线程中使用，本帧源不自行创建后台线程。
    """

    def __init__(self, page: Page, *, selector: str | None = None):
        """page=已进入目标视图的 Playwright 页面；selector=可选截图元素。"""
        self.page = page
        self.selector = selector

    def start(self) -> None:
        """截图模式无需初始化采集资源。"""

    def stop(self) -> None:
        """截图模式无需释放资源。"""

    def capture(self) -> Frame:
        """采集一帧：整页截图并解码为 BGR 图像。"""
        if self.selector:
            png = self.page.locator(self.selector).screenshot()
        else:
            png = self.page.screenshot()
        timestamp_ms = time.time() * 1000
        image = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise RuntimeError("页面截图解码失败")
        return Frame(timestamp_ms=timestamp_ms, image=image,
                     source="playwright_screenshot")
