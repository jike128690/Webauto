# -*- coding: utf-8 -*-
"""页面对象基类：封装与具体页面无关的通用属性与方法。"""

import functools
from pathlib import Path

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from config import cfg
from config.logger import logger


def _log_call(func):
    """记录方法调用。"""
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        logger.debug(f"{type(self).__name__}.{func.__name__}{args}{kwargs}")
        return func(self, *args, **kwargs)
    return wrapper


def _log_methods(cls):
    """为类中所有公开方法添加日志埋点。"""
    for name, method in vars(cls).items():
        if callable(method) and not name.startswith("_"):
            setattr(cls, name, _log_call(method))
    return cls


@_log_methods
class BasePage:
    """页面类基类，子类可覆盖类常量。"""

    BASE_URL = cfg.site.url
    SAVE_DIR = Path(__file__).resolve().parent
    PAGE_TIMEOUT_MS = cfg.timing.page_timeout_ms
    WAIT_FALLBACK_MS = cfg.timing.wait_fallback_ms

    def __init__(self, page: Page, url: str | None = None, name: str | None = None):
        """初始化页面对象。"""
        self.page = page
        self.url = url or type(self).BASE_URL
        self.name = name or type(self).__name__

    def goto(self, wait_until: str = "domcontentloaded",
             timeout: int | None = None) -> None:
        """打开本页面对应的 URL。"""
        self.page.goto(self.url, wait_until=wait_until,
                       timeout=timeout or type(self).PAGE_TIMEOUT_MS)

    def wait_ready(self, timeout: int | None = None) -> None:
        """等待页面加载就绪（networkidle 超时兜底）。"""
        timeout = timeout or type(self).PAGE_TIMEOUT_MS
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except PlaywrightTimeoutError:
            self.page.wait_for_timeout(type(self).WAIT_FALLBACK_MS)

    def save_html(self, filename: str | None = None) -> Path:
        """保存当前页面 HTML 到存档目录。"""
        save_dir = type(self).SAVE_DIR
        save_dir.mkdir(parents=True, exist_ok=True)
        fname = filename or (self.name + ".html")
        if not fname.endswith(".html"):
            fname += ".html"
        path = save_dir / fname
        path.write_text(self.page.content(), encoding="utf-8")
        return path

    def screenshot(self, filename: str | None = None,
                   full_page: bool = True) -> Path:
        """截图保存到存档目录。"""
        save_dir = type(self).SAVE_DIR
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

    def is_visible(self, selector: str, timeout: int = 0) -> bool:
        """判断元素是否可见（timeout>0 时最多等待）。"""
        if timeout > 0:
            try:
                self.page.wait_for_selector(selector, state="visible",
                                            timeout=timeout)
                return True
            except PlaywrightTimeoutError:
                return False
        return self.page.locator(selector).first.is_visible()

    def text(self, selector: str) -> str:
        """获取元素可见文本。"""
        return self.page.locator(selector).first.inner_text()

    def click(self, selector: str, click_count: int = 1, delay: float = 50) -> None:
        """点击元素（可指定连击次数与连点间隔毫秒）。"""
        self.page.click(selector, click_count=click_count, delay=delay)

    def dblclick(self, selector: str) -> None:
        """双击元素。"""
        self.page.dblclick(selector)

    def hover(self, selector: str) -> None:
        """悬停元素。"""
        self.page.hover(selector)

    def select_option(self, selector: str, value: str) -> None:
        """下拉框选择选项。"""
        self.page.select_option(selector, value)

    def check(self, selector: str) -> None:
        """勾选复选框。"""
        self.page.check(selector)

    def uncheck(self, selector: str) -> None:
        """取消勾选复选框。"""
        self.page.uncheck(selector)

    def fill(self, selector: str, text: str) -> None:
        """填充文本（先清空）。"""
        self.page.fill(selector, text)

    def type_text(self, selector: str, text: str, delay: float = 0) -> None:
        """逐字输入文本。"""
        self.page.locator(selector).press_sequentially(text, delay=delay)

    def press(self, selector: str, key: str) -> None:
        """在元素上按键。"""
        self.page.locator(selector).press(key)

    def keyboard_press(self, key: str) -> None:
        """全局按键。"""
        self.page.keyboard.press(key)

    def keyboard_type(self, text: str, delay: float = 0) -> None:
        """全局逐字输入。"""
        self.page.keyboard.type(text, delay=delay)

    def mouse_click(self, x: float, y: float) -> None:
        """鼠标坐标点击。"""
        self.page.mouse.click(x, y)

    def mouse_dblclick(self, x: float, y: float) -> None:
        """鼠标坐标双击。"""
        self.page.mouse.dblclick(x, y)

    def mouse_move(self, x: float, y: float) -> None:
        """移动鼠标到坐标。"""
        self.page.mouse.move(x, y)

    def mouse_down(self) -> None:
        """按住鼠标左键。"""
        self.page.mouse.down()

    def mouse_up(self) -> None:
        """松开鼠标左键。"""
        self.page.mouse.up()

    def press_and_hold(self, selector: str, duration_ms: int = 1000) -> None:
        """长按元素指定毫秒。"""
        box = self.page.locator(selector).first.bounding_box()
        cx = box["x"] + box["width"] / 2
        cy = box["y"] + box["height"] / 2
        self.page.mouse.move(cx, cy)
        self.page.mouse.down()
        self.page.wait_for_timeout(duration_ms)
        self.page.mouse.up()

    def mouse_wheel(self, dx: float, dy: float) -> None:
        """滚动鼠标滚轮。"""
        self.page.mouse.wheel(dx, dy)

    def __str__(self) -> str:
        """页面对象描述（类名 + URL）。"""
        return f"{self.name} ({self.current_url})"