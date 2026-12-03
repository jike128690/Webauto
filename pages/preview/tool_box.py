# -*- coding: utf-8 -*-
"""视频工具栏定位器：dataclass 集中管理 #tool_box 内视频操作控件。"""

from dataclasses import dataclass


@dataclass
class ToolBox:
    """视频工具栏（#tool_box）各控件定位器。"""

    player_screen: str = "#player_screen"

    tool_box: str = "#tool_box"
    default_scale: str = "#web_defaultScaleBtn"
    original: str = "#web_originalBtn"
    fit_window: str = "#web_fitWindowBtn"

    main_stream: str = "#web_main_stream"
    sub_stream: str = "#web_sub_stream"


    fullscreen: str = "#web_fullscreen"
    eleczoom: str = "#web_eleczoom"
    voice: str = "#web_voice"

    record: str = "#web_record"
    snap: str = "#web_snap"

    talk: str = "#web_talk"

