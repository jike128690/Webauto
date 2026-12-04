# -*- coding: utf-8 -*-
"""视频工具栏组件（原定位器 dataclass 升级为组件：定位 + 交互）。"""

from ..base_component import BaseComponent


class ToolBox(BaseComponent):
    """视频工具栏（#tool_box）：画面尺寸/码流/全屏/局部放大/声音/录像/抓图。"""

    # ---- 定位器 ----
    PLAYER_SCREEN_SEL = "#player_screen"
    TOOL_BOX_SEL = "#tool_box"
    DEFAULT_SCALE_SEL = "#web_defaultScaleBtn"
    ORIGINAL_SEL = "#web_originalBtn"
    FIT_WINDOW_SEL = "#web_fitWindowBtn"
    MAIN_STREAM_SEL = "#web_main_stream"
    SUB_STREAM_SEL = "#web_sub_stream"
    FULLSCREEN_SEL = "#web_fullscreen"
    ELECZOOM_SEL = "#web_eleczoom"
    VOICE_SEL = "#web_voice"
    RECORD_SEL = "#web_record"
    SNAP_SEL = "#web_snap"
    TALK_SEL = "#web_talk"

    _SIZE_SEL = {"fit": FIT_WINDOW_SEL, "default": DEFAULT_SCALE_SEL,
                 "original": ORIGINAL_SEL}
    _STREAM_SEL = {"main": MAIN_STREAM_SEL, "sub": SUB_STREAM_SEL}

    def set_size(self, mode: str = "fit") -> None:
        """切换画面尺寸（fit/default/original）。"""
        with self.action_mark(f"tools.set_size:{mode}"):
            self.click(self._SIZE_SEL[mode])

    def switch_stream(self, stream: str = "main") -> None:
        """切换码流（main/sub）。"""
        with self.action_mark(f"tools.switch_stream:{stream}"):
            self.click(self._STREAM_SEL[stream])

    def fullscreen(self) -> None:
        """全屏。"""
        with self.action_mark("tools.fullscreen"):
            self.click(self.FULLSCREEN_SEL)

    def eleczoom(self) -> None:
        """局部放大。"""
        with self.action_mark("tools.eleczoom"):
            self.click(self.ELECZOOM_SEL)

    def voice(self) -> None:
        """开关声音。"""
        with self.action_mark("tools.voice"):
            self.click(self.VOICE_SEL)

    def record(self) -> None:
        """手动录像。"""
        with self.action_mark("tools.record"):
            self.click(self.RECORD_SEL)

    def snap(self) -> None:
        """抓图。"""
        with self.action_mark("tools.snap"):
            self.click(self.SNAP_SEL)

    def draw_box(self, from_ratio: tuple[float, float] = (0.25, 0.25),
                 to_ratio: tuple[float, float] = (0.75, 0.75)) -> None:
        """在播放画面按住画框（起点拖对角到终点后松开）。"""
        with self.action_mark("tools.draw_box"):
            box = self.page.locator(self.PLAYER_SCREEN_SEL).bounding_box()
            x1 = box["x"] + box["width"] * from_ratio[0]
            y1 = box["y"] + box["height"] * from_ratio[1]
            x2 = box["x"] + box["width"] * to_ratio[0]
            y2 = box["y"] + box["height"] * to_ratio[1]
            self.page.mouse.move(x1, y1)
            self.page.mouse.down()
            self.page.mouse.move(x2, y2, steps=10)
            self.page.mouse.up()
