# -*- coding: utf-8 -*-
"""设置页页面对象。"""

from ..base_page import BasePage


class SetupPage(BasePage):
    """设置视图。"""

    NAV_SEL = "#setupbtn"

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.page.click(self.NAV_SEL)
        self.wait_ready()