# -*- coding: utf-8 -*-
"""录像回放页页面对象（pages\\score_code\\playback.html）。

左侧检索区：jQuery UI 日历 + 搜索模式/通道/搜索按钮 + 文件列表；
视频区复用预览页 Web 工具栏（播放/停止按钮仅回放视图显示），
时间轴缩放见 TimeAxis 组件。
"""

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from ..base_page import BasePage
from .time_axis import TimeAxis


class PlaybackPage(BasePage):
    """录像回放视图。"""

    NAV_SEL = "#playbackbtn"
    PANEL_SEL = "#playbackpage"   # 回放左侧栏（回放视图时 display:block）

    # ---- 检索表单（#search_area 与图片页重名，按回放容器区分）----
    DATEPICKER_SEL = "#datepicker"                            # 日历容器
    DATE_PREV_SEL = "#datepicker .ui-datepicker-prev"         # 上月
    DATE_NEXT_SEL = "#datepicker .ui-datepicker-next"         # 下月
    DATE_MONTH_SEL = "#datepicker .ui-datepicker-month"       # 月份下拉（0-11）
    DATE_YEAR_SEL = "#datepicker .ui-datepicker-year"         # 年份下拉（2016-2036）
    SEARCH_MODE_SEL = "#search_mode_select_id"   # 搜索模式：0=按时间 1=按文件
    CHANNEL_SEL = "#search_video_channel_id"     # 通道（选项由 JS 按设备能力填充）
    SEARCH_BTN_SEL = "#searchremotefile"          # 搜索按钮
    FILE_LIST_SEL = "#remotefiletype2"            # 检索结果列表（JS 动态生成）

    # ---- 回放控制（Web 工具栏按钮，仅回放视图显示）----
    PLAY_BTN_SEL = "#web_play"    # 播放
    STOP_BTN_SEL = "#web_stop"    # 停止

    SEARCH_MODES = ("time", "file")   # 按时间 / 按文件

    def __init__(self, page, url: str | None = None, name: str | None = None):
        """初始化视图并组合时间轴组件。"""
        super().__init__(page, url, name)
        self.timeline = TimeAxis(page, action_log=self.action_log)

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.click(self.NAV_SEL)
        self.wait_ready(selector=self.PANEL_SEL)

    # ---- 日历 ----
    def pick_date(self, year: int, month: int, day: int) -> None:
        """在日历上选择日期（month 为 1-12，先选年月再点日期单元格）。"""
        with self.action_mark(f"playback.pick_date:{year}-{month:02d}-{day:02d}"):
            self.select_option(self.DATE_YEAR_SEL, str(year))
            self.select_option(self.DATE_MONTH_SEL, str(month - 1))
            day_cell = f'{self.DATEPICKER_SEL} td a:text-is("{day}")'
            self.page.locator(day_cell).first.click()

    def date_prev_month(self) -> None:
        """日历切换到上个月。"""
        with self.action_mark("playback.date_prev_month"):
            self.click(self.DATE_PREV_SEL)

    def date_next_month(self) -> None:
        """日历切换到下个月。"""
        with self.action_mark("playback.date_next_month"):
            self.click(self.DATE_NEXT_SEL)

    # ---- 检索 ----
    def search(self, mode: str = "time", channel: str = "0") -> None:
        """按模式（time=按时间 / file=按文件）与通道检索录像。"""
        value = "0" if mode == "time" else "1"
        with self.action_mark(f"playback.search:{mode},ch={channel}"):
            self.select_option(self.SEARCH_MODE_SEL, value)
            self.select_option(self.CHANNEL_SEL, channel)
            self.click(self.SEARCH_BTN_SEL)

    def search_by_file(self, channel: str = "0") -> None:
        """按文件模式检索。"""
        self.search(mode="file", channel=channel)

    def wait_results(self, timeout: int | None = None) -> bool:
        """等待检索结果出现（列表生成 li/行），超时返回 False。"""
        timeout = timeout or type(self).PAGE_TIMEOUT_MS
        try:
            self.page.wait_for_selector(f"{self.FILE_LIST_SEL} > *",
                                        state="attached", timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    # ---- 回放控制 ----
    def play(self) -> None:
        """播放录像。"""
        with self.action_mark("playback.play"):
            self.click(self.PLAY_BTN_SEL)

    def stop(self) -> None:
        """停止播放。"""
        with self.action_mark("playback.stop"):
            self.click(self.STOP_BTN_SEL)
