# -*- coding: utf-8 -*-
"""登录用例：读取全局配置，登录内网站点并验证浏览器层页面对象。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from config import cfg
from config.logger import logger
from browser.login.login_page import LoginPage


def login_page(login:LoginPage,browser,username:str,password:str):
        logger.info(f"打开 {login.url}")
        login.goto()
        login.wait_ready()

        if not login.is_login_page(timeout=cfg.timing.login_page_detect_ms):
            logger.error("未检测到登录页（#userName 不可见），终止")
            browser.close()
            return

        logger.info(f"登录 {username} ...")
        if not login.login(username, password, remember=cfg.login.remember):
            logger.error("登录失败（登录框未隐藏），请检查账号密码")
            browser.close()
            return
        logger.success("登录成功")

        logger.info(f"is_logged_in() = {login.is_logged_in()}")
        logger.info(f"当前 URL = {login.current_url}")

        browser.close()

        logger.success("验证通过：BasePage / LoginPage 工作正常")

def test_language_switch(login:LoginPage):
    logger.info("切换语言测试")
    lang_list = login.switch_language()
    for lang in lang_list:
        logger.info(f"切换语言为 {lang}")
        assert lang in login.LANGUAGE_OPT, f"切换语言失败：{lang} 不在 {login.LANGUAGE_OPT}"
    logger.info(f"当前语言为 {lang_list[-1]}")



def main() -> None:
    url = cfg.site.url
    username = cfg.login.username
    password = cfg.login.password

    logger.info("启动浏览器（系统 Chrome，有头模式）")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=cfg.site.headless)
        context = browser.new_context(ignore_https_errors=cfg.site.ignore_https_errors)
        page = context.new_page()
        login = LoginPage(page, url=url, name="login")

        # 先打开登录页，再测试语言切换
        login.goto()
        login.wait_ready()
        test_language_switch(login=login)

        #开始登陆
        logger.info("开始登陆")
        login_page(login=login,browser=browser,username=username,password=password)



if __name__ == "__main__":
    main()