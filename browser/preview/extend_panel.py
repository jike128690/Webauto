# -*- coding: utf-8 -*-
"""扩展功能面板组件（原 ExtendControl 定位器 dataclass 并入本类）。"""

from ..base_component import BaseComponent


class ExtendPanel(BaseComponent):
    """扩展功能面板：3D 定位/区域聚焦/区域曝光/自动扫描/语音对讲。"""

    # ---- 定位器 ----
    TAB_SEL = "#Extended_func"  # “扩展功能/Extended”面板（跨语言稳定 id）
    ICON_3D_SEL = ".icon_3D"
    ICON_AREA_FOCUS_SEL = ".icon_Area_focus"
    ICON_ZONE_EXPOSURE_SEL = ".icon_Zone_exposure"
    AUTO_SCAN_SEL = ".auto-scan"
    VOICE_SEL = ".func_voice"
    FIRE_SEL = ".func_fire"            # 火点图标
    WIPER_ICON_SEL = ".func_wiper"      # 雨刷图标
    LASER_ICON_SEL = ".func_contrl_laser"  # 激光图标

    def open(self) -> None:
        """打开扩展功能面板。"""
        with self.action_mark("extend.open"):
            self.click(self.TAB_SEL)

    def use_3d(self) -> None:
        """3D 定位。"""
        with self.action_mark("extend.use_3d"):
            self.click(self.ICON_3D_SEL)

    def area_focus(self) -> None:
        """区域聚焦。"""
        with self.action_mark("extend.area_focus"):
            self.click(self.ICON_AREA_FOCUS_SEL)

    def zone_exposure(self) -> None:
        """区域曝光。"""
        with self.action_mark("extend.zone_exposure"):
            self.click(self.ICON_ZONE_EXPOSURE_SEL)

    def auto_scan(self) -> None:
        """自动扫描。"""
        with self.action_mark("extend.auto_scan"):
            self.click(self.AUTO_SCAN_SEL)

    def voice(self) -> None:
        """语音对讲。"""
        with self.action_mark("extend.voice"):
            self.click(self.VOICE_SEL)

    def fire(self) -> None:
        """火点侦测开关图标。"""
        with self.action_mark("extend.fire"):
            self.click(self.FIRE_SEL)

    def wiper(self) -> None:
        """雨刷开关图标。"""
        with self.action_mark("extend.wiper"):
            self.click(self.WIPER_ICON_SEL)

    def laser(self) -> None:
        """激光开关图标。"""
        with self.action_mark("extend.laser"):
            self.click(self.LASER_ICON_SEL)
