# -*- coding: utf-8 -*-
"""通道模式切换组件：可见光/热成像页签（定位 + 交互知识）。"""

from ..base_component import BaseComponent


class ChannelSwitch(BaseComponent):
    """通道模式切换：可见光（默认选中）/ 热成像。"""

    # ---- 定位器 ----
    VISIBLE_BTN_SEL = "#visible_select_btn"   # “可见光”页签（默认带 thrm_selected 类）
    THERMAL_BTN_SEL = "#thermal_select_btn"    # “热成像”页签
    _ACTIVE_CLASS = "thrm_selected"

    def is_thermal_active(self) -> bool:
        """当前是否处于热成像模式（页签带 thrm_selected 类）。"""
        cls = self.page.locator(self.THERMAL_BTN_SEL).first.get_attribute("class") or ""
        return self._ACTIVE_CLASS in cls

    def to_visible(self) -> None:
        """切换到可见光模式。"""
        with self.action_mark("channel.to_visible"):
            self.click(self.VISIBLE_BTN_SEL)

    def to_thermal(self) -> None:
        """切换到热成像模式。"""
        with self.action_mark("channel.to_thermal"):
            self.click(self.THERMAL_BTN_SEL)
