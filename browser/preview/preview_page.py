"""实时预览视图：导航 + 功能块组合（具体操作见各组件类）。

组件划分：
  ptz         云台面板（方向/变倍聚焦光圈/预置位/巡航）
  speed       速度滑块
  extend      扩展功能面板
  tools       视频工具栏
  channel     可见光/热成像切换
  preset_func 预置位/巡航/扫描页签
  thermal     热成像模块（图像/菜单/区域/聚焦/热成像控制）
  side        侧栏功能块（红蓝灯/画中画/抓图/喷水/激光等）
"""

from playwright.sync_api import Page

from ..base_page import BasePage
from .channel_switch import ChannelSwitch
from .extend_panel import ExtendPanel
from .preset_func_panel import PresetFuncPanel
from .ptz_panel import PTZPanel
from .side_func_panel import SideFuncPanel
from .speed_slider import SpeedSlider
from .thermal_panel import ThermalPanel
from .tool_box import ToolBox


class PreviewPage(BasePage):
    """实时预览视图。"""

    OPEN_LEFT_SEL = "#open_left"
    CLOSE_LEFT_SEL = "#close_left"
    MEDIA_PLAYER = "#rtc_media_player"          # WebRTC 视频画面
    WEB_CANVAS_SEL = "#web_container"           # 解码 canvas（备用）
    OCX_PLAYER_SEL = "#jbocx"                   # ActiveX 播放器（插件模式）
    VLC_PLAYER_SEL = "#vlc"                     # VLC 播放器（插件模式）
    H265_TIP_SEL = "#h265_tips"                 # H.265 不支持提示
    H265_HTTPS_LINK_SEL = "#h265_tips_a"        # HTTP->HTTPS 跳转链接
    NAV_SEL = "#preview"  # 跨语言稳定 id（中文"预览"/英文"Live"均指向同一元素）

    def __init__(self, page: Page, url: str | None = None, name: str | None = None):
        """初始化视图并组合功能块组件。"""
        super().__init__(page, url, name)
        # All child actions belong to the same page-level action timeline.
        self.ptz = PTZPanel(page, action_log=self.action_log)
        self.speed = SpeedSlider(page, action_log=self.action_log)
        self.extend = ExtendPanel(page, action_log=self.action_log)
        self.tools = ToolBox(page, action_log=self.action_log)
        self.channel = ChannelSwitch(page, action_log=self.action_log)
        self.preset_func = PresetFuncPanel(page, action_log=self.action_log)
        self.thermal = ThermalPanel(page, action_log=self.action_log)
        self.side = SideFuncPanel(page, action_log=self.action_log)

    def open(self) -> None:
        """点击导航进入本视图（#preview 为稳定 id，不随界面语言变化）。"""
        self.click(self.NAV_SEL)
        self.wait_ready(selector=self.MEDIA_PLAYER)

    def open_left(self) -> None:
        """打开左侧栏。"""
        with self.action_mark("view.open_left"):
            self.click(self.OPEN_LEFT_SEL)

    def close_left(self) -> None:
        """关闭左侧栏。"""
        with self.action_mark("view.close_left"):
            self.click(self.CLOSE_LEFT_SEL)

    def jump_to_https(self) -> None:
        """H.265 提示中：跳转到 HTTPS 环境以正常预览。"""
        with self.action_mark("view.jump_to_https"):
            self.click(self.H265_HTTPS_LINK_SEL)
