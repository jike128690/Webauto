# -*- coding: utf-8 -*-
"""实时预览视图：导航 + 功能块组合（具体操作见各组件类）。

组件划分：
  ptz    云台面板（方向/变倍聚焦光圈/预置位）
  speed  速度滑块
  extend 扩展功能面板
  tools  视频工具栏
"""

from playwright.sync_api import Page

from ..base_page import BasePage
from .extend_panel import ExtendPanel
from .ptz_panel import PTZPanel
from .speed_slider import SpeedSlider
from .tool_box import ToolBox


class PreviewPage(BasePage):
    """实时预览视图。"""

    OPEN_LEFT_SEL = "#open_left"
    CLOSE_LEFT_SEL = "#close_left"
    MEDIA_PLAYER = "#rtc_media_player"

    def __init__(self, page: Page, url: str | None = None,
                 name: str | None = None):
        """初始化视图并组合功能块组件。"""
        super().__init__(page, url, name)
        self.ptz = PTZPanel(page)
        self.speed = SpeedSlider(page)
        self.extend = ExtendPanel(page)
        self.tools = ToolBox(page)

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.page.get_by_role("link", name="预览",
                              description="实时预览监控画面").click()
        self.wait_ready()

    def open_left(self) -> None:
        """打开左侧栏。"""
        with self.action_mark("view.open_left"):
            self.click(self.OPEN_LEFT_SEL)

    def close_left(self) -> None:
        """关闭左侧栏。"""
        with self.action_mark("view.close_left"):
            self.click(self.CLOSE_LEFT_SEL)
