# -*- coding: utf-8 -*-
"""图片页页面对象（pages\\score_code\\index.html 中的 #picturepage）。

左侧查询条件（抓拍类型/通道/起止时间）+ 右侧图片列表（翻页/全选/下载）。
时间输入框可直接 fill（yyyy-mm-dd），时:分:秒由 datepicker_start_h/_m/_s 组成。
"""

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from ..base_page import BasePage
from ..form_ops import FormOpsMixin
from .picture_list_panel import PictureListPanel


class PicturePage(BasePage, FormOpsMixin):
    """图片视图：按条件检索抓拍图片并浏览/下载。"""

    NAV_SEL = "#picturebtn"
    PANEL_SEL = "#picturepage"   # 图片左侧栏（图片视图时显示）

    # ---- 查询条件（#search_area 与回放页重名，按图片容器区分）----
    START_TIME_SEL = "#start_pic_time"     # 开始日期输入框
    START_H_SEL = "#datepicker_start_h"    # 开始时
    START_M_SEL = "#datepicker_start_m"    # 开始分
    START_S_SEL = "#datepicker_start_s"     # 开始秒
    START_PICKER_SEL = "#datepicker_start"  # 开始时间日历弹层
    END_TIME_SEL = "#end_pic_time"          # 结束日期输入框
    END_H_SEL = "#datepicker_end_h"
    END_M_SEL = "#datepicker_end_m"
    END_S_SEL = "#datepicker_end_s"
    END_PICKER_SEL = "#datepicker_end"
    SNAP_TYPE_SEL = "#search_mode_snap_id"      # 抓拍类型（选项由 JS 填充）
    CHANNEL_SEL = "#search_snap_channel_id"      # 通道：0=通道0 1=通道1 -1=全部
    SEARCH_BTN_SEL = "#search_time_file"          # 搜索按钮
    SEARCH_AREA_SEL = "#picturepage #search_area"  # 查询条件区

    # ---- 加载遮罩（图片页专用 #dialog_loading2）----
    LOADING_SEL = "#dialog_loading2"
    LOADING_BG_SEL = "#dialogBg2"

    def __init__(self, page: Page, url: str | None = None, name: str | None = None):
        """初始化视图并组合图片列表组件。"""
        super().__init__(page, url, name)
        self.list = PictureListPanel(page, action_log=self.action_log)

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.click(self.NAV_SEL)
        self.wait_ready(selector=self.PANEL_SEL)

    # ---- 查询条件 ----
    def set_time_range(self, start: str, end: str,
                       start_hms: tuple[str, str, str] = ("00", "00", "00"),
                       end_hms: tuple[str, str, str] = ("23", "59", "59")) -> None:
        """设置起止时间（日期 yyyy-mm-dd 直接填充 + 时:分:秒 三段输入）。"""
        with self.action_mark(f"picture.set_time_range:{start}~{end}"):
            self.fill(self.START_TIME_SEL, start)
            self.fill_fields({
                self.START_H_SEL: start_hms[0],
                self.START_M_SEL: start_hms[1],
                self.START_S_SEL: start_hms[2],
            })
            self.fill(self.END_TIME_SEL, end)
            self.fill_fields({
                self.END_H_SEL: end_hms[0],
                self.END_M_SEL: end_hms[1],
                self.END_S_SEL: end_hms[2],
            })

    def set_start_clock(self, hour: str, minute: str, second: str) -> None:
        """仅设置开始时分秒。"""
        with self.action_mark(f"picture.set_start_clock:{hour}:{minute}:{second}"):
            self.fill_fields({
                self.START_H_SEL: hour, self.START_M_SEL: minute,
                self.START_S_SEL: second,
            })

    def set_end_clock(self, hour: str, minute: str, second: str) -> None:
        """仅设置结束时分秒。"""
        with self.action_mark(f"picture.set_end_clock:{hour}:{minute}:{second}"):
            self.fill_fields({
                self.END_H_SEL: hour, self.END_M_SEL: minute,
                self.END_S_SEL: second,
            })

    def search(self, snap_type: str | None = None, channel: str = "0") -> None:
        """按抓拍类型/通道检索图片并等待加载完成。"""
        with self.action_mark(f"picture.search:type={snap_type},ch={channel}"):
            if snap_type is not None:
                self.select_option(self.SNAP_TYPE_SEL, snap_type)
            self.select_option(self.CHANNEL_SEL, channel)
            self.click(self.SEARCH_BTN_SEL)
            self.wait_loaded()

    def wait_loaded(self, timeout: int | None = None) -> None:
        """等待图片页加载遮罩消失（超时放行）。"""
        timeout = timeout or type(self).PAGE_TIMEOUT_MS
        try:
            self.page.wait_for_selector(self.LOADING_SEL, state="hidden",
                                        timeout=timeout)
        except PlaywrightTimeoutError:
            pass
