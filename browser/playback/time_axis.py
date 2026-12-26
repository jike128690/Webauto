# -*- coding: utf-8 -*-
"""回放时间轴组件：缩放按钮 + 刻度轴 + 播放指示线（定位 + 交互知识）。

时间轴 #time_box 仅在回放视图显示（display:none -> block）。
"""

from ..base_component import BaseComponent


class TimeAxis(BaseComponent):
    """回放时间轴：web_timeAxis_interval_add(+) / _sub(-) 缩放。"""

    # ---- 定位器 ----
    BOX_SEL = "#time_box"                        # 时间轴容器（回放视图显示）
    ZOOM_IN_SEL = "#web_timeAxis_interval_add"    # 放大（+）
    ZOOM_OUT_SEL = "#web_timeAxis_interval_sub"   # 缩小（-）
    AXIS_SEL = "#time_axis"                       # 刻度轴
    SHOW_BOX_SEL = "#time_show_box"              # 当前时刻显示
    LINE_BOX_SEL = "#time_line_box"              # 播放指示线容器
    LINE_SEL = "#time_line"                      # 播放指示线
    LINE_TITLE_SEL = "#time_title_show"           # 指示线时刻文本

    def is_shown(self) -> bool:
        """时间轴是否可见（仅回放视图显示）。"""
        return self.page.locator(self.BOX_SEL).first.is_visible()

    def zoom_in(self, times: int = 1) -> None:
        """时间轴放大（连点 times 次）。"""
        with self.action_mark(f"timeline.zoom_in:x{times}"):
            self.click(self.ZOOM_IN_SEL, click_count=times)

    def zoom_out(self, times: int = 1) -> None:
        """时间轴缩小（连点 times 次）。"""
        with self.action_mark(f"timeline.zoom_out:x{times}"):
            self.click(self.ZOOM_OUT_SEL, click_count=times)

    def current_title(self) -> str:
        """读取播放指示线当前时刻文本。"""
        return self.text(self.LINE_TITLE_SEL)
