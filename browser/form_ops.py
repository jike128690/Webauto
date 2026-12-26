# -*- coding: utf-8 -*-
"""表单批量操作 mixin：把 {选择器: 值} 映射一次性应用到页面表单。

PageActions 只提供单元素原子操作，本 mixin 在其上叠加批量语义
（fill_fields / select_fields / toggle_fields / drag_slider），
供设置页等表单密集型组件复用；与 BaseComponent 组合使用：
    class NetworkPanel(BaseComponent, FormOpsMixin): ...
"""

from .page_actions import PageActions


class FormOpsMixin(PageActions):
    """按映射批量操作表单控件（填充/下拉选择/复选开关/滑条拖动）。"""

    def fill_fields(self, fields: dict[str, str]) -> None:
        """按 {选择器: 文本} 依次填充输入框。"""
        for sel, value in fields.items():
            self.fill(sel, value)

    def select_fields(self, fields: dict[str, str]) -> None:
        """按 {选择器: 选项值} 依次选择下拉项（值必须是 option 的 value）。"""
        for sel, value in fields.items():
            self.select_option(sel, value)

    def toggle_fields(self, fields: dict[str, bool]) -> None:
        """按 {选择器: 目标态} 依次切换复选开关（True=勾选，False=取消）。"""
        for sel, enabled in fields.items():
            (self.check if enabled else self.uncheck)(sel)

    def drag_slider(self, slider_sel: str, ratio: float) -> None:
        """把 jQuery UI 滑条拖到 [0, 1] 比例位置（ratio 越大越靠右）。

        slider_sel 为滑条容器（.ui-slider），把手自动取其 .ui-slider-handle。
        """
        handle_sel = f"{slider_sel} .ui-slider-handle"
        box = self.page.locator(handle_sel).bounding_box()
        track = self.page.locator(slider_sel).bounding_box()
        if box is None or track is None:
            raise ValueError(f"Slider not visible: {slider_sel}")
        ratio = max(0.0, min(1.0, ratio))
        target_x = track["x"] + (track["width"] - box["width"]) * ratio
        center_y = box["y"] + box["height"] / 2
        self.page.mouse.move(box["x"] + box["width"] / 2, center_y)
        self.page.mouse.down()
        try:
            self.page.mouse.move(target_x, center_y, steps=8)
        finally:
            self.page.mouse.up()
