# -*- coding: utf-8 -*-
"""报警设置面板组件：移动侦测/温度/遮挡/报警输入/甲烷/全屏测温/气体/
报警输出/声光/声音/异常/报警服务器/智能报警（定位 + 交互）。

对应侧栏“报警设置”各二级面板；经 SetupPage.open_panel("alarm", xxx) 打开。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class AlarmPanel(BaseComponent, FormOpsMixin):
    """报警设置：各类报警的 启用开关 + 参数 + 保存 组合。"""

    # ================= 移动侦测（#motion_detection_module）=================
    MOTION_ENABLE_SEL = "#detection_primary"      # 侦测开关
    MOTION_SENSIBILITY_SLIDER_SEL = "#sensibility_slider"   # 灵敏度滑条
    MOTION_GAP_TIME_SEL = "#gap_time"             # 侦测间隙时间
    MOTION_LINK_SAVE_SEL = "#link_save"           # 联动方式保存
    MOTION_TIME_SAVE_SEL = "#motiontime_save"     # 侦测时间保存
    MOTION_CLEAR_ALL_SEL = "#motion_clear_all"    # 清除全部区域
    MOTION_AREA_SAVE_SEL = "#area_save"           # 区域保存

    # ================= 温度报警（#Alarm_Temp_module）=================
    TEMP_ENABLE_SEL = "#Alarm_Temp_primary"        # 开关
    TEMP_INTERVAL_SEL = "#Alarm_Temp_Interval_second_val"   # 检测间隔(秒)
    TEMP_ALARM_VALUE_SEL = "#Temp_Alarm_Value_val"           # 报警温度
    TEMP_TRANS_TYPE_SEL = "#Temp_Transmission_type_val"      # 传输类型
    TEMP_TRANS_DISTANCE_SEL = "#Temp_Transmission_distance_val"  # 传输距离
    TEMP_EMISSIVITY_SEL = "#Temp_Alarm_emissivity_val"       # 发射率
    TEMP_AREA1_SWITCH_SEL = "#Regional_setting_var1_primary"  # 区域1 开关
    TEMP_AREA1_VALUE_SEL = "#Alarm_Temp_set_val1"             # 区域1 温度
    TEMP_AREA1_SAVE_SEL = "#Alarm_Temp_save_val1"             # 区域1 保存
    TEMP_AREA2_SWITCH_SEL = "#Regional_setting_var2_primary"
    TEMP_AREA2_VALUE_SEL = "#Alarm_Temp_set_val2"
    TEMP_AREA2_SAVE_SEL = "#Alarm_Temp_save_val2"
    TEMP_AREA3_SWITCH_SEL = "#Regional_setting_var3_primary"
    TEMP_AREA3_VALUE_SEL = "#Alarm_Temp_set_val3"
    TEMP_AREA3_SAVE_SEL = "#Alarm_Temp_save_val3"
    TEMP_AREA4_SWITCH_SEL = "#Regional_setting_var4_primary"
    TEMP_AREA4_VALUE_SEL = "#Alarm_Temp_set_val4"
    TEMP_AREA4_SAVE_SEL = "#Alarm_Temp_save_val4"
    TEMP_SAVE_SEL = "#Alarm_Temp_save"             # 总保存

    # ================= 遮挡报警（#keep_out_alarm_module）=================
    KEEPOUT_ENABLE_SEL = "#keep_out_primary"
    KEEPOUT_SENSITIVE_SEL = "#keep_out_Sensitive"   # 灵敏度
    KEEPOUT_GAP_TIME_SEL = "#keep_out_gap_time"
    KEEPOUT_SAVE_SEL = "#keepout_save"               # 联动方式保存
    KEEPOUT_TIME_SAVE_SEL = "#outtime_save"          # 报警时间保存
    KEEPOUT_CLEAR_ALL_SEL = "#keepout_Clear_all"
    KEEPOUT_WAY_SAVE_SEL = "#keepway_save"           # 区域保存

    # ================= 报警输入（#alarm_input_module）=================
    ALARM_INPUT_ENABLE_SEL = "#alarm_input_primary"
    ALARM_INPUT_NAME_SEL = "#alarm_input_name"
    ALARM_INPUT_GAP_TIME_SEL = "#alarm_input_gap_time"
    INPUT_WAY_SAVE_SEL = "#inputway_save"
    INPUT_TIME_SAVE_SEL = "#inputtime_save"

    # ================= 甲烷浓度报警（#alarm_Ch4_module）=================
    CH4_ENABLE_SEL = "#alarm_Ch4_primary"
    CH4_LASER_ENABLE_SEL = "#methane_laser_primary"   # 激光甲烷开关
    CH4_RANGE_SEL = "#Alarm_Al_Ch4_range_value"       # 量程
    CH4_PRECISION_SEL = "#Alarm_Al_Ch4_Precision_value"  # 精度
    CH4_LOW_SEL = "#Alarm_Al_Ch4_low_value"            # 低阈值
    CH4_HIGH_SEL = "#Alarm_Al_Ch4_high_value"          # 高阈值
    CH4_SAVE_SEL = "#Ch4_AI_save"

    # ================= 全屏测温温度报警（#alarm_ScreenTemp_module）=================
    SCREEN_TEMP_ENABLE_SEL = "#ScreenTemp_primary"
    SCREEN_TEMP_ALARM_SEL = "#alarm_ScreenTemp_primary"
    SCREEN_TEMP_LOW_SEL = "#Alarm_Al_ScreenTemp_low_value"
    SCREEN_TEMP_HIGH_SEL = "#Alarm_Al_ScreenTemp_high_value"
    SCREEN_TEMP_SAVE_SEL = "#ScreenTemp_AI_save"

    # ================= 气体浓度报警（#alarm_Gas_module）=================
    GAS_ENABLE_SEL = "#alarm_Gas_primary"
    GAS_CALIBRATION_SEL = "#Alarm_calibration_primary"   # 校准开关
    GAS_CH4_HIGH_SEL = "#Alarm_CH4_high_value"
    GAS_CH4_LOW_SEL = "#Alarm_CH4_low_value"
    GAS_CO_HIGH_SEL = "#Alarm_CO_high_value"
    GAS_CO_LOW_SEL = "#Alarm_CO_low_value"
    GAS_O2_HIGH_SEL = "#Alarm_O2_high_value"
    GAS_O2_LOW_SEL = "#Alarm_O2_low_value"
    GAS_HS_HIGH_SEL = "#Alarm_HS_high_value"
    GAS_HS_LOW_SEL = "#Alarm_HS_low_value"
    GAS_SHOW_EX_SEL = "#Show_EX_primary"        # 显示可燃气
    GAS_SHOW_O2_SEL = "#Show_O2_primary"        # 显示氧气
    GAS_SHOW_H2S_SEL = "#Show_H2S_primary"       # 显示硫化氢
    GAS_SHOW_CO_SEL = "#Show_CO_primary"        # 显示一氧化碳
    GAS_EXPORT_START_SEL = "#datetimepicker11"   # 导出起始时间
    GAS_EXPORT_START_H_SEL = "#Gas_export_start_h"
    GAS_EXPORT_START_M_SEL = "#Gas_export_start_m"
    GAS_EXPORT_START_S_SEL = "#Gas_export_start_s"
    GAS_EXPORT_END_SEL = "#datetimepicker12"     # 导出结束时间
    GAS_EXPORT_END_H_SEL = "#Gas_export_end_h"
    GAS_EXPORT_END_M_SEL = "#Gas_export_end_m"
    GAS_EXPORT_END_S_SEL = "#Gas_export_end_s"
    GAS_TIMING_ENABLE_SEL = "#timingEnable_switch"      # 定时联动开关
    GAS_TIMING_LINK_SEL = "#second_timingLink_val"     # 定时联动间隔
    GAS_LINKAGE_ENABLE_SEL = "#linkageEnable_primary"   # 联动开关
    GAS_SAVE_SEL = "#Gas_AI_save"
    GAS_EXPORT_SEL = "#Gas_export"                     # 导出

    # ================= 报警输出（#alarm_output_module）=================
    ALARM_OUTPUT_NAME_SEL = "#alarm_output_name"
    ALARM_OUTPUT_MODE_SEL = "#alarm_input_primary1"   # 输出模式（select，命名沿用源码）
    ALARM_OUTPUT_ENABLE_SEL = "#alarm_output_primary"
    OUTPUT_SAVE_SEL = "#outway_save"

    # ================= 声光报警（#Audible_visual_alarm_module）=================
    LIGHT_SOUND_AUDIO_FILE_SEL = "#Import_audio_fileArr"      # 音频文件选择
    LIGHT_SOUND_UPLOAD_SEL = "#Import_audio"                  # 上传文件
    LIGHT_ENABLE_SEL = "#Alarm_Light_primary"                 # 灯光开关
    LIGHT_FREQUENCY_SEL = "#Flash_frequency_select"           # 频闪频率
    LIGHT_INTENSITY_SLIDER_SEL = "#Intensity_light"           # 灯光强度滑条
    LIGHT_SOUND_VOICE_ENABLE_SEL = "#Alarm_Voice_primary"    # 声音开关
    LIGHT_SOUND_INTENSITY_SLIDER_SEL = "#Intensity_Audio"    # 声音强度滑条
    LIGHT_SOUND_SAVE_SEL = "#AudibleVisual"

    # ================= 声音报警（#Audible_alarm_module）=================
    SOUND_FILE_SEL = "#Import_soundFile_fileArr"     # 音频文件选择
    SOUND_UPLOAD_SEL = "#Import_sound"               # 上传文件
    SOUND_DELETE_SEL = "#soundFile_del"              # 删除
    SOUND_ENABLE_SEL = "#Alarm_sound_primary"       # 声音报警开关
    SOUND_DELAY_SEL = "#Alarm_sound_delay_input"     # 报警延迟
    SOUND_INTENSITY_SLIDER_SEL = "#Intensity_sound"  # 音量滑条
    SOUND_SAVE_SEL = "#sound_save"

    # ================= 异常报警（#alarm_abnormal_module）=================
    ABNORMAL_TYPE_SEL = "#alarm_output_type"    # 异常类型
    ABNORMAL_SAVE_SEL = "#normalway_save"

    # ================= 报警服务器（#alarm_serverAI_list_module）=================
    SERVER_AI_ADD_SEL = "#serverAI_list_add"    # 添加
    SERVER_AI_DEL_SEL = "#serverAI_list_del"    # 删除
    SERVER_AI_SAVE_SEL = "#serverAI_list_save"  # 保存

    # ================= 智能报警（#alarm_ai_module）=================
    AI_BOX_SEL = "#alarm_ai_module"
    AI_LINKAGE_MODE_SAVE_SEL = "#save_getAI_Linkage_mode"   # 联动方式保存
    AI_ENABLE_SEL = "#ai_enable_switch"                     # 智能分析开关
    AI_IMPOWER_SEL = "#ai_impower_switch"                    # 授权码
    AI_OSD_ENABLE_SEL = "#ai_osd_enable_switch"              # AI OSD 开关
    AI_FRAME_ENABLE_SEL = "#ai_frame_enable_switch"          # 框选开关
    AI_GENERAL_REFRESH_SEL = "#General_AI_refresh"
    AI_GENERAL_SAVE_SEL = "#General_AI_save"
    AI_EXTEND_FACE_EXT_SEL = "#AI_Extend_Func_FaceExt_val"       # 人脸扩展
    AI_EXTEND_IMG_QUALITY_SEL = "#AI_Extend_Func_ImageQuality_val"  # 画质
    AI_EXTEND_CROP_SEL = "#AI_Extend_Func_CropEnable_enable_val"   # 裁剪使能
    AI_EXTEND_CUT_ENABLE_SEL = "#AI_Extend_Func_cut_enable"
    AI_EXTEND_CUT_WIDTH_SEL = "#AI_Extend_Func_cut_width_val"
    AI_EXTEND_CUT_HEIGHT_SEL = "#AI_Extend_Func_cut_height_val"
    AI_EXTEND_CUT_X_SEL = "#AI_Extend_Func_cut_X_pos_val"
    AI_EXTEND_CUT_Y_SEL = "#AI_Extend_Func_cut_Y_pos_val"
    AI_EXTEND_FACE_EXPOSURE_SEL = "#AI_Extend_Func_FaceExposure_enable"
    AI_EXTEND_FACE_LUMA_SEL = "#AI_Extend_Func_cut_FaceLuma_val"
    AI_EXTEND_SAVE_SEL = "#save_AI_Extend_Func"
    AI_STAR_PLATFORM_TAB_SEL = "#alarm_platform_output_two_text"   # 平台设置页签
    AI_EXTEND_TAB_SEL = "#AI_Exten_func"                            # AI扩展功能页签
    STAR_PLATFORM_ENABLE_SEL = "#platform_enable_switch"
    STAR_ADDR_SEL = "#platform_serve_addr_val"
    STAR_PORT_SEL = "#platform_serve_port_val"
    STAR_STATE_SEL = "#platform_serve_connect_state_val"        # 连接状态（只读）
    STAR_ADDR2_SEL = "#platform_serve_addr2_val"
    STAR_PORT2_SEL = "#platform_serve_port2_val"
    STAR_STATE2_SEL = "#platform_serve_connect_state2_val"
    STAR_DEVICE_ID_SEL = "#platform_serve_deviceId_val"
    STAR_COLLECT_INTERVAL_SEL = "#platform_Collection_interval_val"  # 采集间隔
    STAR_OSD_INTERVAL_SEL = "#platform_OSD_interval_val"
    STAR_OSD_URL_SEL = "#platform_OSD_url_val"
    STAR_OSD_ALT_SEL = "#XJ_OSDCTRL_ALT_val"         # 高度OSD开关
    STAR_OSD_SPEED_SEL = "#XJ_OSDCTRL_SPEED_val"     # 速度OSD开关
    STAR_OSD_LATLNG_SEL = "#XJ_OSDCTRL_LATLNG_val"   # 经纬度OSD开关
    STAR_OSD_PROV_SEL = "#XJ_OSDCTRL_PROV_val"       # 省OSD开关
    STAR_OSD_CITY_SEL = "#XJ_OSDCTRL_CITY_val"
    STAR_OSD_DIST_SEL = "#XJ_OSDCTRL_DIST_val"
    STAR_OSD_DETAIL_SEL = "#XJ_OSDCTRL_DETAIL_val"
    STAR_OSD_TEXT_TYPE_SEL = "#XJ_OSDCTRL_textType_val"
    STAR_SAVE_SEL = "#xingji_save"
    INTRUSION_ENABLE_SEL = "#Area_intrusion_primary"          # 区域入侵开关
    INTRUSION_AREA_SEL = "#Area_intrusion_select_area"        # 区域选择
    INTRUSION_HUMAN_SEL = "#Area_intrusion_Human_primary"     # 人形检测
    INTRUSION_CAR_SEL = "#Area_intrusion_car_primary"         # 车辆检测
    INTRUSION_TIME_SEL = "#Area_intrusion_time_input"          # 时间
    INTRUSION_SENSITIVITY_SEL = "#Area_intrusion_sensitivity_input"
    INTRUSION_SAVE_SEL = "#Area_intrusion_save"
    CROSS_BORDER_ENABLE_SEL = "#Cross_border_primary"          # 越界检测开关
    CROSS_BORDER_AREA_SEL = "#Cross_border_select_area"
    CROSS_BORDER_HUMAN_SEL = "#Cross_border_Human_primary"
    CROSS_BORDER_CAR_SEL = "#Cross_border_car_primary"
    CROSS_BORDER_DIRECTION_SEL = "#Cross_border_direction_val"  # 方向
    CROSS_BORDER_TIME_SEL = "#Cross_border_time_input"
    CROSS_BORDER_SENSITIVITY_SEL = "#Cross_border_sensitivity_input"
    CROSS_BORDER_SAVE_SEL = "#Cross_border_save"
    AI_ALGORITHM_SEL = "#ai_algorithm_select"                  # 算法选择
    AI_FACE_DETECT_SEL = "#ai_human_face_detect_enable_switch"   # 人脸检测
    AI_FACEMASK_DETECT_SEL = "#ai_human_facemask_detect_enable_switch"  # 口罩检测
    AI_HUMAN_SHAPE_SEL = "#ai_human_shape_detect_enable_switch"  # 人形检测
    AI_HELMET_SEL = "#ai_human_helmet_detect_enable_switch"      # 安全帽检测
    AI_CONFIDENCE_SEL = "#ai_confidenceLevel_val"               # 置信度
    AI_FACE_WIDTH_SEL = "#ai_faceWidth_val"                     # 人脸宽度
    AI_FACE_HEIGHT_SEL = "#ai_faceHeight_val"                   # 人脸高度
    AI_SNAP_ENABLE_SEL = "#snapEnable_switch"                    # 抓拍开关
    AI_CAR_MOTOR_SEL = "#ai_car_motor_detect_enable_switch"      # 机动车检测
    AI_CAR_NON_MOTOR_SEL = "#ai_car_non_motor_detect_enable_switch"  # 非机动车
    AI_CAR_LICENCE_SEL = "#ai_car_licence_detect_enable_switch"  # 车牌检测
    AI_PLATE_CONFIDENCE_SEL = "#ai_plateConfidence_val"
    AI_PLATE_WIDTH_SEL = "#ai_plateWidth_val"
    AI_ALARM_INTERVAL_SEL = "#ai_alarm_interval_value"          # 报警间隔
    AI_ALARM_FACEMASK_SEL = "#ai_alarm_facemask_enable_switch"
    AI_ALARM_HELMET_SEL = "#ai_alarm_helmet_enable_switch"
    AI_ALARM_INTRUSION_SEL = "#ai_alarm_intrusion_enable_switch"
    RUIMING_MODE_SEL = "#ruiming_selectMode"           # 锐明联动模式
    RUIMING_INTERVAL_SEL = "#ruiming_selectInterval"
    RUIMING_MAX_CAPTURE_SEL = "#ruiming_maxSingleCaptureTime"
    RUIMING_TIMES_SEL = "#ruiming_selectTimes"
    AI_JT808_LINKAGE_SEL = "#Linkage_mode_jt808_enable"   # JT808 联动开关
    AI_TRACK_SWITCH_SEL = "#ai_others_trace_switch"       # 目标跟踪开关
    AI_TRACK_FTP_UPLOAD_SEL = "#Upload_tracking_images_to_FTP_switch"
    AI_TRACK_PRESET_SEL = "#ai_Preset_point_val"           # 跟踪预置点
    AI_GUARD_LINKAGE_SEL = "#Linkage_guard_switch"        # 联动看守位
    AI_MAX_TRACK_TIME_SEL = "#ai_max_tracking_time_val"   # 最大跟踪时间
    AI_REFRESH_SEL = "#ai_refresh"
    AI_SAVE_SEL = "#ai_save"
    AI_YTL_ENABLE_SEL = "#ai_enable_ytl_switch"           # 亿通联智能分析开关
    AI_YTL_IMPOWER_SEL = "#ai_impower_ytl_switch"
    AI_YTL_OSD_SEL = "#ai_osd_enable_ytl_switch"
    AI_YTL_FRAME_SEL = "#ai_frame_enable_ytl_switch"
    AI_YTL_HELMET_SEL = "#Safety_Helmet_Hat_detect_ytl"     # 安全帽
    AI_YTL_REFLECT_SEL = "#reflect_cloth_detect_ytl"        # 反光衣
    AI_YTL_REFRESH_SEL = "#ai_refresh_ytl"
    AI_YTL_SAVE_SEL = "#ai_save_ytl"
    FIRE_AUDIO_SEL = "#Fire_detection_audio_primary"    # 火点侦测 音频联动
    FIRE_SHOW_SEL = "#Fire_detection_show_primary"       # 框显
    FIRE_TRACK_SEL = "#Fire_detection_track_primary"     # 跟踪
    FIRE_RANGE_SEL = "#Fire_detection_range_input"       # 范围
    FIRE_NUM_SEL = "#Fire_detection_num_input"          # 火点数
    FIRE_SAVE_SEL = "#Fire_detection_save"

    # ---- 移动侦测 ----
    def set_motion(self, on: bool, gap_time: str = "",
                   sensitivity: float | None = None) -> None:
        """设置移动侦测：开关/间隙时间/灵敏度并保存。"""
        with self.action_mark(f"alarm.set_motion:{on}"):
            self.toggle_fields({self.MOTION_ENABLE_SEL: on})
            if gap_time:
                self.fill(self.MOTION_GAP_TIME_SEL, gap_time)
            if sensitivity is not None:
                self.drag_slider(self.MOTION_SENSIBILITY_SLIDER_SEL, sensitivity)
            self.click(self.MOTION_TIME_SAVE_SEL)

    def motion_clear_all(self) -> None:
        """清除全部侦测区域。"""
        with self.action_mark("alarm.motion_clear_all"):
            self.click(self.MOTION_CLEAR_ALL_SEL)

    # ---- 温度报警 ----
    def set_temp_alarm(self, on: bool, interval: str, alarm_value: str,
                       emissivity: str = "") -> None:
        """设置温度报警并保存。"""
        with self.action_mark(f"alarm.set_temp:{alarm_value}"):
            self.toggle_fields({self.TEMP_ENABLE_SEL: on})
            self.fill_fields({self.TEMP_INTERVAL_SEL: interval,
                              self.TEMP_ALARM_VALUE_SEL: alarm_value})
            if emissivity:
                self.fill(self.TEMP_EMISSIVITY_SEL, emissivity)
            self.click(self.TEMP_SAVE_SEL)

    def set_temp_area(self, index: int, on: bool, value: str) -> None:
        """设置测温区域 N（1-4）的开关与温度并保存。"""
        with self.action_mark(f"alarm.set_temp_area{index}:{value}"):
            self.toggle_fields({f"#Regional_setting_var{index}_primary": on})
            self.fill(f"#Alarm_Temp_set_val{index}", value)
            self.click(f"#Alarm_Temp_save_val{index}")

    # ---- 遮挡报警 ----
    def set_keepout(self, on: bool, sensitive: str, gap_time: str) -> None:
        """设置遮挡报警并保存。"""
        with self.action_mark(f"alarm.set_keepout:{on}"):
            self.toggle_fields({self.KEEPOUT_ENABLE_SEL: on})
            self.fill_fields({self.KEEPOUT_SENSITIVE_SEL: sensitive,
                              self.KEEPOUT_GAP_TIME_SEL: gap_time})
            self.click(self.KEEPOUT_SAVE_SEL)

    # ---- 报警输入 ----
    def set_alarm_input(self, on: bool, name: str, gap_time: str) -> None:
        """设置报警输入并保存。"""
        with self.action_mark(f"alarm.set_alarm_input:{name}"):
            self.toggle_fields({self.ALARM_INPUT_ENABLE_SEL: on})
            self.fill_fields({self.ALARM_INPUT_NAME_SEL: name,
                              self.ALARM_INPUT_GAP_TIME_SEL: gap_time})
            self.click(self.INPUT_WAY_SAVE_SEL)

    # ---- 甲烷 ----
    def set_ch4(self, on: bool, low: str, high: str, laser: bool = False) -> None:
        """设置甲烷浓度报警并保存。"""
        with self.action_mark(f"alarm.set_ch4:{low}~{high}"):
            self.toggle_fields({self.CH4_ENABLE_SEL: on,
                                self.CH4_LASER_ENABLE_SEL: laser})
            self.fill_fields({self.CH4_LOW_SEL: low, self.CH4_HIGH_SEL: high})
            self.click(self.CH4_SAVE_SEL)

    # ---- 全屏测温 ----
    def set_screen_temp(self, on: bool, low: str, high: str) -> None:
        """设置全屏测温报警并保存。"""
        with self.action_mark(f"alarm.set_screen_temp:{low}~{high}"):
            self.toggle_fields({self.SCREEN_TEMP_ENABLE_SEL: on})
            self.fill_fields({self.SCREEN_TEMP_LOW_SEL: low,
                              self.SCREEN_TEMP_HIGH_SEL: high})
            self.click(self.SCREEN_TEMP_SAVE_SEL)

    # ---- 气体 ----
    def set_gas(self, on: bool, ch4_low: str, ch4_high: str,
               co_low: str = "", co_high: str = "") -> None:
        """设置气体浓度报警并保存。"""
        fields = {self.GAS_CH4_LOW_SEL: ch4_low, self.GAS_CH4_HIGH_SEL: ch4_high}
        if co_low:
            fields[self.GAS_CO_LOW_SEL] = co_low
        if co_high:
            fields[self.GAS_CO_HIGH_SEL] = co_high
        with self.action_mark(f"alarm.set_gas:{ch4_low}~{ch4_high}"):
            self.toggle_fields({self.GAS_ENABLE_SEL: on})
            self.fill_fields(fields)
            self.click(self.GAS_SAVE_SEL)

    def export_gas(self, start: str, end: str) -> None:
        """按时间范围导出气体数据。"""
        with self.action_mark(f"alarm.export_gas:{start}~{end}"):
            self.fill(self.GAS_EXPORT_START_SEL, start)
            self.fill(self.GAS_EXPORT_END_SEL, end)
            self.click(self.GAS_EXPORT_SEL)

    # ---- 报警输出 ----
    def set_alarm_output(self, on: bool, name: str, mode: str) -> None:
        """设置报警输出并保存。"""
        with self.action_mark(f"alarm.set_output:{name}"):
            self.toggle_fields({self.ALARM_OUTPUT_ENABLE_SEL: on})
            self.fill(self.ALARM_OUTPUT_NAME_SEL, name)
            self.select_option(self.ALARM_OUTPUT_MODE_SEL, mode)
            self.click(self.OUTPUT_SAVE_SEL)

    # ---- 声光报警 ----
    def set_light_sound(self, light: bool, frequency: str,
                        light_intensity: float | None = None,
                        voice: bool = False) -> None:
        """设置声光报警并保存。"""
        with self.action_mark(f"alarm.set_light_sound:light={light}"):
            self.toggle_fields({self.LIGHT_ENABLE_SEL: light,
                                self.LIGHT_SOUND_VOICE_ENABLE_SEL: voice})
            self.select_option(self.LIGHT_FREQUENCY_SEL, frequency)
            if light_intensity is not None:
                self.drag_slider(self.LIGHT_INTENSITY_SLIDER_SEL, light_intensity)
            self.click(self.LIGHT_SOUND_SAVE_SEL)

    # ---- 声音报警 ----
    def set_sound(self, on: bool, delay: str = "",
                  intensity: float | None = None) -> None:
        """设置声音报警并保存。"""
        with self.action_mark(f"alarm.set_sound:{on}"):
            self.toggle_fields({self.SOUND_ENABLE_SEL: on})
            if delay:
                self.fill(self.SOUND_DELAY_SEL, delay)
            if intensity is not None:
                self.drag_slider(self.SOUND_INTENSITY_SLIDER_SEL, intensity)
            self.click(self.SOUND_SAVE_SEL)

    def upload_sound_file(self) -> None:
        """上传音频文件（点击上传，文件路径由调用方 set_input_files 处理）。"""
        with self.action_mark("alarm.upload_sound_file"):
            self.click(self.SOUND_UPLOAD_SEL)

    def delete_sound_file(self) -> None:
        """删除已上传音频文件。"""
        with self.action_mark("alarm.delete_sound_file"):
            self.click(self.SOUND_DELETE_SEL)

    # ---- 异常报警 ----
    def set_abnormal(self, abnormal_type: str) -> None:
        """设置异常报警类型并保存。"""
        with self.action_mark(f"alarm.set_abnormal:{abnormal_type}"):
            self.select_option(self.ABNORMAL_TYPE_SEL, abnormal_type)
            self.click(self.ABNORMAL_SAVE_SEL)

    # ---- 报警服务器 ----
    def server_ai_add(self) -> None:
        """报警服务器-添加。"""
        with self.action_mark("alarm.server_ai_add"):
            self.click(self.SERVER_AI_ADD_SEL)

    def server_ai_delete(self) -> None:
        """报警服务器-删除。"""
        with self.action_mark("alarm.server_ai_delete"):
            self.click(self.SERVER_AI_DEL_SEL)

    def server_ai_save(self) -> None:
        """报警服务器-保存。"""
        with self.action_mark("alarm.server_ai_save"):
            self.click(self.SERVER_AI_SAVE_SEL)

    # ---- 智能报警 ----
    def set_ai_enable(self, on: bool) -> None:
        """智能分析总开关并保存。"""
        with self.action_mark(f"alarm.set_ai_enable:{on}"):
            self.toggle_fields({self.AI_ENABLE_SEL: on})
            self.click(self.AI_SAVE_SEL)

    def set_ai_algorithm(self, algorithm: str) -> None:
        """选择智能算法并保存。"""
        with self.action_mark(f"alarm.set_ai_algorithm:{algorithm}"):
            self.select_option(self.AI_ALGORITHM_SEL, algorithm)
            self.click(self.AI_SAVE_SEL)

    def toggle_ai_detect(self, face: bool | None = None, helmet: bool | None = None,
                         car: bool | None = None, snap: bool | None = None) -> None:
        """批量切换检测项（人脸/安全帽/机动车/抓拍）。"""
        fields = {self.AI_FACE_DETECT_SEL: face, self.AI_HELMET_SEL: helmet,
                  self.AI_CAR_MOTOR_SEL: car, self.AI_SNAP_ENABLE_SEL: snap}
        fields = {sel: val for sel, val in fields.items() if val is not None}
        with self.action_mark("alarm.toggle_ai_detect"):
            self.toggle_fields(fields)
            self.click(self.AI_SAVE_SEL)

    def set_ai_intrusion(self, on: bool, area: str, time: str,
                         sensitivity: str) -> None:
        """设置区域入侵并保存。"""
        with self.action_mark(f"alarm.set_ai_intrusion:{area}"):
            self.toggle_fields({self.INTRUSION_ENABLE_SEL: on})
            self.select_option(self.INTRUSION_AREA_SEL, area)
            self.fill_fields({self.INTRUSION_TIME_SEL: time,
                              self.INTRUSION_SENSITIVITY_SEL: sensitivity})
            self.click(self.INTRUSION_SAVE_SEL)

    def set_ai_cross_border(self, on: bool, area: str, direction: str,
                            sensitivity: str) -> None:
        """设置越界检测并保存。"""
        with self.action_mark(f"alarm.set_cross_border:{area},{direction}"):
            self.toggle_fields({self.CROSS_BORDER_ENABLE_SEL: on})
            self.select_option(self.CROSS_BORDER_AREA_SEL, area)
            self.select_option(self.CROSS_BORDER_DIRECTION_SEL, direction)
            self.fill(self.CROSS_BORDER_SENSITIVITY_SEL, sensitivity)
            self.click(self.CROSS_BORDER_SAVE_SEL)

    def refresh_ai(self) -> None:
        """刷新智能报警配置。"""
        with self.action_mark("alarm.refresh_ai"):
            self.click(self.AI_REFRESH_SEL)

    def save_ai(self) -> None:
        """保存智能报警配置。"""
        with self.action_mark("alarm.save_ai"):
            self.click(self.AI_SAVE_SEL)

    def set_fire_detection(self, on: bool, range_value: str = "",
                           num: str = "", track: bool = False) -> None:
        """设置火点侦测并保存。"""
        with self.action_mark(f"alarm.set_fire:{on}"):
            self.toggle_fields({self.FIRE_SHOW_SEL: on, self.FIRE_TRACK_SEL: track})
            if range_value:
                self.fill(self.FIRE_RANGE_SEL, range_value)
            if num:
                self.fill(self.FIRE_NUM_SEL, num)
            self.click(self.FIRE_SAVE_SEL)
