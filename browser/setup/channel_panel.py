# -*- coding: utf-8 -*-
"""通道设置面板组件：编码/图像/隐私遮挡/OSD/定位系统/音频/激光测距/ROI。

对应侧栏“通道设置”各二级面板；经 SetupPage.open_panel("channel", xxx) 打开。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class ChannelPanel(BaseComponent, FormOpsMixin):
    """通道设置：编码设置 / 图像设置 / 隐私遮挡 / OSD / 定位系统 / 音频 / 激光测距 / ROI。"""

    # ================= 编码设置（#codeContent_id，4 路码流）=================
    CODE_BOX_SEL = "#codeContent_id"
    STREAM1_FORMAT_SEL = "#Encodingformat_select"      # 编码格式（H264/H265）
    STREAM1_CHIP_SEL = "#Chipenable_id"                  # 芯片使能
    STREAM1_FRAMERATE_SEL = "#FrameRate_id"              # 帧率
    STREAM1_SMOOTH_SEL = "#BitrateSmooth_id"             # 码率平滑
    STREAM1_RESOLUTION_SEL = "#videoSize_id"             # 分辨率
    STREAM1_TYPE_SEL = "#Channel_Streamtype_id"          # 码流类型（主/子）
    STREAM1_QUALITY_SEL = "#Channel_codeQualitySelect_id"  # 画质
    STREAM1_BITRATE_SEL = "#Highestbitrate_id"           # 最高码率
    STREAM1_KEY_INTERVAL_SEL = "#KeyInterva_id"          # 关键帧间隔
    STREAM2_FORMAT_SEL = "#Encodingformat_select2"
    STREAM2_CHIP_SEL = "#Chipenable2_id"
    STREAM2_FRAMERATE_SEL = "#FrameRate2_id"
    STREAM2_SMOOTH_SEL = "#BitrateSmooth2_id"
    STREAM2_RESOLUTION_SEL = "#videoSize2_id"
    STREAM2_MODE_SEL = "#streamMode2_id"                # 码流模式
    STREAM2_QUALITY_SEL = "#codeQualitySelect2_id"
    STREAM2_BITRATE_SEL = "#Highestbitrate2_id"
    STREAM2_KEY_INTERVAL_SEL = "#KeyInterva2_id"
    STREAM3_FORMAT_SEL = "#Encodingformat_select3"
    STREAM3_CHIP_SEL = "#Chipenable3_id"
    STREAM3_FRAMERATE_SEL = "#FrameRate3_id"
    STREAM3_RESOLUTION_SEL = "#videoSize3_id"
    STREAM3_MODE_SEL = "#streamMode3_id"
    STREAM3_QUALITY_SEL = "#codeQualitySelect3_id"
    STREAM3_BITRATE_SEL = "#Highestbitrate3_id"
    STREAM3_KEY_INTERVAL_SEL = "#KeyInterva3_id"
    STREAM4_FORMAT_SEL = "#Encodingformat_select4"
    STREAM4_FRAMERATE_SEL = "#FrameRate4_id"
    STREAM4_RESOLUTION_SEL = "#videoSize4_id"
    STREAM4_MODE_SEL = "#streamMode4_id"
    STREAM4_QUALITY_SEL = "#codeQualitySelect4_id"
    STREAM4_BITRATE_SEL = "#Highestbitrate4_id"
    STREAM4_KEY_INTERVAL_SEL = "#KeyInterva4_id"
    CODE_SAVE_SEL = "#code_save"

    # ================= 图像设置（#PictureContent_id）=================
    PICTURE_BOX_SEL = "#PictureContent_id"
    PIC_OCX_SEL = "#pic_ocx"                       # 图像预览画面
    PICTURE_MODE_SEL = "#Picture_select_mode"      # 图片模式
    PICTURE_TYPE_SEL = "#Picture_select_type"      # 图片类型
    SCENE1_SWITCH_SEL = "#Scenes1_switch"          # 场景1 开关
    SCENE1_START_SEL = "#start_Scenes_time1"       # 场景1 起始时间
    SCENE1_START_H_SEL = "#datepicker_start1_h"
    SCENE1_START_M_SEL = "#datepicker_start1_m"
    SCENE1_START_S_SEL = "#datepicker_start1_s"
    SCENE1_END_SEL = "#end_Scenes_time1"
    SCENE1_END_H_SEL = "#datepicker_end1_h"
    SCENE1_END_M_SEL = "#datepicker_end1_m"
    SCENE1_END_S_SEL = "#datepicker_end1_s"
    SCENE1_MODE_SEL = "#Scenes_select1"            # 场景1 模式
    SCENE2_SWITCH_SEL = "#Scenes2_switch"
    SCENE2_START_SEL = "#start_Scenes_time2"
    SCENE2_END_SEL = "#end_Scenes_time2"
    SCENE2_MODE_SEL = "#Scenes_select2"
    SCENE3_SWITCH_SEL = "#Scenes3_switch"
    SCENE3_START_SEL = "#start_Scenes_time3"
    SCENE3_END_SEL = "#end_Scenes_time3"
    SCENE3_MODE_SEL = "#Scenes_select3"
    SCENE4_SWITCH_SEL = "#Scenes4_switch"
    SCENE4_START_SEL = "#start_Scenes_time4"
    SCENE4_END_SEL = "#end_Scenes_time4"
    SCENE4_MODE_SEL = "#Scenes_select4"
    BRIGHTNESS_SLIDER_SEL = "#Bright_id"           # 亮度滑条容器
    BRIGHTNESS_INPUT_SEL = "#bright_range"
    CONTRAST_SLIDER_SEL = "#Contrast_id"
    CONTRAST_INPUT_SEL = "#Contrast_range"
    SATURATION_SLIDER_SEL = "#Saturation_id"
    SATURATION_INPUT_SEL = "#Saturat_range"
    HUE_SLIDER_SEL = "#Hue_id"
    HUE_INPUT_SEL = "#Hue_range"
    SHARPNESS_SLIDER_SEL = "#Sharpness_id"
    SHARPNESS_INPUT_SEL = "#Sharp_range"
    WHITE_BALANCE_SEL = "#Channel_white_balance_select"   # 白平衡模式
    WB_R_SLIDER_SEL = "#Channel_white_balance_r_id"        # 白平衡R
    WB_R_INPUT_SEL = "#white_balance_r_range"
    WB_B_SLIDER_SEL = "#Channel_white_balance_b_id"        # 白平衡B
    WB_B_INPUT_SEL = "#white_balance_b_range"
    EXPOSURE_MODE_SEL = "#Exposure_mode_select"   # 曝光模式
    APERTURE_SEL = "#Aperture_type"                # 光圈类型
    SENSITIVITY_SLIDER_SEL = "#Sensitivity_id"    # 灵敏度
    SENSITIVITY_INPUT_SEL = "#Iris_range"
    SHUTTER_TIME_SEL = "#baoTimeSelect"           # 快门时间
    GAIN_SEL = "#Gain_type"                        # 增益
    GC_SLIDER_SEL = "#gc_id"                       # gamma 校正
    GC_INPUT_SEL = "#GC_range"
    DAY_NIGHT_CHANGE_SEL = "#Channel_dayNight_Change"     # 日夜切换模式
    DAY_NIGHT_MODE_SEL = "#Channel_dayNightSelect"        # 日夜模式
    SHIFT_SEL = "#shiftSelect"                              # 切换方式
    DAY_TIME_SEL = "#dayTime_Select"                         # 白天时间
    DAY_MINUTE_SEL = "#dayfen_Select"
    NIGHT_TIME_SEL = "#nightTime_Select"                     # 夜间时间
    NIGHT_MINUTE_SEL = "#nightfen_Select"
    BRIGHTNESS_LEVEL_SEL = "#Channel_guangmingSelect"       # 照度等级
    LIGHT_SENSITIVITY_SEL = "#Channel_Sensitivity_Select"   # 灵敏度档位
    DAY_THRESHOLD_SLIDER_SEL = "#DayThreshold_id"           # 白天阈值
    DAY_THRESHOLD_INPUT_SEL = "#DayThreshold_range"
    NIGHT_THRESHOLD_SLIDER_SEL = "#NightThreshold_id"       # 夜间阈值
    NIGHT_THRESHOLD_INPUT_SEL = "#NightThreshold_range"
    PHOTO_SENSITIVITY_INPUT_SEL = "#Photosensitivity_Val"   # 感光度
    FAR_RED_LIGHT_SLIDER_SEL = "#FarRedLight_id"            # 远红光
    FAR_RED_LIGHT_INPUT_SEL = "#FarRedLight_range"
    NEAR_RED_LIGHT_SLIDER_SEL = "#NearRedLight_id"          # 近红光
    NEAR_RED_LIGHT_INPUT_SEL = "#NearRedLight_range"
    WHITE_LIGHT_LEVEL_SLIDER_SEL = "#WhiteLight_id"         # 白光灯
    WHITE_LIGHT_LEVEL_INPUT_SEL = "#WhiteLight_range"
    COLOR_TIME_FROM_SEL = "#ColorTimeTime_Select"           # 彩色时间起
    COLOR_MINUTE_FROM_SEL = "#ColorTimefen_Select"
    COLOR_TIME_TO_SEL = "#ColorTimeTime_Select2"            # 彩色时间止
    COLOR_MINUTE_TO_SEL = "#ColorTimefen_Select2"
    IRIS_LEVEL_SEL = "#Channel_maxSelect"                   # 光圈档位上限
    FILL_LIGHT_MODE_SEL = "#FillLightMode_Change"           # 补光灯模式
    INFRARED_LAMP_ON_SEL = "#infraredLampOn_primary"        # 红外灯开关
    INFRARED_LAMP_SLIDER_SEL = "#infraredLamp_id"
    INFRARED_LAMP_INPUT_SEL = "#infraredLamp_range"
    WHITE_LIGHT_ON_SEL = "#whiteLightOn_primary"            # 白光灯开关
    WHITE_LIGHT_SLIDER_SEL = "#whiteLight_id"
    WHITE_LIGHT_INPUT_SEL = "#whiteLightOn_range"
    WDR_ENABLE_SEL = "#widthDic_primary"                    # 宽动态开关
    WDR_LEVEL_SLIDER_SEL = "#WDLevel_id"                     # 宽动态等级
    WDR_LEVEL_INPUT_SEL = "#WD_range"
    SCENE_SPECIAL_SEL = "#Channel_senceSelect"               # 场景模式
    SCENE_SPECIAL2_SEL = "#Channel_senceSelect2"
    DE_NOISE_ENABLE_SEL = "#decvoice_primary"                # 降噪开关
    DE_NOISE_SLIDER_SEL = "#Denoise_id"
    DE_NOISE_INPUT_SEL = "#Deno_range"
    DDE_ENABLE_SEL = "#Channel_EnableDiSelect"               # 数字降噪
    ANTI_SHAKE_SLIDER_SEL = "#Anti_shakeStrength_id"         # 防抖强度
    ANTI_SHAKE_INPUT_SEL = "#Anti_shake"
    ANTI_SHAKE_ALGO_SEL = "#Anti_shake_algorithm"            # 防抖算法
    ANTI_MOTION_LEVEL_SEL = "#EnableMotionLevelSelect"       # 抗运动模糊
    SHADING_SEL = "#EnableShadingSelect"                     # 畸变校正
    DEFOG_ENABLE_SEL = "#moveWU_primary"                     # 防雾开关
    DEFOG_SLIDER_SEL = "#AntifogStrength_id"
    DEFOG_INPUT_SEL = "#fog_range"
    BLC_ENABLE_SEL = "#BLC_primary"                          # 强光抑制开关
    HLC_ENABLE_SEL = "#HLC_switch"                           # 逆光补偿开关
    FOCUS_MODE_SEL = "#focusmode_select"                     # 聚焦模式
    FOCUS_MIN_DISTANCE_SEL = "#focus_min_distance"           # 最小聚焦距离
    DIGITAL_ZOOM_SEL = "#digital_zoom"                        # 数字变焦开关
    AREA_FOCUS_WEIGHT_SEL = "#Area_focus_weight_input"       # 区域聚焦权重
    AREA_EXPOSURE_WEIGHT_SEL = "#Area_exposure_weight_input"  # 区域曝光权重
    AREA_TARGET_VALUE_SEL = "#Area_targetValue_input"         # 目标值
    DIGITAL_ZOOM_LIMIT_SEL = "#digital_zoom_limt"            # 数字变焦上限
    AI_ENHANCE_SEL = "#Channel_AI_enhancement_select"        # AI 增强
    PICTURE_DEFAULT_BTN_SEL = "#default_save"                # 默认按钮
    PICTURE_SAVE_BTN_SEL = "#img_save"                       # 保存按钮
    PICTURE_REFRESH_BTN_SEL = "#reflash_img_save"            # 刷新按钮

    # ================= 隐私遮挡（#yisiContent_id）=================
    MASK_BOX_SEL = "#yisiContent_id"
    MASK_ENABLE_SEL = "#yinsi_primary"                  # 启用开关
    MASK_MINI_PTZ_SEL = "#PTZCtrlLayer_yinsi"           # 迷你云台（方向按钮按 class 定位）
    MASK_SLIDER_SEL = "#yinsi_horizontal_slider"        # 遮挡框位置滑条
    MASK_W_ADD_SEL = "#yinsi_w_add"                     # 宽度+
    MASK_W_DEL_SEL = "#yinsi_w_del"                     # 宽度-
    MASK_H_ADD_SEL = "#yinsi_h_add"                     # 高度+
    MASK_H_DEL_SEL = "#yinsi_h_del"                     # 高度-
    MASK_AREA_SWITCH_SEL = "#yinsi_enable_switch"       # 区域开关
    MASK_CLEAR_ALL_SEL = "#Privacy_clear_all"           # 清除全部
    MASK_SAVE_SEL = "#mask_save"                        # 保存

    # ================= OSD 设置（#OSDContent_id）=================
    OSD_BOX_SEL = "#OSDContent_id"
    OSD_STREAM_TYPE_SEL = "#Channel_OSD_stream_type_switch"   # 码流类型
    OSD_TIME_X_SEL = "#TimeTopLeftX"                     # 时间叠加 X
    OSD_TIME_Y_SEL = "#TimeTopLeftY"
    OSD_TIME_SWITCH_SEL = "#showTime_primary"            # 时间开关
    OSD_GAS_X_SEL = "#gasTopLeftX"                       # 气体 OSD X
    OSD_GAS_Y_SEL = "#gasTopLeftY"
    OSD_GAS_SWITCH_SEL = "#showGasOSD_primary"
    OSD_ZOOM_X_SEL = "#ZoomTopLeftX"                     # 变倍 OSD X
    OSD_ZOOM_Y_SEL = "#ZoomTopLeftY"
    OSD_ZOOM_SWITCH_SEL = "#showZoom_primary"
    OSD_NAME_X_SEL = "#ShowNameTopLeftX"                 # 通道名称 X
    OSD_NAME_Y_SEL = "#ShowNameTopLeftY"
    OSD_NAME_SWITCH_SEL = "#ChanlName_primary"
    OSD_NAME_INPUT_SEL = "#ChanName_input"
    OSD_STATUS_X_SEL = "#staus_osd_x_id"                 # 状态图标 X
    OSD_STATUS_Y_SEL = "#staus_osd_y_id"
    OSD_STATUS_SWITCH_SEL = "#staus_osd_switch"
    OSD_MOBILE_SWITCH_SEL = "#ShowSituationMobile_primary"   # 4G 图标
    OSD_WIFI_SWITCH_SEL = "#ShowSituationWifi_primary"        # WiFi 图标
    OSD_BATTERY_SWITCH_SEL = "#ShowSituationBattery_primary"  # 电池图标
    OSD_GB_SWITCH_SEL = "#ShowSituationGB_primary"            # 国标图标
    OSD_GPS_SWITCH_SEL = "#ShowSituationGPS_primary"          # GPS 图标
    OSD_GPS_X_SEL = "#gps_osd_x_id"                      # GPS OSD X（与 GPS 面板重名，按容器区分）
    OSD_GPS_Y_SEL = "#gps_osd_y_id"
    OSD_GPS_SWITCH_OSD_SEL = "#OSDContent_id #gps_osd_switch"
    OSD_SMA_LNG_X_SEL = "#SMA_GpsLng_x_id"               # SMA 经度 X
    OSD_SMA_LNG_Y_SEL = "#SMA_GpsLng_y_id"
    OSD_SMA_LNG_SWITCH_SEL = "#SMA_GpsLng_switch"
    OSD_SMA_LAT_X_SEL = "#SMA_GpsLat_x_id"
    OSD_SMA_LAT_Y_SEL = "#SMA_GpsLat_y_id"
    OSD_SMA_LAT_SWITCH_SEL = "#SMA_GpsLat_switch"
    OSD_SMA_BATTERY_X_SEL = "#SMA_Battery_x_id"
    OSD_SMA_BATTERY_Y_SEL = "#SMA_Battery_y_id"
    OSD_SMA_BATTERY_SWITCH_SEL = "#SMA_Battery_switch"
    OSD_BORDER_COLOR_SEL = "#OSD_OutlineColor_input"    # 边框颜色
    OSD_CUSTOM1_X_SEL = "#LeftX0"                         # 自定义文字1 X
    OSD_CUSTOM1_Y_SEL = "#LeftY0"
    OSD_CUSTOM1_SWITCH_SEL = "#Name1_primary"
    OSD_CUSTOM1_INPUT_SEL = "#myName_input1"
    OSD_CUSTOM2_X_SEL = "#LeftX1"                        # 自定义文字2 X
    OSD_CUSTOM2_Y_SEL = "#LeftY1"
    OSD_CUSTOM2_SWITCH_SEL = "#Name2_primary"
    OSD_CUSTOM2_INPUT_SEL = "#myName_input2"
    OSD_ALPHA_SWITCH_SEL = "#OSD_alpha_primary"          # 透明度开关
    OSD_ALPHA_SLIDER_SEL = "#OSD_alpha_slider"
    OSD_TAIL_LINE_X_SEL = "#alarmX"                      # 尾线报警 X
    OSD_TAIL_LINE_Y_SEL = "#alarmY"
    OSD_TAIL_LINE_SWITCH_SEL = "#tail_line_alarm_primary"
    OSD_TAIL_LINE_INPUT1_SEL = "#tail_line_alarm_input1"
    OSD_TAIL_LINE_INPUT2_SEL = "#tail_line_alarm_input2"
    OSD_TAIL_LINE_INPUT3_SEL = "#tail_line_alarm_input3"
    OSD_TAIL_LINE_INPUT4_SEL = "#tail_line_alarm_input4"
    OSD_POS_RANGING_X_SEL = "#pos_rangingX"              # 定位测距 X
    OSD_POS_RANGING_Y_SEL = "#pos_rangingY"
    OSD_POS_RANGING_SWITCH_SEL = "#pos_ranging_primary"
    OSD_CROSSHAIR_SWITCH_SEL = "#crosshair_contrl_primary"   # 十字线开关
    OSD_CROSSHAIR_STYLE_SEL = "#crosshair_contrl_style_val"
    OSD_CROSSHAIR_SIZE_SEL = "#crosshair_contrl_size_val"
    OSD_CROSSHAIR_COLOR_SEL = "#crosshair_contrl_color_val"
    OSD_CH4_SWITCH_SEL = "#OSD_CH4_primary"             # CH4 浓度显示
    OSD_SAVE_SEL = "#osd_save"

    # ================= 定位系统/GPS（#right_GPSContent_id）=================
    GPS_BOX_SEL = "#right_GPSContent_id"
    GPS_SWITCH_SEL = "#gps_switch"                        # GPS 开关
    GPS_TARGETING_SEL = "#gps_targeting_id"                # 定位方式
    GPS_MODULE_STATUS_SEL = "#gps_module_status_id"        # 模块状态（只读）
    GPS_STRENGTH_SEL = "#gps_strength_id"                # 信号强度（只读）
    GPS_DIS_MODE_SEL = "#dis_mode_id"                     # 显示模式
    GPS_INFO_SEL = "#gps_targeting_info_id"               # 定位信息（只读）
    GPS_ALTITUDE_SEL = "#altitude_id"                     # 海拔
    GPS_COORDINATE_SEL = "#gps_Coordinate_System_id"      # 坐标系
    GPS_SERVER_ADDR_SEL = "#gps_serverAddress_id"         # 差分服务器地址
    GPS_USER_SEL = "#GPS_userName_id"
    GPS_PWD_SEL = "#gps_pwd_id"
    GPS_OSD_X_SEL = "#right_GPSContent_id #gps_osd_x_id"  # GPS OSD X（重名，按容器区分）
    GPS_OSD_Y_SEL = "#right_GPSContent_id #gps_osd_y_id"
    GPS_OSD_SWITCH_SEL = "#right_GPSContent_id #gps_osd_switch"
    GPS_REFRESH_SEL = "#gps_refresh"
    GPS_SAVE_SEL = "#gps_save"

    # ================= 音频设置（#audio_content_id）=================
    AUDIO_BOX_SEL = "#audio_content_id"
    AUDIO_IN_VOLUME_SEL = "#in_volume"              # 输入音量滑条
    AUDIO_OUT_VOLUME_SEL = "#out_volume"           # 输出音量滑条
    AUDIO_ENABLE_SEL = "#Audio_primary"             # 启用开关
    AUDIO_FORMAT_SEL = "#AudioFormat_id"            # 音频格式
    AUDIO_SAVE_SEL = "#audio_save"

    # ================= 激光测距（#laser_ranging_content_id，默认隐藏）=================
    LASER_BOX_SEL = "#laser_ranging_content_id"
    LASER_FUNCTIONAL_SEL = "#functional_primary"     # 功能开关
    LASER_OSD_SWITCH_SEL = "#OSD_switch_primary"    # OSD 开关
    LASER_OSD_X_SEL = "#osd_x-axis_input"            # OSD X
    LASER_OSD_Y_SEL = "#osd_y-axis_input"           # OSD Y
    LASER_FONT_R_SEL = "#fontRColor_input"           # 字体 R
    LASER_FONT_G_SEL = "#fontGColor_input"
    LASER_FONT_B_SEL = "#fontBColor_input"
    LASER_FONT_ZOOM_SEL = "#fontZoom_input"          # 字体缩放
    LASER_RIGHT_SEL = "#dwRight_input"               # 右边距
    LASER_LEFT_SEL = "#dwLeft_input"                 # 左边距
    LASER_BOTTOM_SEL = "#dwButton_input"             # 下边距
    LASER_TOP_SEL = "#dwTop_input"                   # 上边距
    LASER_FREQUENCY_SEL = "#Set_frequency_select"    # 测距频次
    LASER_REVISE_DEL_SEL = "#del_Distance_revision_btn"   # 距离修正 <<
    LASER_REVISE_INPUT_SEL = "#Distance_revision_input"  # 距离修正值
    LASER_REVISE_ADD_SEL = "#add_Distance_revision_btn"   # 距离修正 >>
    LASER_SAVE_SEL = "#laserRange_save"

    # ================= ROI 设置（#ROIContent_id，默认隐藏）=================
    ROI_BOX_SEL = "#ROIContent_id"
    ROI_CLEAR_ALL_SEL = "#roi_Clear_all"    # 清除全部
    ROI_STREAM_TYPE_SEL = "#ROIStreamType_id"
    ROI_CODE_SEL = "#ROIcode_id"
    ROI_ENABLE_SEL = "#ROI_primary"
    ROI_NAME_SEL = "#ROIName_id"
    ROI_SAVE_SEL = "#roi_save"

    # ---- 编码设置 ----
    def set_stream1(self, fmt: str, resolution: str, framerate: str,
                    bitrate: str, quality: str | None = None) -> None:
        """设置主码流参数并保存。"""
        with self.action_mark(f"chan.set_stream1:{fmt},{resolution}"):
            selects = {self.STREAM1_FORMAT_SEL: fmt,
                       self.STREAM1_RESOLUTION_SEL: resolution}
            if quality is not None:
                selects[self.STREAM1_QUALITY_SEL] = quality
            self.select_fields(selects)
            self.fill_fields({self.STREAM1_FRAMERATE_SEL: framerate,
                              self.STREAM1_BITRATE_SEL: bitrate})
            self.click(self.CODE_SAVE_SEL)

    def set_stream2(self, fmt: str, resolution: str, framerate: str,
                    bitrate: str) -> None:
        """设置子码流参数并保存。"""
        with self.action_mark(f"chan.set_stream2:{fmt},{resolution}"):
            self.select_fields({self.STREAM2_FORMAT_SEL: fmt,
                                self.STREAM2_RESOLUTION_SEL: resolution})
            self.fill_fields({self.STREAM2_FRAMERATE_SEL: framerate,
                              self.STREAM2_BITRATE_SEL: bitrate})
            self.click(self.CODE_SAVE_SEL)

    def save_codec(self) -> None:
        """仅点击编码设置保存。"""
        with self.action_mark("chan.save_codec"):
            self.click(self.CODE_SAVE_SEL)

    # ---- 图像设置 ----
    def set_scene(self, index: int, on: bool, start: str, end: str, mode: str) -> None:
        """设置场景 N（1-4）的开关/起止时间/模式。"""
        with self.action_mark(f"chan.set_scene{index}:{mode}"):
            self.toggle_fields({f"#Scenes{index}_switch": on})
            self.fill(f"#start_Scenes_time{index}", start)
            self.fill(f"#end_Scenes_time{index}", end)
            self.select_option(f"#Scenes_select{index}", mode)

    def set_image_params(self, brightness: float | None = None,
                         contrast: float | None = None,
                         saturation: float | None = None) -> None:
        """按比例（0~1）拖动 亮度/对比度/饱和度 滑条。"""
        with self.action_mark("chan.set_image_params"):
            if brightness is not None:
                self.drag_slider(self.BRIGHTNESS_SLIDER_SEL, brightness)
            if contrast is not None:
                self.drag_slider(self.CONTRAST_SLIDER_SEL, contrast)
            if saturation is not None:
                self.drag_slider(self.SATURATION_SLIDER_SEL, saturation)

    def save_picture(self) -> None:
        """保存图像设置。"""
        with self.action_mark("chan.save_picture"):
            self.click(self.PICTURE_SAVE_BTN_SEL)

    def default_picture(self) -> None:
        """恢复图像默认设置。"""
        with self.action_mark("chan.default_picture"):
            self.click(self.PICTURE_DEFAULT_BTN_SEL)

    def refresh_picture(self) -> None:
        """刷新图像设置。"""
        with self.action_mark("chan.refresh_picture"):
            self.click(self.PICTURE_REFRESH_BTN_SEL)

    # ---- 隐私遮挡 ----
    def set_mask(self, on: bool = True) -> None:
        """启用/关闭隐私遮挡并保存（遮挡框宽高调整见 mask_w_add 等方法）。"""
        with self.action_mark(f"chan.set_mask:{on}"):
            self.toggle_fields({self.MASK_ENABLE_SEL: on})
            self.click(self.MASK_SAVE_SEL)

    def mask_w_add(self, times: int = 1) -> None:
        """遮挡框宽度增加（连点 times 次）。"""
        with self.action_mark(f"chan.mask_w_add:x{times}"):
            self.click(self.MASK_W_ADD_SEL, click_count=times)

    def mask_w_del(self, times: int = 1) -> None:
        """遮挡框宽度减小。"""
        with self.action_mark(f"chan.mask_w_del:x{times}"):
            self.click(self.MASK_W_DEL_SEL, click_count=times)

    def mask_h_add(self, times: int = 1) -> None:
        """遮挡框高度增加。"""
        with self.action_mark(f"chan.mask_h_add:x{times}"):
            self.click(self.MASK_H_ADD_SEL, click_count=times)

    def mask_h_del(self, times: int = 1) -> None:
        """遮挡框高度减小。"""
        with self.action_mark(f"chan.mask_h_del:x{times}"):
            self.click(self.MASK_H_DEL_SEL, click_count=times)

    def mask_clear_all(self) -> None:
        """清除全部遮挡区域。"""
        with self.action_mark("chan.mask_clear_all"):
            self.click(self.MASK_CLEAR_ALL_SEL)

    # ---- OSD ----
    def set_osd_time(self, on: bool, x: str, y: str) -> None:
        """设置时间叠加开关与位置。"""
        with self.action_mark(f"chan.set_osd_time:{on}"):
            self.toggle_fields({self.OSD_TIME_SWITCH_SEL: on})
            self.fill_fields({self.OSD_TIME_X_SEL: x, self.OSD_TIME_Y_SEL: y})

    def set_osd_name(self, on: bool, name: str, x: str, y: str) -> None:
        """设置通道名称叠加。"""
        with self.action_mark(f"chan.set_osd_name:{name}"):
            self.toggle_fields({self.OSD_NAME_SWITCH_SEL: on})
            self.fill(self.OSD_NAME_INPUT_SEL, name)
            self.fill_fields({self.OSD_NAME_X_SEL: x, self.OSD_NAME_Y_SEL: y})

    def toggle_osd_icons(self, mobile: bool | None = None, wifi: bool | None = None,
                         battery: bool | None = None, gps: bool | None = None) -> None:
        """批量切换状态图标（4G/WiFi/电池/GPS）显示。"""
        fields = {self.OSD_MOBILE_SWITCH_SEL: mobile, self.OSD_WIFI_SWITCH_SEL: wifi,
                  self.OSD_BATTERY_SWITCH_SEL: battery, self.OSD_GPS_SWITCH_SEL: gps}
        fields = {sel: val for sel, val in fields.items() if val is not None}
        with self.action_mark("chan.toggle_osd_icons"):
            self.toggle_fields(fields)

    def save_osd(self) -> None:
        """保存 OSD 设置。"""
        with self.action_mark("chan.save_osd"):
            self.click(self.OSD_SAVE_SEL)

    # ---- GPS ----
    def set_gps(self, on: bool = True, coordinate: str | None = None) -> None:
        """设置 GPS 开关与坐标系并保存。"""
        with self.action_mark(f"chan.set_gps:{on}"):
            self.toggle_fields({self.GPS_SWITCH_SEL: on})
            if coordinate is not None:
                self.select_option(self.GPS_COORDINATE_SEL, coordinate)
            self.click(self.GPS_SAVE_SEL)

    def refresh_gps(self) -> None:
        """刷新 GPS 状态。"""
        with self.action_mark("chan.refresh_gps"):
            self.click(self.GPS_REFRESH_SEL)

    def gps_strength(self) -> str:
        """读取 GPS 信号强度。"""
        return self.page.locator(self.GPS_STRENGTH_SEL).input_value()

    # ---- 音频 ----
    def set_audio(self, on: bool = True, fmt: str | None = None,
                  in_ratio: float | None = None,
                  out_ratio: float | None = None) -> None:
        """设置音频：开关/格式/输入输出音量并保存。"""
        with self.action_mark(f"chan.set_audio:{on}"):
            self.toggle_fields({self.AUDIO_ENABLE_SEL: on})
            if fmt is not None:
                self.select_option(self.AUDIO_FORMAT_SEL, fmt)
            if in_ratio is not None:
                self.drag_slider(self.AUDIO_IN_VOLUME_SEL, in_ratio)
            if out_ratio is not None:
                self.drag_slider(self.AUDIO_OUT_VOLUME_SEL, out_ratio)
            self.click(self.AUDIO_SAVE_SEL)

    # ---- 激光测距 ----
    def set_laser_ranging(self, on: bool = True, frequency: str | None = None) -> None:
        """设置激光测距开关与测距频次并保存。"""
        with self.action_mark(f"chan.set_laser_ranging:{on}"):
            self.toggle_fields({self.LASER_FUNCTIONAL_SEL: on})
            if frequency is not None:
                self.select_option(self.LASER_FREQUENCY_SEL, frequency)
            self.click(self.LASER_SAVE_SEL)

    def revise_distance(self, delta_clicks: int) -> None:
        """距离修正：正数点 >>（加），负数点 <<（减）。"""
        sel = (self.LASER_REVISE_ADD_SEL if delta_clicks > 0
               else self.LASER_REVISE_DEL_SEL)
        with self.action_mark(f"chan.revise_distance:{delta_clicks}"):
            self.click(sel, click_count=abs(delta_clicks))
            self.click(self.LASER_SAVE_SEL)

    # ---- ROI ----
    def set_roi(self, on: bool, stream_type: str, code: str, name: str) -> None:
        """设置 ROI 并保存。"""
        with self.action_mark(f"chan.set_roi:{on}"):
            self.toggle_fields({self.ROI_ENABLE_SEL: on})
            self.select_fields({self.ROI_STREAM_TYPE_SEL: stream_type,
                                self.ROI_CODE_SEL: code})
            self.fill(self.ROI_NAME_SEL, name)
            self.click(self.ROI_SAVE_SEL)

    def roi_clear_all(self) -> None:
        """清除全部 ROI 区域。"""
        with self.action_mark("chan.roi_clear_all"):
            self.click(self.ROI_CLEAR_ALL_SEL)
