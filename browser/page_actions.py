# -*- coding: utf-8 -*-
"""与具体页面无关的原子操作 mixin：宿主注入 self.page 即可复用。

BasePage（页面对象）与 BaseComponent（组件对象）共同继承本类，
原子操作（点击/输入/鼠标/长按等）与动作打标（action_mark）只写一份。
"""

import functools
import time
from contextlib import contextmanager

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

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
class PageActions:
    """原子操作基类：__init__ 注入 playwright Page，子类复用全部薄封装。"""

    def __init__(self, page: Page, action_log: list[tuple[str, float, float]] | None = None):
        """注入页面并初始化动作打标日志。"""
        self.page = page
        # Pages and their child components share one timeline.
        self.action_log = action_log if action_log is not None else []

    def action_mark(self, name: str = ""):
        """动作打标：记录动作起止时间戳（t_start/t_end），供时间窗切分与采帧对齐。

        用法: with self.action_mark("ptz.move:left"):
                   self.click(...)
        退出后记录 (name, t_start_ms, t_end_ms) 到 self.action_log。
        """
        @contextmanager
        def _mark():
            start_ms = time.time() * 1000
            try:
                yield
            finally:
                end_ms = time.time() * 1000
                self.action_log.append((name, start_ms, end_ms))
                logger.debug(f"动作打标 {name}: "
                             f"t_start={start_ms:.0f}ms t_end={end_ms:.0f}ms")
        return _mark()

    @property
    def last_action(self) -> tuple[str, float, float] | None:
        """最近一次打标动作 (name, t_start_ms, t_end_ms)。"""
        return self.action_log[-1] if self.action_log else None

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
        if box is None:
            raise ValueError(f"Cannot press element without a visible bounding box: {selector}")
        cx = box["x"] + box["width"] / 2
        cy = box["y"] + box["height"] / 2
        self.page.mouse.move(cx, cy)
        self.page.mouse.down()
        try:
            self.page.wait_for_timeout(duration_ms)
        finally:
            self.page.mouse.up()

    def mouse_wheel(self, dx: float, dy: float) -> None:
        """滚动鼠标滚轮。"""
        self.page.mouse.wheel(dx, dy)
