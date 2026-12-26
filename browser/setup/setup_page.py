# -*- coding: utf-8 -*-
"""设置页页面对象（pages\\score_code\\setup.html）。

侧栏结构：一级菜单（网络/通道/报警/录像/系统/蓝牙/其他/测温/系统信息）
-> 二级菜单项（切换右侧面板）；面板操作封装见各 panel 组件：
  network  网络设置（有线/无线/蜂窝/端口/优先级/云服务/邮件）
  advanced 高级设置（FTP/DDNS/MQTT/HTTPS/Onvif/RTMP/SRT/中心平台/路由…）
  platform 高级设置-平台对接（光明顶/凯视达/亿通联/GAT1400/网络安全…）
  others   其他设置（串口/VISCA/国标文件/远程扫描/组播/VPN）
  channel  通道设置（编码/图像/隐私遮挡/OSD/定位/音频/激光测距/ROI）
  alarm    报警设置（移动侦测/温度/遮挡/输入/气体/智能报警…）
  record   录像设置（录像管理/磁盘管理/定时抓拍）
  system   系统设置（基本/时间/维护/用户/安全/云台参数/日志）
  misc     蓝牙/加热/测温/系统信息
"""

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from ..base_page import BasePage
from .advanced_panel import AdvancedPanel
from .alarm_panel import AlarmPanel
from .channel_panel import ChannelPanel
from .misc_panel import MiscPanel
from .network_panel import NetworkPanel
from .others_panel import OthersPanel
from .platform_panel import PlatformPanel
from .record_panel import RecordPanel
from .system_panel import SystemPanel


class SetupPage(BasePage):
    """设置视图：顶部导航进入，open_panel() 经侧栏打开具体设置面板。"""

    NAV_SEL = "#setupbtn"
    PANEL_SEL = "#remoteconfig_centent"       # 设置主区域
    SIDEBAR_SEL = "#peizhileft_content_id"    # 侧栏菜单容器

    # ---- 全局弹层 ----
    LOADING_SEL = "#dialog_loading"           # 加载遮罩（切面板时短暂显示）
    LOADING_BG_SEL = "#dialogBg"
    TIP_BOX_SEL = "#tool_tip"                # 确认弹窗容器
    TIP_OK_SEL = "#tool_tip_ok"               # 确认弹窗“确定”

    # ---- 一级菜单（菜单 id 跨语言稳定）----
    MENU_SEL = {
        "network": "#wlseting",      # 网络设置
        "channel": "#tongseting",    # 通道设置
        "alarm": "#baojingseting",   # 报警设置
        "record": "#luxiangseting",  # 录像设置
        "system": "#xitongseting",   # 系统设置
        "bluetooth": "#lanyaseting",  # 蓝牙设置
        "other": "#otherseting",     # 其他设置（加热）
        "temp": "#tempseting",       # 测温设置
        "sysinfo": "#xinxiseting",   # 系统信息
    }
    # ---- 一级菜单对应的二级菜单容器（判断是否已展开）----
    SUBMENU_SEL = {
        "network": "#wlset1_id", "channel": "#tong1_id",
        "alarm": "#baojing1_id", "record": "#luxiang1_id",
        "system": "#xitong1_id", "bluetooth": "#lanya1_id",
        "other": "#otherSet1_id", "temp": "#temp_setting1_id",
        "sysinfo": "#xinxi1_id",
    }
    # ---- 二级菜单项：组 -> {面板: 选择器} ----
    PANEL_SEL_MAP = {
        "network": {
            "wired": "#you", "wifi": "#wif", "cellular": "#cellular_4g",
            "port": "#port", "priority": "#net_priority", "email": "#email",
            "advanced": "#gaoji", "others": "#network_others",
        },
        "channel": {
            "codec": "#codeSet_id", "image": "#picSet_id", "mask": "#yisiSet_id",
            "osd": "#osdSet_id", "laser": "#laser_ranging", "gps": "#gps_id",
            "audio": "#audio_id", "roi": "#roiSet_id",
        },
        "alarm": {
            "motion": "#moveSet_id", "temp": "#Alarm_Temp_id", "mask": "#markSet_id",
            "input": "#alarminSet_id", "screentemp": "#alarmScreenTemp_id",
            "gas": "#alarmGasSet_id", "ch4": "#alarmCh4Set_id",
            "light_sound": "#Audible_visual_alarm_id", "sound": "#Audible_alarm_id",
            "output": "#alarmoutSet_id", "abnormal": "#diffalarmSet_id",
            "ai": "#alarm_ai_set_id", "server_ai": "#alarm_serverAI_list_id",
        },
        "record": {
            "plan": "#plan_video_id", "disk": "#disk_magement_id",
            "time_photo": "#time_photo_id",
        },
        "system": {
            "basic": "#system_basic_setup_id", "time": "#time_setup_id",
            "maintenance": "#system_maintenance_id", "user": "#user_manage_id",
            "security": "#sage_manage_id", "ptz_param": "#xie_yi_she_zhi_id",
            "log": "#log_export_id",
        },
        "bluetooth": {"bluetooth": "#Bluetooth_Setup_two"},
        "other": {"heat": "#SysSetup_heating_Setup_two"},
        "temp": {"temp": "#tempSetting1_two", "track": "#temp_track_id"},
        "sysinfo": {"sysinfo": "#SysInfo_system_info_Setup_two"},
    }

    def __init__(self, page: Page, url: str | None = None, name: str | None = None):
        """初始化视图并组合各设置面板组件。"""
        super().__init__(page, url, name)
        # All child actions belong to the same page-level action timeline.
        self.network = NetworkPanel(page, action_log=self.action_log)
        self.advanced = AdvancedPanel(page, action_log=self.action_log)
        self.platform = PlatformPanel(page, action_log=self.action_log)
        self.others = OthersPanel(page, action_log=self.action_log)
        self.channel = ChannelPanel(page, action_log=self.action_log)
        self.alarm = AlarmPanel(page, action_log=self.action_log)
        self.record = RecordPanel(page, action_log=self.action_log)
        self.system = SystemPanel(page, action_log=self.action_log)
        self.misc = MiscPanel(page, action_log=self.action_log)

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.click(self.NAV_SEL)
        self.wait_ready(selector=self.PANEL_SEL)

    def open_panel(self, group: str, item: str) -> None:
        """经侧栏打开指定设置面板：先展开一级菜单，再点二级菜单项。

        用法: setup.open_panel("network", "wired")  # 网络设置 -> 有线网络
        """
        with self.action_mark(f"setup.panel:{group}.{item}"):
            if not self.is_visible(self.SUBMENU_SEL[group]):
                self.click(self.MENU_SEL[group])
            self.click(self.PANEL_SEL_MAP[group][item])
            self.wait_loading_hidden()

    def wait_loading_hidden(self, timeout: int | None = None) -> None:
        """等待设置页加载遮罩消失（个别面板不弹遮罩，超时静默放行）。"""
        timeout = timeout or type(self).PAGE_TIMEOUT_MS
        try:
            self.page.wait_for_selector(self.LOADING_SEL, state="hidden",
                                        timeout=timeout)
        except PlaywrightTimeoutError:
            pass

    def confirm_tip(self) -> None:
        """点击全局确认弹窗的“确定”。"""
        with self.action_mark("setup.confirm_tip"):
            self.click(self.TIP_OK_SEL)
