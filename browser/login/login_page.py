# -*- coding: utf-8 -*-
"""登录页页面对象（pages\\score_code\\login.html）。"""

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config import cfg
from ..base_page import BasePage


class LoginPage(BasePage):
    """登录页：对应 #login_common 登录框所在页面。"""

    USERNAME_SEL = "#userName"
    PASSWORD_SEL = "#userPwd"
    REMEMBER_SEL = "#squaredFour"
    LOGIN_BTN_SEL = "#loginbtn"
    DOWNLOAD_LINK_SEL = "#downloadLink"
    LANGUAGE_SEL = "#language"
    LANGUAGE_OPT = ["en-us", "ja-jp", "ru","zh-cn"]
    LOGIN_TIMEOUT_MS = cfg.timing.login_timeout_ms

    def switch_language(self, langs: list[str] | None = None) -> list[str]:
        """依次切换语言，返回实际生效的语言值列表（供比对验证）。"""
        switched = []
        for lang in langs or type(self).LANGUAGE_OPT:
            self.page.select_option(self.LANGUAGE_SEL, lang)
            switched.append(self.page.locator(self.LANGUAGE_SEL).input_value())
        return switched

    def get_language(self, selector: str) -> str:
        return self.text(selector=selector)

    def is_login_page(self, timeout: int = 0) -> bool:
        return self.is_visible(self.USERNAME_SEL, timeout)

    def is_logged_in(self) -> bool:
        return self.page.locator(self.USERNAME_SEL).first.is_hidden()

    def fill_credentials(self, user: str, pwd: str, remember: bool = True) -> None:
        self.page.fill(self.USERNAME_SEL, user)
        self.page.fill(self.PASSWORD_SEL, pwd)
        if remember:
            self.page.check(self.REMEMBER_SEL)
        else:
            self.page.uncheck(self.REMEMBER_SEL)

    def click_login(self) -> None:
        self.page.click(self.LOGIN_BTN_SEL)

    def wait_login_success(self, timeout: int | None = None) -> bool:
        timeout = timeout or type(self).LOGIN_TIMEOUT_MS
        try:
            self.page.wait_for_selector(self.USERNAME_SEL, state="hidden",
                                        timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    def login(self, user: str = "admin", pwd: str = "admin",
              remember: bool = True) -> bool:
        self.fill_credentials(user, pwd, remember)
        self.click_login()
        self.wait_ready(timeout=type(self).LOGIN_TIMEOUT_MS)
        return self.wait_login_success()