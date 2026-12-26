# -*- coding: utf-8 -*-
"""页面对象基类：页面级通用能力（导航/等待/存证）。

原子操作（点击/输入/鼠标/长按）与动作打标（action_mark）见 PageActions，
页面对象与组件对象（BaseComponent）共用该 mixin。
"""

from pathlib import Path

from playwright.sync_api import Page

from config import cfg
from reporting.outputs import debug_dir
from .page_actions import PageActions, _log_methods


@_log_methods
class BasePage(PageActions):
    """页面类基类，子类可覆盖类常量。"""

    BASE_URL = cfg.site.url
    SAVE_DIR = debug_dir()
    PAGE_TIMEOUT_MS = cfg.timing.page_timeout_ms
    WAIT_FALLBACK_MS = cfg.timing.wait_fallback_ms

    def __init__(self, page: Page, url: str | None = None, name: str | None = None):
        """初始化页面对象。"""
        super().__init__(page)
        self.url = url or type(self).BASE_URL
        self.name = name or type(self).__name__

    def goto(self, wait_until: str = "domcontentloaded",
             timeout: int | None = None) -> None:
        """打开本页面对应的 URL。"""
        self.page.goto(self.url, wait_until=wait_until,
                       timeout=timeout or type(self).PAGE_TIMEOUT_MS)

    def wait_ready(self, timeout: int | None = None,
                   selector: str | None = None) -> None:
        """等待文档或指定页面标志就绪，避免流媒体页依赖 networkidle。"""
        timeout = timeout or type(self).PAGE_TIMEOUT_MS
        if selector:
            self.page.locator(selector).wait_for(state="visible", timeout=timeout)
        else:
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

    def save_html(self, filename: str | None = None,
                  save_dir: Path | None = None) -> Path:
        """保存当前页面 HTML 到存档目录（可另存到指定目录）。"""
        save_dir = save_dir or type(self).SAVE_DIR
        save_dir.mkdir(parents=True, exist_ok=True)
        fname = filename or (self.name + ".html")
        if not fname.endswith(".html"):
            fname += ".html"
        path = save_dir / fname
        path.write_text(self.page.content(), encoding="utf-8")
        return path

    def screenshot(self, filename: str | None = None,
                   full_page: bool = True,
                   save_dir: Path | None = None) -> Path:
        """截图保存到存档目录（可另存到指定目录）。"""
        save_dir = save_dir or type(self).SAVE_DIR
        save_dir.mkdir(parents=True, exist_ok=True)
        fname = filename or (self.name + ".png")
        if not fname.endswith(".png"):
            fname += ".png"
        path = save_dir / fname
        self.page.screenshot(path=str(path), full_page=full_page)
        return path

    @property
    def title(self) -> str:
        """当前页面标题。"""
        return self.page.title()

    @property
    def current_url(self) -> str:
        """当前页面实际 URL。"""
        return self.page.url

    def __str__(self) -> str:
        """页面对象描述（类名 + URL）。"""
        return f"{self.name} ({self.current_url})"
