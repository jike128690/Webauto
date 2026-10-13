# -*- coding: utf-8 -*-
"""云台控制定位器：dataclass 集中管理 PTZ 控件。"""

from dataclasses import dataclass


@dataclass
class PTZControl:
    """云台控制面板各控件定位器（直接用于 locator）。"""

    yun_id: str = "#yun_id"
    ptz_up: str = "#ptzup"
    ptz_right_up: str = "#ptzrightup"
    ptz_right: str = "#ptz_right"
    ptz_right_down: str = "#ptzrightdown"
    ptz_down: str = "#ptzdown"
    ptz_left_down: str = "#ptzleftdown"
    ptz_left: str = "#ptzleft"
    ptz_left_up: str = "#ptzleftup"
    ptz_zoom_add: str = "#ptz_zoomAdd"
    zoom_tab: str = "变倍"
    ptz_zoom_sub: str = "#ptz_zoomSub"
    ptz_focus_sub: str = "#ptz_focusSub"
    focus_label: str = "#focuslbl"
    ptz_focus_add: str = "#ptz_focusAdd"
    ptz_iris_add: str = "#ptz_irisAdd"
    iris_tab: str = "光圈"
    ptz_iris_sub: str = "#ptz_irisSub"
    ptz_speed: str = "#ptzspeed"
    """
    云台速度控制面板
    """

    # 云台速度条
    slider_thumb: str = "#horizontal_slider span"
    # 云台速度值
    slider_val: str = "#horizontal_slider_val"

    # 云台速度条滑块
    slider_handle: str = '#horizontal_slider .ui-slider-handle'

    preset_label: str = "预置位:"
    prepoint: str = "#prepoint"
    preset_call_title: str = "调用预置点"
    preset_set_title: str = "设置预置点"
