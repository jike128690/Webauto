# -*- coding: utf-8 -*-
"""录像回放页页面对象。"""

from ..base_page import BasePage


class PlaybackPage(BasePage):
    """录像回放视图。"""

    NAV_SEL = "#playbackbtn"

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.page.click(self.NAV_SEL)
        self.wait_ready()