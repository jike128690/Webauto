# -*- coding: utf-8 -*-
"""系统设置面板组件：基本/时间/系统维护/用户管理/安全/云台参数/日志导出/本地设置。

对应侧栏“系统设置”各二级面板；经 SetupPage.open_panel("system", xxx) 打开。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class SystemPanel(BaseComponent, FormOpsMixin):
    """系统设置：基本设置 / 时间设置 / 系统维护 / 用户管理 / 安全管理 / 云台参数 / 日志导出。"""

    # ================= 基本设置（#system_basic_setup_module）=================
    BASIC_BOX_SEL = "#system_basic_setup_module"
    BASIC_DEVICE_NAME_SEL = "#system_basic_DeviceName"     # 设备名（默认 IPCAM）
    BASIC_RECORD_LEN_SEL = "#system_basic_RecordLen"       # 单文件录像时长
    BASIC_OVERLAY_SWITCH_SEL = "#system_basic_primary"     # 叠加日期开关
    BASIC_VIDEO_STANDARD_SEL = "#system_basic_VideoStandard"   # 视频制式
    BASIC_DATE_FORMAT_SEL = "#system_basic_DateFormat"     # 日期格式
    BASIC_LANGUAGE_SEL = "#system_basic_Language"          # 界面语言
    BASIC_SAVE_SEL = "#basicway_save"

    # ================= 时间设置（#time_setup_module）=================
    TIME_BOX_SEL = "#time_setup_module"
    TIME_ZONE_SEL = "#time_setup_timezone"                 # 时区
    TIME_NTP_ENABLE_SEL = "#time_setup_primary"            # NTP 同步开关
    TIME_NTP_STATE_SEL = "#time_setup_ntpState"             # NTP 状态（只读）
    TIME_NTP_SERVER_SEL = "#time_setup_ntpserver"
    TIME_NTP_PORT_SEL = "#time_setup_ntpport"              # 默认 123
    TIME_NTP_INTERVAL_SEL = "#time_setup_interval"         # 同步间隔
    TIME_DAYLIGHT_ENABLE_SEL = "#time_DaylightEnable"      # 夏令时开关
    TIME_DAYLIGHT_START_SEL = "#datetimepicker9"           # 夏令时起始日期
    TIME_DAYLIGHT_START_H_SEL = "#Daylight_start_h"
    TIME_DAYLIGHT_START_M_SEL = "#Daylight_start_m"
    TIME_DAYLIGHT_START_S_SEL = "#Daylight_start_s"
    TIME_DAYLIGHT_END_SEL = "#datetimepicker10"            # 夏令时结束日期
    TIME_DAYLIGHT_END_H_SEL = "#Daylight_end_h"
    TIME_DAYLIGHT_END_M_SEL = "#Daylight_end_m"
    TIME_DAYLIGHT_END_S_SEL = "#Daylight_end_s"
    TIME_MANUAL_ENABLE_SEL = "#time_setup_manual"          # 手动校时开关
    TIME_MANUAL_DATE_SEL = "#datetimepicker8"              # 手动日期时间
    TIME_MANUAL_H_SEL = "#SysSetup_h"
    TIME_MANUAL_M_SEL = "#SysSetup_m"
    TIME_MANUAL_S_SEL = "#SysSetup_s"
    TIME_SYNC_PC_SEL = "#SynchronizeCk"                    # 与计算机时间同步
    TIME_SAVE_SEL = "#setup_save"
    TIME_REFRESH_SEL = "#setup_refresh"

    # ================= 系统维护（#system_maintenance_module）=================
    MAINTENANCE_BOX_SEL = "#system_maintenance_module"
    MAINTENANCE_ENABLE_SEL = "#system_maintenance_primary"   # 自动维护开关
    MAINTENANCE_WEEKDAY_SEL = "#system_maintenance_weekDay"   # 维护日
    MAINTENANCE_H_SEL = "#system_maintenance_h"               # 维护时刻 时
    MAINTENANCE_M_SEL = "#system_maintenance_m"
    MAINTENANCE_S_SEL = "#system_maintenance_s"
    MAINTENANCE_SAVE_SEL = "#system_save"
    UPGRADE_FILE_SEL = "#uploadBtn"                        # 固件文件选择
    UPGRADE_START_SEL = "#start_upgrade"                    # 升级按钮
    REBOOT_SERVER_SEL = "#rboot_server"                    # 重启服务
    CHECK_UPDATE_SEL = "#check_update_btn"                 # 检查更新
    FACTORY_RESET_SEL = "#default_birthday"                # 恢复出厂
    FACTORY_KEEP_ETH_SEL = "#DefaultSaveEthNetworkId"      # 保留网络配置
    FACTORY_KEEP_SMA_SEL = "#DefaultSaveSmaCfgId"          # 保留平台配置
    FACTORY_KEEP_VIDEO_SEL = "#DefaultSaveVideoCfgId"      # 保留视频配置
    FACTORY_KEEP_AUDIO_SEL = "#DefaultSaveAudioCfgId"      # 保留音频配置
    FACTORY_KEEP_MOBILE_SEL = "#DefaultSaveMobileNetworkId"  # 保留蜂窝配置
    FACTORY_KEEP_WIFI_SEL = "#DefaultSaveWifiNetworkId"    # 保留WiFi配置
    WIFI_CFG_FILE_SEL = "#wifi_configuration_parameters_fileArr"       # WiFi配置文件
    WIFI_CFG_IMPORT_SEL = "#Import_wifi_configuration_parameters"      # WiFi配置导入
    WIFI_CFG_EXPORT_SEL = "#export_wifi_configuration_parameters"      # WiFi配置导出
    AUTH_CFG_FILE_SEL = "#auth_configuration_parameters_fileArr"       # 授权配置文件
    AUTH_CFG_IMPORT_SEL = "#Import_auth_configuration_parameters"      # 授权配置导入
    FOCUSBOARD_FILE_SEL = "#uploadfocusboardBtn"           # 聚焦板文件
    FOCUSBOARD_UPGRADE_SEL = "#start_upgrade_focusboard"   # 聚焦板升级
    THERMAL_CHIP_TYPE_SEL = "#Thermal_chipType_select"     # 热成像芯片类型
    THERMAL_FILE_SEL = "#uploadThermalBtn"                 # 热成像文件
    THERMAL_UPGRADE_SEL = "#start_upgrade_Thermal"         # 热成像升级
    PACKET_CAPTURE_ETH_SEL = "#Packet_capture_eth_val"     # 抓包网卡
    PACKET_CAPTURE_IP1_SEL = "#Packet_capture_ip_val1"
    PACKET_CAPTURE_PORT1_SEL = "#Packet_capture_port_val1"
    PACKET_CAPTURE_IP2_SEL = "#Packet_capture_ip_val2"
    PACKET_CAPTURE_PORT2_SEL = "#Packet_capture_port_val2"
    PACKET_CAPTURE_TEXTAREA_SEL = "#Packet_capture_textarea"   # 抓包日志
    PACKET_CAPTURE_START_SEL = "#Packet_capture_save"      # 抓包按钮

    # ================= 用户管理（#user_manage_module）=================
    USER_BOX_SEL = "#user_manage_module"
    USER_DELETE_SEL = "#delete"      # 删除用户
    USER_MODIFY_SEL = "#modify"       # 修改用户
    USER_ADD_SEL = "#add"             # 添加用户
    # ---- 添加/修改弹窗（#dialog_add）----
    USER_DIALOG_SEL = "#dialog_add"
    ADD_USERNAME_SEL = "#add_UserName"
    ADD_GROUP_SEL = "#add_group_id"           # 用户组
    ADD_PASSWORD_SEL = "#add_Password"
    ADD_CONFIRM_PASSWORD_SEL = "#confirm_Password"
    ADD_RESET_BTN_SEL = "#reset_button"      # 取消
    ADD_CONFIRM_BTN_SEL = "#confim_button"    # 确认
    UPDATE_USERNAME_SEL = "#update_UserName"
    UPDATE_GROUP_SEL = "#update_group_id"
    UPDATE_PASSWORD_SEL = "#update_Password"
    UPDATE_NEW_PASSWORD_SEL = "#updateNew_Password"
    UPDATE_AGAIN_PASSWORD_SEL = "#aginPass_Password"
    USER_DIALOG_CANCEL_SEL = "#cancel"       # 修改弹窗取消
    # 远程权限复选框（添加弹窗）
    PERM_PARAMSET_ADD_SEL = "#REMOTE_PARAMSET_ADD"
    PERM_USRMNG_ADD_SEL = "#REMOTE_USRMNG_ADD"
    PERM_PREVIEW_ADD_SEL = "#REMOTE_Preview_ADD"
    PERM_ADVANCED_ADD_SEL = "#REMOTE_ADVANCED_ADD"
    PERM_PTZ_ADD_SEL = "#REMOTE_PTZ_ADD"
    PERM_MAINTAIN_ADD_SEL = "#REMOTE_MAINTAIN_ADD"
    PERM_MANUAL_RECORD_ADD_SEL = "#REMOTE_MANUAL_RECORD_ADD"
    PERM_PLAYBACK_ADD_SEL = "#REMOTE_PLAYBACK_ADD"
    PERM_QUERYLOG_ADD_SEL = "#REMOTE_QUERYLOG_ADD"
    PERM_TALK_ADD_SEL = "#REMOTE_TALK_ADD"
    PERM_ALL_ADD_SEL = "#ACTION_ALL_ADD"
    # 远程权限复选框（修改弹窗）
    PERM_PARAMSET_MODIFY_SEL = "#REMOTE_PARAMSET_MODIFY"
    PERM_PREVIEW_MODIFY_SEL = "#REMOTE_Preview_MODIFY"
    PERM_ADVANCED_MODIFY_SEL = "#REMOTE_ADVANCED_MODIFY"
    PERM_PTZ_MODIFY_SEL = "#REMOTE_PTZ_MODIFY"
    PERM_MAINTAIN_MODIFY_SEL = "#REMOTE_MAINTAIN_MODIFY"
    PERM_MANUAL_RECORD_MODIFY_SEL = "#REMOTE_MANUAL_RECORD_MODIFY"
    PERM_MANAGE_ALL_MODIFY_SEL = "#MANAGE_ALL_MODIFY"
    PERM_PLAYBACK_MODIFY_SEL = "#REMOTE_PLAYBACK_MODIFY"
    PERM_QUERYLOG_MODIFY_SEL = "#REMOTE_QUERYLOG_MODIFY"
    PERM_TALK_MODIFY_SEL = "#REMOTE_TALK_MODIFY"
    PERM_ALL_MODIFY_SEL = "#ACTION_ALL_MODIFY"

    # ================= 安全管理（#sage_manage_id_module）=================
    SECURITY_BOX_SEL = "#sage_manage_id_module"
    SECURITY_RTSP_AUTH_SEL = "#sage_manage_RtspAuthEnable"   # RTSP 认证
    SECURITY_ENABLE_SEL = "#sage_manage_primary"              # 启用开关
    SECURITY_SAVE_SEL = "#sage_manage_save"

    # ================= 云台参数（#xie_yi_she_zhi_module）=================
    PTZ_PARAM_BOX_SEL = "#xie_yi_she_zhi_module"
    PTZ_BAUD_SEL = "#boTeLv"            # 波特率
    PTZ_TYPE_SEL = "#yuTaiLeiXing"       # 云台类型
    PTZ_ADDR_SEL = "#yunTaiDiZhi"       # 云台地址
    PTZ_DATA_BIT_SEL = "#shuJvWei"       # 数据位
    PTZ_STOP_BIT_SEL = "#tingZhiWei"    # 停止位
    PTZ_PARITY_SEL = "#jiOuJiaoYan"     # 校验
    PTZ_FLOW_SEL = "#liuKongZhi"        # 流控制
    PTZ_GUARD_POS_SEL = "#kanShouWei"   # 看守位
    PTZ_PARAM_SAVE_SEL = "#yuTaiSheZhiBtn"

    # ================= 日志导出（#log_export_id_module）=================
    LOG_BOX_SEL = "#log_export_id_module"
    LOG_LEVEL_SEL = "#LogLevelSelectId"           # 日志级别
    LOG_PRINT_LEVEL_SEL = "#LogPrintLevelSelectId"  # 打印级别
    LOG_FILE_LEVEL_SEL = "#LogFileLevelSelectId"   # 文件级别
    LOG_TELNET_LEVEL_SEL = "#LogTelnetLevelSelectId"  # Telnet级别
    LOG_SAVE_BTN_SEL = "#LogExportSaveBtn"        # 保存
    LOG_EXPORT_BTN_SEL = "#log_export_btn"        # 导出

    # ================= 本地设置（#Localsettings_id，隐藏菜单）=================
    LOCAL_BOX_SEL = "#Localsettings_id"
    LOCAL_LOOK_DIR_SEL = "#lookDirectory"   # 截图/录像保存目录（只读显示）
    LOCAL_DIR_BTN_SEL = "#lookDirBtn"       # 目录选择（file）
    LOCAL_SAVE_SEL = "#file_save"           # 保存

    # ---- 基本设置 ----
    def set_basic(self, device_name: str, record_len: str,
                 language: str | None = None) -> None:
        """设置基本信息（设备名/录像时长/语言）并保存。"""
        with self.action_mark(f"sys.set_basic:{device_name}"):
            self.fill_fields({self.BASIC_DEVICE_NAME_SEL: device_name,
                              self.BASIC_RECORD_LEN_SEL: record_len})
            if language is not None:
                self.select_option(self.BASIC_LANGUAGE_SEL, language)
            self.click(self.BASIC_SAVE_SEL)

    # ---- 时间设置 ----
    def set_ntp(self, server: str, port: str = "123",
               interval: str = "", zone: str | None = None) -> None:
        """设置 NTP 时间同步并保存。"""
        with self.action_mark(f"sys.set_ntp:{server}"):
            self.toggle_fields({self.TIME_NTP_ENABLE_SEL: True,
                                self.TIME_MANUAL_ENABLE_SEL: False})
            if zone is not None:
                self.select_option(self.TIME_ZONE_SEL, zone)
            self.fill_fields({self.TIME_NTP_SERVER_SEL: server,
                              self.TIME_NTP_PORT_SEL: port,
                              self.TIME_NTP_INTERVAL_SEL: interval})
            self.click(self.TIME_SAVE_SEL)

    def set_manual_time(self, date: str, hour: str, minute: str,
                        second: str) -> None:
        """手动校时并保存。"""
        with self.action_mark(f"sys.set_manual_time:{date}"):
            self.toggle_fields({self.TIME_MANUAL_ENABLE_SEL: True,
                                self.TIME_NTP_ENABLE_SEL: False})
            self.fill(self.TIME_MANUAL_DATE_SEL, date)
            self.fill_fields({self.TIME_MANUAL_H_SEL: hour,
                              self.TIME_MANUAL_M_SEL: minute,
                              self.TIME_MANUAL_S_SEL: second})
            self.click(self.TIME_SAVE_SEL)

    def sync_from_pc(self) -> None:
        """与计算机时间同步并保存。"""
        with self.action_mark("sys.sync_from_pc"):
            self.toggle_fields({self.TIME_SYNC_PC_SEL: True})
            self.click(self.TIME_SAVE_SEL)

    def refresh_time(self) -> None:
        """刷新时间设置。"""
        with self.action_mark("sys.refresh_time"):
            self.click(self.TIME_REFRESH_SEL)

    # ---- 系统维护 ----
    def set_maintenance(self, on: bool, weekday: str, h: str, m: str) -> None:
        """设置自动维护周期并保存。"""
        with self.action_mark(f"sys.set_maintenance:{weekday}"):
            self.toggle_fields({self.MAINTENANCE_ENABLE_SEL: on})
            self.select_option(self.MAINTENANCE_WEEKDAY_SEL, weekday)
            self.fill_fields({self.MAINTENANCE_H_SEL: h, self.MAINTENANCE_M_SEL: m})
            self.click(self.MAINTENANCE_SAVE_SEL)

    def upload_firmware(self) -> None:
        """点击固件升级（文件路径由调用方经 set_input_files 注入）。"""
        with self.action_mark("sys.upload_firmware"):
            self.click(self.UPGRADE_START_SEL)

    def reboot_server(self) -> None:
        """重启服务。"""
        with self.action_mark("sys.reboot_server"):
            self.click(self.REBOOT_SERVER_SEL)

    def check_update(self) -> None:
        """检查更新。"""
        with self.action_mark("sys.check_update"):
            self.click(self.CHECK_UPDATE_SEL)

    def factory_reset(self, keep: list[str] | None = None) -> None:
        """恢复出厂（keep 可传 'eth'/'sma'/'video'/'audio'/'mobile'/'wifi'）。"""
        keep_sel = {
            "eth": self.FACTORY_KEEP_ETH_SEL, "sma": self.FACTORY_KEEP_SMA_SEL,
            "video": self.FACTORY_KEEP_VIDEO_SEL, "audio": self.FACTORY_KEEP_AUDIO_SEL,
            "mobile": self.FACTORY_KEEP_MOBILE_SEL, "wifi": self.FACTORY_KEEP_WIFI_SEL,
        }
        with self.action_mark(f"sys.factory_reset:{keep}"):
            for key in keep or []:
                self.check(keep_sel[key])
            self.click(self.FACTORY_RESET_SEL)

    def import_wifi_cfg(self) -> None:
        """导入 WiFi 配置参数。"""
        with self.action_mark("sys.import_wifi_cfg"):
            self.click(self.WIFI_CFG_IMPORT_SEL)

    def export_wifi_cfg(self) -> None:
        """导出 WiFi 配置参数。"""
        with self.action_mark("sys.export_wifi_cfg"):
            self.click(self.WIFI_CFG_EXPORT_SEL)

    def start_focusboard_upgrade(self) -> None:
        """开始聚焦板升级。"""
        with self.action_mark("sys.upgrade_focusboard"):
            self.click(self.FOCUSBOARD_UPGRADE_SEL)

    def start_thermal_upgrade(self) -> None:
        """开始热成像升级。"""
        with self.action_mark("sys.upgrade_thermal"):
            self.click(self.THERMAL_UPGRADE_SEL)

    def start_packet_capture(self) -> None:
        """开始抓包。"""
        with self.action_mark("sys.start_packet_capture"):
            self.click(self.PACKET_CAPTURE_START_SEL)

    # ---- 用户管理 ----
    def open_add_user(self) -> None:
        """打开“添加用户”弹窗。"""
        with self.action_mark("sys.open_add_user"):
            self.click(self.USER_ADD_SEL)

    def add_user(self, username: str, password: str, group: str,
                 perms: dict[str, bool] | None = None) -> None:
        """添加用户并确认（perms 为权限选择器->目标态映射，None 表示勾选全部）。"""
        with self.action_mark(f"sys.add_user:{username}"):
            self.fill(self.ADD_USERNAME_SEL, username)
            self.select_option(self.ADD_GROUP_SEL, group)
            self.fill(self.ADD_PASSWORD_SEL, password)
            self.fill(self.ADD_CONFIRM_PASSWORD_SEL, password)
            if perms is None:
                self.check(self.PERM_ALL_ADD_SEL)
            else:
                self.toggle_fields(perms)
            self.click(self.ADD_CONFIRM_BTN_SEL)

    def cancel_add_user(self) -> None:
        """取消添加用户。"""
        with self.action_mark("sys.cancel_add_user"):
            self.click(self.ADD_RESET_BTN_SEL)

    def open_modify_user(self) -> None:
        """打开“修改用户”弹窗。"""
        with self.action_mark("sys.open_modify_user"):
            self.click(self.USER_MODIFY_SEL)

    def modify_user(self, new_password: str) -> None:
        """修改当前选中用户密码并确认。"""
        with self.action_mark("sys.modify_user"):
            self.fill(self.UPDATE_PASSWORD_SEL, new_password)
            self.fill(self.UPDATE_NEW_PASSWORD_SEL, new_password)
            self.fill(self.UPDATE_AGAIN_PASSWORD_SEL, new_password)
            self.click(self.ADD_CONFIRM_BTN_SEL)

    def cancel_modify_user(self) -> None:
        """取消修改用户。"""
        with self.action_mark("sys.cancel_modify_user"):
            self.click(self.USER_DIALOG_CANCEL_SEL)

    def delete_user(self) -> None:
        """删除当前选中用户（确认弹窗由 SetupPage.confirm_tip 处理）。"""
        with self.action_mark("sys.delete_user"):
            self.click(self.USER_DELETE_SEL)

    # ---- 安全管理 ----
    def set_security(self, on: bool, rtsp_auth: str) -> None:
        """设置安全管理（RTSP 认证方式）并保存。"""
        with self.action_mark(f"sys.set_security:{on}"):
            self.toggle_fields({self.SECURITY_ENABLE_SEL: on})
            self.select_option(self.SECURITY_RTSP_AUTH_SEL, rtsp_auth)
            self.click(self.SECURITY_SAVE_SEL)

    # ---- 云台参数 ----
    def set_ptz_params(self, baud: str, ptz_type: str, addr: str,
                      guard_pos: str = "") -> None:
        """设置云台协议参数并保存。"""
        with self.action_mark(f"sys.set_ptz_params:{ptz_type},{addr}"):
            self.select_fields({self.PTZ_BAUD_SEL: baud,
                                self.PTZ_TYPE_SEL: ptz_type})
            self.fill(self.PTZ_ADDR_SEL, addr)
            if guard_pos:
                self.fill(self.PTZ_GUARD_POS_SEL, guard_pos)
            self.click(self.PTZ_PARAM_SAVE_SEL)

    # ---- 日志导出 ----
    def set_log_levels(self, log: str, print_level: str,
                       file_level: str, telnet: str) -> None:
        """设置各级别日志并保存。"""
        with self.action_mark("sys.set_log_levels"):
            self.select_fields({self.LOG_LEVEL_SEL: log,
                                self.LOG_PRINT_LEVEL_SEL: print_level,
                                self.LOG_FILE_LEVEL_SEL: file_level,
                                self.LOG_TELNET_LEVEL_SEL: telnet})
            self.click(self.LOG_SAVE_BTN_SEL)

    def export_log(self) -> None:
        """导出日志。"""
        with self.action_mark("sys.export_log"):
            self.click(self.LOG_EXPORT_BTN_SEL)

    # ---- 本地设置（隐藏菜单）----
    def save_local(self) -> None:
        """保存本地设置（截图/录像保存目录）。"""
        with self.action_mark("sys.save_local"):
            self.click(self.LOCAL_SAVE_SEL)
