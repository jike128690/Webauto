# -*- coding: utf-8 -*-
"""平台对接面板组件：高级设置内的各厂商平台页签（定位 + 交互）。

涵盖：光明顶(gm)/凯视达(ksd)/亿通联(ytl)/QAY-UDP/视频上传/GAT1400/
锐明/凯视达授权/圣格尔/网络安全/智极星(zjx)/WebSocket/SMA/H323/PIC/
YC/智慧(zh)/JT808；均经 AdvancedPanel.switch_tab(...) 切到对应页签后操作。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class PlatformPanel(BaseComponent, FormOpsMixin):
    """平台对接：各厂商平台的 启用开关 + 参数 + 保存/刷新 组合。"""

    # ---- 光明顶平台（#gm_platform_body）----
    GM_ENABLE_SEL = "#gm_enable"
    GM_SIGNAL_IP_SEL = "#gm_signaling_ip"       # 信令服务器地址
    GM_SIGNAL_PORT_SEL = "#gm_signaling_port_val"
    GM_MEDIA_IP_SEL = "#gm_media_ip"            # 流媒体地址
    GM_MEDIA_PORT_SEL = "#gm_media_port_val"
    GM_USER_SEL = "#gm_user_id"
    GM_PWD_SEL = "#gm_pwd_id"
    GM_SAVE_SEL = "#save_gm"

    # ---- 凯视达平台（#ksd_platform_body）----
    KSD_ENABLE_SEL = "#ksd_gm_enable"
    KSD_SERVER_IP_SEL = "#ksd_gm_server_ip"
    KSD_CMD_PORT_SEL = "#ksd_gm_command_port"   # 命令端口
    KSD_DATA_PORT_SEL = "#ksd_gm_data_port"     # 数据端口
    KSD_TRAN_MODE_SEL = "#ksd_gm_tran_mode"      # 传输模式（只读）
    KSD_WORK_MODE_SEL = "#ksd_gm_work_mode"      # 工作模式（只读）
    KSD_SAVE_SEL = "#save_ksd_gm"

    # ---- 亿通联平台（#ytl_platform_body）----
    YTL_ENABLE_SEL = "#ytl_enable"
    YTL_SERVER_IP_SEL = "#ytl_server_ip"
    YTL_DEVICE_ID_SEL = "#ytl_deviceID"
    YTL_SAVE_SEL = "#save_ytl"

    # ---- QAY-UDP 平台（#qay_udp_platform_body）----
    QAY_ENABLE_SEL = "#qay_udp_enable"
    QAY_SERVER_IP_SEL = "#qay_udp_server_ip"
    QAY_PORT_SEL = "#qay_udp_port"
    QAY_SAVE_SEL = "#save_qay_udp"

    # ---- 视频上传（#videoUpdate_body）----
    VIDEO_UPDATE_ENABLE_SEL = "#videoUpdate_enable"
    VIDEO_UPDATE_ACCOUNT_SEL = "#videoUpdate_account"
    VIDEO_UPDATE_PWD_SEL = "#videoUpdate_password"
    VIDEO_UPDATE_IP_SEL = "#videoUpdate_ip"
    VIDEO_UPDATE_PORT_SEL = "#videoUpdate_port"
    VIDEO_UPDATE_SAVE_SEL = "#save_videoUpdate"

    # ---- GAT1400（#protocol_1400_body）----
    GAT1400_ENABLE_SEL = "#protocol_1400_enable"
    GAT1400_ADDR_SEL = "#getProtocol_1400_addr_val"
    GAT1400_NAME_SEL = "#getProtocol_1400_name_val"
    GAT1400_PWD_SEL = "#getProtocol_1400_pwd_val"
    GAT1400_INTERVAL_SEL = "#AI_Extend_Func_IntervalTime_val"   # 上报间隔
    GAT1400_DEVICE_ID_SEL = "#getProtocol_1400_devId_val"
    GAT1400_SAVE_SEL = "#save_getProtocol_1400"

    # ---- 锐明平台（#ruiming_platform_body）----
    RUIMING_ENABLE_SEL = "#ruiming_enable"
    RUIMING_SERVER_IP_SEL = "#ruiming_server_ip"
    RUIMING_PORT_SEL = "#ruiming_port"
    RUIMING_API_PATH_SEL = "#ruiming_apiPath"
    RUIMING_SAVE_SEL = "#save_ruiming"

    # ---- 凯视达授权参数（#ksd_auth_body）----
    KSD_AUTH_DEVICE_ID_SEL = "#ksdauth_device_id"
    KSD_AUTH_STR_SEL = "#ksdauth_auth_str"    # 授权串
    KSD_AUTH_CHIP_ID_SEL = "#ksdauth_chip_id"  # 芯片ID
    KSD_AUTH_SAVE_SEL = "#ksd_auth_save"

    # ---- 圣格尔平台（#Sge_Plat_body）----
    SGE_ENABLE_SEL = "#Sge_Plat_enable"
    SGE_ALARM_MAX_SEL = "#Sge_Plat_alarmNum_max"   # 报警数上限
    SGE_ALARM_MIN_SEL = "#Sge_Plat_alarmNum_min"
    SGE_DETECT_X_SEL = "#Sge_Plat_detect_x"        # 检测框
    SGE_DETECT_Y_SEL = "#Sge_Plat_detect_y"
    SGE_DETECT_W_SEL = "#Sge_Plat_detect_w"
    SGE_DETECT_H_SEL = "#Sge_Plat_detect_h"
    SGE_SHOW_RECT_SEL = "#Sge_Plat_show_rect_enable"  # 显示检测框开关
    SGE_INTERVAL_SEL = "#Sge_Plat_interval"         # 上报间隔
    SGE_SAVE_SEL = "#save_Sge_Plat"

    # ---- 网络安全（#gm_netSafe_body）----
    NETSAFE_ENABLE_SEL = "#gm_netSafe_enable"
    NETSAFE_STATUS_SEL = "#gm_netSafe_status_id"    # 状态（只读）
    NETSAFE_FILE_SEL = "#fileArr"                   # 证书文件选择
    NETSAFE_UPLOAD_SEL = "#uploadFiles"             # 上传文件
    NETSAFE_REMOVE_SEL = "#gm_netSafe_remove"       # 删除
    NETSAFE_SAVE_SEL = "#gm_netSafe_save"
    NETSAFE_REFRESH_SEL = "#gm_netSafe_refresh"

    # ---- 智极星平台（#zjx_platform_body）----
    ZJX_ENABLE_SEL = "#zjx_platform_enable"
    ZJX_AUDIO_TALK_SEL = "#enableAudioTalk_enable"  # 语音对讲开关（与 YC 平台重名，按需先切页签）
    ZJX_ADDR_SEL = "#zjx_platform_addr_val"
    ZJX_PORT_SEL = "#zjx_platform_port_val"
    ZJX_USER_SEL = "#zjx_platform_user_id"
    ZJX_PWD_SEL = "#zjx_platform_pwd_id"
    ZJX_SAVE_SEL = "#save_zjx_platform"

    # ---- WebSocket 平台（#websocket_platform_body）----
    WS_ENABLE_SEL = "#websocket_platform_enable"
    WS_ADDR_SEL = "#websocket_platform_addr_val"
    WS_PORT_SEL = "#websocket_platform_port_val"
    WS_SERVER_PATH_SEL = "#websocket_platform_serverPath_val"
    WS_USER_SEL = "#websocket_platform_user_id"
    WS_PWD_SEL = "#websocket_platform_pwd_id"
    WS_SAVE_SEL = "#save_websocket_platform"

    # ---- SMA 平台（#sma_platform_body）----
    SMA_SERVER_NAME_SEL = "#sma_Platform_serverName_id"
    SMA_ENABLE_SEL = "#sma_platform_enable"
    SMA_ADDR_SEL = "#sma_platform_addr_val"
    SMA_PORT_SEL = "#sma_platform_port_val"
    SMA_DEV_USER_SEL = "#sma_platform_devUser_id"
    SMA_DEV_PWD_SEL = "#sma_platform_dev_pwd_id"
    SMA_DEV_NAME_SEL = "#sma_platform_devName_id"
    SMA_CHANNEL_NAME_SEL = "#sma_platform_channel_Name_id"
    SMA_AUDIO_PROTO_SEL = "#sma_platform_audioProtocol_id"
    SMA_VIDEO_PROTO_SEL = "#sma_platform_videoProtocol_id"
    SMA_GPS_PROTO_SEL = "#sma_platform_gpsProtocol_id"
    SMA_ONLINE_SEL = "#sma_platform_online_id"          # 在线状态（只读）
    SMA_SERIAL_SEL = "#sma_platform_serialNumber_id"
    SMA_MACHINE_CODE_SEL = "#sma_platform_machineCode_id"
    SMA_ACTIVE_CODE_SEL = "#sma_platform_activeCode_id"
    SMA_ACTIVE_STATUS_SEL = "#sma_platform_activeStatus_id"  # 激活状态（只读）
    SMA_REFRESH_SEL = "#reflash_sma_platform"
    SMA_SAVE_SEL = "#save_sma_platform"

    # ---- H323 平台（#H323_platform_body）----
    H323_ENABLE_SEL = "#H323_platform_enable"
    H323_ADDR_SEL = "#H323_platform_addr_val"
    H323_USER_SEL = "#H323_platform_user_id"
    H323_PWD_SEL = "#H323_platform_pwd_id"
    H323_ALIAS_SEL = "#H323_platform_Alias_id"
    H323_STATUS_SEL = "#H323_platform_status_val"   # 状态（只读）
    H323_REFRESH_SEL = "#H323_refresh"
    H323_SAVE_SEL = "#save_H323_platform"

    # ---- PIC 平台（#pic_platform_body）----
    PIC_ENABLE_SEL = "#pic_platform_enable"
    PIC_ADDR_SEL = "#pic_platform_addr_val"
    PIC_PORT_SEL = "#pic_platform_port_id"
    PIC_GPS_ROUTE_SEL = "#pic_GPS_route_val"       # GPS提交路由
    PIC_PLATFORM_ROUTE_SEL = "#pic_platform_route_val"  # 服务器路由
    PIC_REFRESH_SEL = "#pic_refresh"
    PIC_SAVE_SEL = "#save_pic_platform"

    # ---- YC 平台（#YC_platform_body）----
    YC_ENABLE_SEL = "#YC_platform_enable"
    YC_AUDIO_TALK_SEL = "#enableAudioTalk_enable"  # 语音对讲开关（与智极星重名）
    YC_ADDR_SEL = "#YC_platform_addr_val"
    YC_PORT_SEL = "#YC_platform_port_val"
    YC_USER_SEL = "#YC_platform_user_id"
    YC_PWD_SEL = "#YC_platform_pwd_id"
    YC_SAVE_SEL = "#save_YC_platform"

    # ---- 智慧平台（#zh_platform_body）----
    ZH_ENABLE_SEL = "#zh_platform_enable"
    ZH_ADDR_SEL = "#zh_platform_addr_val"
    ZH_PORT_SEL = "#zh_platform_port_val"
    ZH_DEVICE_ID_SEL = "#zh_platform_DevId_val"
    ZH_USER_SEL = "#zh_platform_user_id"
    ZH_PWD_SEL = "#zh_platform_pwd_id"
    ZH_SAVE_SEL = "#save_zh_platform"

    # ---- JT808（#jt808_body）----
    JT808_ENABLE_SEL = "#gm_jt808_enable"
    JT808_ADDR_SEL = "#jt808_addr_val"
    JT808_PORT_SEL = "#jt808_port_val"
    JT808_DEVICE_ID_SEL = "#jt808_devId_val"
    JT808_SAVE_SEL = "#save_jt808"

    def _enable_and_save(self, mark: str, enable_sel: str, save_sel: str,
                         on: bool = True) -> None:
        """通用流程：切开关 -> 保存。"""
        with self.action_mark(mark):
            self.toggle_fields({enable_sel: on})
            self.click(save_sel)

    # ---- 光明顶 ----
    def set_gm(self, signal_ip: str, signal_port: str, media_ip: str,
               media_port: str, user: str, pwd: str) -> None:
        """设置光明顶平台并保存。"""
        with self.action_mark(f"plat.set_gm:{signal_ip}"):
            self.toggle_fields({self.GM_ENABLE_SEL: True})
            self.fill_fields({
                self.GM_SIGNAL_IP_SEL: signal_ip,
                self.GM_SIGNAL_PORT_SEL: signal_port,
                self.GM_MEDIA_IP_SEL: media_ip,
                self.GM_MEDIA_PORT_SEL: media_port,
                self.GM_USER_SEL: user, self.GM_PWD_SEL: pwd,
            })
            self.click(self.GM_SAVE_SEL)

    # ---- 凯视达 ----
    def set_ksd(self, server_ip: str, cmd_port: str, data_port: str) -> None:
        """设置凯视达平台并保存。"""
        with self.action_mark(f"plat.set_ksd:{server_ip}"):
            self.toggle_fields({self.KSD_ENABLE_SEL: True})
            self.fill_fields({
                self.KSD_SERVER_IP_SEL: server_ip,
                self.KSD_CMD_PORT_SEL: cmd_port,
                self.KSD_DATA_PORT_SEL: data_port,
            })
            self.click(self.KSD_SAVE_SEL)

    # ---- 亿通联 ----
    def set_ytl(self, server_ip: str, device_id: str) -> None:
        """设置亿通联平台并保存。"""
        self._enable_and_save("plat.set_ytl", self.YTL_ENABLE_SEL, self.YTL_SAVE_SEL)
        with self.action_mark(f"plat.set_ytl:{server_ip}"):
            self.fill_fields({self.YTL_SERVER_IP_SEL: server_ip,
                              self.YTL_DEVICE_ID_SEL: device_id})

    # ---- GAT1400 ----
    def set_gat1400(self, addr: str, name: str, pwd: str, dev_id: str) -> None:
        """设置 GAT1400 上报并保存。"""
        with self.action_mark(f"plat.set_gat1400:{addr}"):
            self.toggle_fields({self.GAT1400_ENABLE_SEL: True})
            self.fill_fields({
                self.GAT1400_ADDR_SEL: addr, self.GAT1400_NAME_SEL: name,
                self.GAT1400_PWD_SEL: pwd, self.GAT1400_DEVICE_ID_SEL: dev_id,
            })
            self.click(self.GAT1400_SAVE_SEL)

    # ---- 网络安全 ----
    def upload_netsafe_file(self) -> None:
        """网络安全：上传证书文件（文件路径需 set_input_files，调用方处理）。"""
        with self.action_mark("plat.netsafe_upload"):
            self.click(self.NETSAFE_UPLOAD_SEL)

    def netsafe_remove(self) -> None:
        """网络安全：删除证书。"""
        with self.action_mark("plat.netsafe_remove"):
            self.click(self.NETSAFE_REMOVE_SEL)

    def save_netsafe(self) -> None:
        """网络安全：保存。"""
        self._enable_and_save("plat.save_netsafe", self.NETSAFE_ENABLE_SEL,
                              self.NETSAFE_SAVE_SEL)

    def refresh_netsafe(self) -> None:
        """网络安全：刷新状态。"""
        with self.action_mark("plat.refresh_netsafe"):
            self.click(self.NETSAFE_REFRESH_SEL)

    # ---- 凯视达授权 ----
    def set_ksd_auth(self, device_id: str, auth_str: str, chip_id: str) -> None:
        """设置凯视达授权参数并保存。"""
        with self.action_mark("plat.set_ksd_auth"):
            self.fill_fields({
                self.KSD_AUTH_DEVICE_ID_SEL: device_id,
                self.KSD_AUTH_STR_SEL: auth_str,
                self.KSD_AUTH_CHIP_ID_SEL: chip_id,
            })
            self.click(self.KSD_AUTH_SAVE_SEL)

    # ---- 其余平台的通用保存/刷新 ----
    def save_video_update(self) -> None:
        """保存视频上传配置。"""
        self._enable_and_save("plat.save_video_update",
                              self.VIDEO_UPDATE_ENABLE_SEL, self.VIDEO_UPDATE_SAVE_SEL)

    def save_qay_udp(self) -> None:
        """保存 QAY-UDP 平台配置。"""
        self._enable_and_save("plat.save_qay_udp",
                              self.QAY_ENABLE_SEL, self.QAY_SAVE_SEL)

    def save_ruiming(self) -> None:
        """保存锐明平台配置。"""
        self._enable_and_save("plat.save_ruiming",
                              self.RUIMING_ENABLE_SEL, self.RUIMING_SAVE_SEL)

    def save_sge(self) -> None:
        """保存圣格尔平台配置。"""
        self._enable_and_save("plat.save_sge", self.SGE_ENABLE_SEL, self.SGE_SAVE_SEL)

    def save_zjx(self) -> None:
        """保存智极星平台配置。"""
        self._enable_and_save("plat.save_zjx", self.ZJX_ENABLE_SEL, self.ZJX_SAVE_SEL)

    def save_websocket(self) -> None:
        """保存 WebSocket 平台配置。"""
        self._enable_and_save("plat.save_websocket",
                              self.WS_ENABLE_SEL, self.WS_SAVE_SEL)

    def refresh_sma(self) -> None:
        """刷新 SMA 平台状态。"""
        with self.action_mark("plat.refresh_sma"):
            self.click(self.SMA_REFRESH_SEL)

    def save_sma(self) -> None:
        """保存 SMA 平台配置。"""
        self._enable_and_save("plat.save_sma", self.SMA_ENABLE_SEL, self.SMA_SAVE_SEL)

    def refresh_h323(self) -> None:
        """刷新 H323 平台状态。"""
        with self.action_mark("plat.refresh_h323"):
            self.click(self.H323_REFRESH_SEL)

    def save_h323(self) -> None:
        """保存 H323 平台配置。"""
        self._enable_and_save("plat.save_h323",
                              self.H323_ENABLE_SEL, self.H323_SAVE_SEL)

    def save_pic(self) -> None:
        """保存 PIC 平台配置。"""
        self._enable_and_save("plat.save_pic", self.PIC_ENABLE_SEL, self.PIC_SAVE_SEL)

    def save_yc(self) -> None:
        """保存 YC 平台配置。"""
        self._enable_and_save("plat.save_yc", self.YC_ENABLE_SEL, self.YC_SAVE_SEL)

    def save_zh(self) -> None:
        """保存智慧平台配置。"""
        self._enable_and_save("plat.save_zh", self.ZH_ENABLE_SEL, self.ZH_SAVE_SEL)

    def save_jt808(self) -> None:
        """保存 JT808 配置。"""
        self._enable_and_save("plat.save_jt808",
                              self.JT808_ENABLE_SEL, self.JT808_SAVE_SEL)
