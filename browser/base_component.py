# -*- coding: utf-8 -*-
"""组件对象基类：页面内一个功能块的封装（定位 + 交互知识）。

与 BasePage 共用 PageActions 的原子操作与动作打标，
组件只暴露业务意图方法，不承载页面级导航/存证职责。
"""

from playwright.sync_api import Page

from .page_actions import PageActions


class BaseComponent(PageActions):
    """功能块组件基类。"""

    def __init__(self, page: Page, action_log: list[tuple[str, float, float]] | None = None):
        """注入 playwright 页面。"""
        super().__init__(page, action_log=action_log)
