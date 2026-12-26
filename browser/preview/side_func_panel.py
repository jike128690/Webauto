# -*- coding: utf-8 -*-
"""预览页侧栏功能块组件：自定义小屏文字/红蓝灯/画中画/作业任务/抓图/看守点/
喷水/远程扫描/雨刷/灯光/激光（定位 + 交互）。

对应 #previewID_centent 内云台面板之外的其余功能区块；
隐藏区块（远程扫描/雨刷/灯光按钮）由设备能力决定是否显示。
注意：#remote_scan_* 与设置页重名，选择器按预览容器区分。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class SideFuncPanel(BaseComponent, FormOpsMixin):
    """预览页侧栏功能块。"""

    # ---- 自定义小屏文字 ----
    CUSTOM_OSD_INPUT_SEL = "#custom_osd_title_val"       # 文字输入
    CUSTOM_OSD_TIP_SEL = "#custom_osd_tip"               # 超长提示（红字）
    CUSTOM_OSD_REFRESH_SEL = "#custom_osd_title_refresh_btn"
    CUSTOM_OSD_SAVE_SEL = "#custom_osd_title_save_btn"

    # ---- 红蓝灯开关 ----
    RED_BLUE_MODE_SEL = "#RedBlueContrl_select"   # 0=关闭 1=打开 2=报警触发
    RED_BLUE_DURATION_SEL = "#RedBlueContrl_time"  # 持续时间
    RED_BLUE_SAVE_SEL = "#RedBlueContrl_save"

    # ---- 画中画（#3d_set_ul2）----
    PIP_MODE_SEL = "#pic_in_mode_select_id"        # 0默认 1变焦主图 2广角主图 3左右拼接 4仅变焦 5仅广角
    PIP_SUB_SIZE_SEL = "#Loop_size_select_id"      # 副图尺寸
    PIP_POSITION_SEL = "#circle_position_select_id"  # 副图位置（4=自定义时显示 X/Y）
    PIP_X_SEL = "#X_pos_input_id"
    PIP_Y_SEL = "#Y_pos_input_id"
    PIP_REFRESH_SEL = "#picture_in_picture_reflash"
    PIP_SAVE_SEL = "#picture_in_picture_save"

    # ---- 作业任务 ----
    JOB_TASK_SEL = "#Job_task_select_id"   # 0=关闭 1=自动 2=抓拍 3=跟踪

    # ---- 抓图 / 抓图预览 / 看守点 ----
    SNAP_PREVIEW_SEL = "#Preview_Picture"   # 抓图预览（新开 picFrame.html）
    SNAP_BTN_SEL = "#snap_TF"               # 抓图
    SET_GUARD_POINT_SEL = "#Set_guard_point"  # 设置看守点

    # ---- 喷水设置 ----
    WATER_TIME_SEL = "#water_monitor_val"   # 喷水时间 0-5000ms
    WATER_ON_SEL = "#water_monitor_on_btn"
    WATER_OFF_SEL = "#water_monitor_off_btn"

    # ---- 远程扫描（隐藏，与设置页重名 -> 按预览容器区分）----
    REMOTE_SCAN_START_SEL = "#previewID_centent #remote_scan_start_id"
    REMOTE_SCAN_STOP_SEL = "#previewID_centent #remote_scan_stop_id"
    REMOTE_SCAN_EXPORT_SEL = "#previewID_centent #remote_scan_export"

    # ---- 雨刷控制（隐藏）----
    WIPER_START_SEL = "#windshield_swicth_start_id"   # 开启雨刷
    WIPER_STOP_SEL = "#windshield_swicth_stop_id"     # 停止雨刷

    # ---- 灯光控制按钮（隐藏）----
    LAMP_START_SEL = "#Lamp_swicth_start_id"   # 开启灯光
    LAMP_STOP_SEL = "#Lamp_swicth_stop_id"    # 关闭灯光

    # ---- 灯光控制面板（#con_lamp_page）----
    WHITE_LIGHT_SWITCH_SEL = "#hyw_whiteLight_primary"    # 聚光调光开关
    WHITE_LIGHT_SLIDER_SEL = "#hyw_whiteLight_id"          # 聚光范围滑条
    WHITE_LIGHT_RANGE_SEL = "#hyw_whiteLight_range"        # 聚光范围值
    INFRARED_LAMP_SWITCH_SEL = "#hyw_infraredLamp_primary"  # 红外调光开关
    INFRARED_LAMP_SLIDER_SEL = "#hyw_infraredLamp_id"        # 红外范围滑条
    INFRARED_LAMP_RANGE_SEL = "#hyw_infraredLamp_range"      # 红外范围值

    # ---- 激光灯（#con_laser_lamp_page）----
    LASER_LAMP_SWITCH_SEL = "#LightGetStatus_primary"      # 开关
    LASER_LAMP_BRIGHTNESS_SEL = "#LightSetBrightness_id"   # 亮度滑条
    LASER_LAMP_IRIS_SEL = "#IrisSet_id"                     # 光斑滑条

    # ---- 激光控制（#con_laser_page）----
    SINGLE_RANGING_SEL = "#single_laser_box"          # 单次测距
    CONTINUOUS_RANGING_SEL = "#Continuous_laser_primary"  # 连续测距开关

    # ---- 自定义小屏文字 ----
    def set_custom_osd(self, text: str) -> None:
        """输入自定义小屏文字并保存。"""
        with self.action_mark("side.set_custom_osd"):
            self.fill(self.CUSTOM_OSD_INPUT_SEL, text)
            self.click(self.CUSTOM_OSD_SAVE_SEL)

    def refresh_custom_osd(self) -> None:
        """刷新自定义小屏文字。"""
        with self.action_mark("side.refresh_custom_osd"):
            self.click(self.CUSTOM_OSD_REFRESH_SEL)

    # ---- 红蓝灯 ----
    def set_red_blue(self, mode: str, duration: str) -> None:
        """设置红蓝灯开关模式（0/1/2）与持续时间并保存。"""
        with self.action_mark(f"side.set_red_blue:{mode},{duration}"):
            self.select_option(self.RED_BLUE_MODE_SEL, mode)
            self.fill(self.RED_BLUE_DURATION_SEL, duration)
            self.click(self.RED_BLUE_SAVE_SEL)

    # ---- 画中画 ----
    def set_pip(self, mode: str, sub_size: str, position: str,
                x: str | None = None, y: str | None = None) -> None:
        """设置画中画并保存；position=4（自定义）时需提供 X/Y。"""
        with self.action_mark(f"side.set_pip:{mode},{position}"):
            self.select_option(self.PIP_MODE_SEL, mode)
            self.select_option(self.PIP_SUB_SIZE_SEL, sub_size)
            self.select_option(self.PIP_POSITION_SEL, position)
            if position == "4":
                self.fill(self.PIP_X_SEL, x or "0")
                self.fill(self.PIP_Y_SEL, y or "0")
            self.click(self.PIP_SAVE_SEL)

    def refresh_pip(self) -> None:
        """刷新画中画配置。"""
        with self.action_mark("side.refresh_pip"):
            self.click(self.PIP_REFRESH_SEL)

    # ---- 作业任务 ----
    def set_job_task(self, mode: str) -> None:
        """设置作业任务模式（0=关闭 1=自动 2=抓拍 3=跟踪）。"""
        with self.action_mark(f"side.set_job_task:{mode}"):
            self.select_option(self.JOB_TASK_SEL, mode)

    # ---- 抓图 / 看守点 ----
    def snap_preview(self) -> None:
        """打开抓图预览窗口（picFrame.html）。"""
        with self.action_mark("side.snap_preview"):
            self.click(self.SNAP_PREVIEW_SEL)

    def snap(self) -> None:
        """抓图（保存到存储）。"""
        with self.action_mark("side.snap"):
            self.click(self.SNAP_BTN_SEL)

    def set_guard_point(self) -> None:
        """设置看守点。"""
        with self.action_mark("side.set_guard_point"):
            self.click(self.SET_GUARD_POINT_SEL)

    # ---- 喷水 ----
    def spray(self, duration_ms: str, on: bool = True) -> None:
        """喷水：设置喷水时间后启动/停止。"""
        with self.action_mark(f"side.spray:{'on' if on else 'off'}"):
            self.fill(self.WATER_TIME_SEL, duration_ms)
            self.click(self.WATER_ON_SEL if on else self.WATER_OFF_SEL)

    def spray_on(self) -> None:
        """启动喷水。"""
        with self.action_mark("side.spray_on"):
            self.click(self.WATER_ON_SEL)

    def spray_off(self) -> None:
        """停止喷水。"""
        with self.action_mark("side.spray_off"):
            self.click(self.WATER_OFF_SEL)

    # ---- 远程扫描 ----
    def remote_scan_start(self) -> None:
        """开始远程扫描。"""
        with self.action_mark("side.remote_scan_start"):
            self.click(self.REMOTE_SCAN_START_SEL)

    def remote_scan_stop(self) -> None:
        """停止远程扫描。"""
        with self.action_mark("side.remote_scan_stop"):
            self.click(self.REMOTE_SCAN_STOP_SEL)

    def remote_scan_export(self) -> None:
        """导出扫描数据。"""
        with self.action_mark("side.remote_scan_export"):
            self.click(self.REMOTE_SCAN_EXPORT_SEL)

    # ---- 雨刷 ----
    def wiper_start(self) -> None:
        """开启雨刷。"""
        with self.action_mark("side.wiper_start"):
            self.click(self.WIPER_START_SEL)

    def wiper_stop(self) -> None:
        """停止雨刷。"""
        with self.action_mark("side.wiper_stop"):
            self.click(self.WIPER_STOP_SEL)

    # ---- 灯光按钮 ----
    def lamp_start(self) -> None:
        """开启灯光。"""
        with self.action_mark("side.lamp_start"):
            self.click(self.LAMP_START_SEL)

    def lamp_stop(self) -> None:
        """关闭灯光。"""
        with self.action_mark("side.lamp_stop"):
            self.click(self.LAMP_STOP_SEL)

    # ---- 灯光控制面板 ----
    def white_light(self, on: bool, ratio: float | None = None) -> None:
        """聚光调光：开关并可选拖动范围滑条（0~1）。"""
        with self.action_mark(f"side.white_light:{on}"):
            (self.check if on else self.uncheck)(self.WHITE_LIGHT_SWITCH_SEL)
            if ratio is not None:
                self.drag_slider(self.WHITE_LIGHT_SLIDER_SEL, ratio)

    def infrared_lamp(self, on: bool, ratio: float | None = None) -> None:
        """红外调光：开关并可选拖动范围滑条（0~1）。"""
        with self.action_mark(f"side.infrared_lamp:{on}"):
            (self.check if on else self.uncheck)(self.INFRARED_LAMP_SWITCH_SEL)
            if ratio is not None:
                self.drag_slider(self.INFRARED_LAMP_SLIDER_SEL, ratio)

    # ---- 激光灯 ----
    def laser_lamp(self, on: bool, brightness: float | None = None,
                   iris: float | None = None) -> None:
        """激光灯：开关并可选拖动亮度/光斑滑条（0~1）。"""
        with self.action_mark(f"side.laser_lamp:{on}"):
            (self.check if on else self.uncheck)(self.LASER_LAMP_SWITCH_SEL)
            if brightness is not None:
                self.drag_slider(self.LASER_LAMP_BRIGHTNESS_SEL, brightness)
            if iris is not None:
                self.drag_slider(self.LASER_LAMP_IRIS_SEL, iris)

    # ---- 激光控制 ----
    def single_ranging(self) -> None:
        """单次测距。"""
        with self.action_mark("side.single_ranging"):
            self.click(self.SINGLE_RANGING_SEL)

    def continuous_ranging(self, on: bool = True) -> None:
        """连续测距开关。"""
        with self.action_mark(f"side.continuous_ranging:{on}"):
            (self.check if on else self.uncheck)(self.CONTINUOUS_RANGING_SEL)
