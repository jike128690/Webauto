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
    THIRD_STREAM_SEL = "#web_Third_stream"      # 第三码流（默认隐藏）
    FOURTH_STREAM_SEL = "#web_Fourth_stream"    # 第四码流（默认隐藏）
    FULLSCREEN_SEL = "#web_fullscreen"
    ELECZOOM_SEL = "#web_eleczoom"
    VOICE_SEL = "#web_voice"
    RECORD_SEL = "#web_record"
    SNAP_SEL = "#web_snap"
    TALK_SEL = "#web_talk"
    TALK_OFF_SEL = "#web_talkOff"   # 麦克风关闭态图标
    OFF_SEL = "#web_off"            # 停止（通道开启后显示）
    PLAY_SEL = "#web_play"          # 播放/打开通道（回放视图显示）
    STOP_SEL = "#web_stop"          # 停止通道（回放视图显示）

    # ---- OCX 插件模式工具栏（#Preview_playbackpage_ocx_box，备用）----
    OCX_BOX_SEL = "#Preview_playbackpage_ocx_box"
    OCX_DEFAULT_SCALE_SEL = "#defaultScaleBtn"
    OCX_ORIGINAL_SEL = "#originalBtn"
    OCX_FIT_WINDOW_SEL = "#fitWindowBtn"
    OCX_MAIN_STREAM_SEL = "#main_stream"
    OCX_SUB_STREAM_SEL = "#sub_stream"
    OCX_THIRD_STREAM_SEL = "#Third_stream"
    OCX_FOURTH_STREAM_SEL = "#Fourth_stream"
    OCX_FULLSCREEN_SEL = "#fullscreen"
    OCX_ELECZOOM_SEL = "#eleczoom"
    OCX_VOICE_SEL = "#voice"
    OCX_RECORD_SEL = "#record"
    OCX_SNAP_SEL = "#snap"
    OCX_PLAY_SEL = "#play"
    OCX_STOP_SEL = "#stop"
    OCX_TALK_SEL = "#talk"
    OCX_DOWNLOAD_SEL = "#downloadOcxLink"  # 插件下载提示链接

    _SIZE_SEL = {"fit": FIT_WINDOW_SEL, "default": DEFAULT_SCALE_SEL,
                 "original": ORIGINAL_SEL}
    _STREAM_SEL = {"main": MAIN_STREAM_SEL, "sub": SUB_STREAM_SEL,
                   "third": THIRD_STREAM_SEL, "fourth": FOURTH_STREAM_SEL}

    def set_size(self, mode: str = "fit") -> None:
        """切换画面尺寸（fit/default/original）。"""
        with self.action_mark(f"tools.set_size:{mode}"):
            self.click(self._SIZE_SEL[mode])

    def switch_stream(self, stream: str = "main") -> None:
        """切换码流（main/sub/third/fourth）。"""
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

    # ---- 通道/回放控制（web_play/web_stop/web_off 仅回放视图显示）----
    def play(self) -> None:
        """播放/打开通道。"""
        with self.action_mark("tools.play"):
            self.click(self.PLAY_SEL)

    def stop(self) -> None:
        """停止/关闭通道。"""
        with self.action_mark("tools.stop"):
            self.click(self.STOP_SEL)

    def off(self) -> None:
        """停止播放（通道开启后工具栏出现的停止按钮）。"""
        with self.action_mark("tools.off"):
            self.click(self.OFF_SEL)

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
