# -*- coding: utf-8 -*-
"""高级设置面板组件：平台中心/FTP/DDNS/MQTT/HTTPS/Onvif/RTMP/SRT/MTU/
中心平台(GB28181)/UPNP/路由 等页签（定位 + 交互）。

经 SetupPage.open_panel("network", "advanced") 打开；平台对接类页签
（光明顶/凯视达/亿通联/智极星等）见 PlatformPanel。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class AdvancedPanel(BaseComponent, FormOpsMixin):
    """高级设置：标准协议页签 + 中心平台（GB28181）+ 路由功能。"""

    # ---- 高级设置页签（#gaoji_id 顶部 tab 行）----
    BOX_SEL = "#gaoji_id"
    TAB_PLATFORM_SEL = "#Platform_center_tab"   # 平台中心
    TAB_FTP_SEL = "#advanced_ftp_tab"           # FTP设置
    TAB_DDNS_SEL = "#ddns_tab"                  # DDNS
    TAB_MQTT_SEL = "#MQTT_tab"                  # MQTT（默认隐藏）
    TAB_HTTPS_SEL = "#https_tab"                # HTTPS
    TAB_ONVIF_SEL = "#Onvif_tab"                # Onvif
    TAB_RTMP_SEL = "#rtmp_tab"                  # RTMP
    TAB_SRT_SEL = "#SRT_tab"                    # SRT
    TAB_MTU_SEL = "#Mtu_tab"                    # Mtu（默认隐藏）
    TAB_UPNP_SEL = "#upnp_tab"                  # UPNP（默认隐藏）
    TAB_ROUTE_SEL = "#route_tab"                # 路由功能
    TAB_VIDEOUPDATE_SEL = "#videoUpdate_tab"    # 视频上传（默认隐藏）
    TAB_GM_SEL = "#gm_platform_tab"             # 平台配置（默认隐藏）
    TAB_NETSAFE_SEL = "#gm_netSafe_tab"         # 网络安全（默认隐藏）
    _TAB_SEL = {
        "platform": TAB_PLATFORM_SEL, "ftp": TAB_FTP_SEL, "ddns": TAB_DDNS_SEL,
        "mqtt": TAB_MQTT_SEL, "https": TAB_HTTPS_SEL, "onvif": TAB_ONVIF_SEL,
        "rtmp": TAB_RTMP_SEL, "srt": TAB_SRT_SEL, "mtu": TAB_MTU_SEL,
        "upnp": TAB_UPNP_SEL, "route": TAB_ROUTE_SEL,
        "video_update": TAB_VIDEOUPDATE_SEL, "gm": TAB_GM_SEL,
        "netsafe": TAB_NETSAFE_SEL,
    }

    # ---- 平台中心（#Platform_center_body）----
    PLATFORM_SEL = "#Selective_platform_switch"   # 平台选择：0GB28181 2平台配置1 4平台配置3 5平台配置4 7GAT1400

    # ---- FTP（#advanced_ftp_body）----
    FTP_TYPE_SEL = "#Network_FTP_mode"          # 类型（0=FTP）
    FTP_ENABLE_SEL = "#autoFtp_primary"        # 启用开关
    FTP_ADDR_SEL = "#FTPIpAddress_id"          # 服务器地址
    FTP_PORT_SEL = "#ftpPort"                   # 端口
    FTP_USER_SEL = "#ftpName"                   # 用户名
    FTP_PWD_SEL = "#ftpPassword"                # 密码
    FTP_DIR1_SEL = "#Network_firstDiretry_id"    # 一级目录：0设备ip 1设备名 2不使用 3自定义
    FTP_DIR1_NAME_SEL = "#RootPath_FTP_id1"      # 一级目录名称
    FTP_DIR2_SEL = "#Network_firstDiretry2_id"    # 二级目录：0通道号 1通道名 2不使用 3自定义
    FTP_DIR2_NAME_SEL = "#RootPath_FTP_id2"      # 二级目录名称
    FTP_AUTO_UPLOAD_SEL = "#AutomaticUpload_primary"   # 自动上传开关
    FTP_NETMODE_SEL = "#NetworkMode_ftp_id"      # 网络模式：1蜂窝 2有线 3WIFI
    FTP_TRACE_DAYS_SEL = "#TracingBackTime_ftp_id"   # 追溯上传的时间（0-30天）
    FTP_UPLOAD_T1_SEL = "#UploadTime0_0_h"       # 上传时段1 时:分:秒
    FTP_UPLOAD_T1_M_SEL = "#UploadTime0_0_m"
    FTP_UPLOAD_T1_S_SEL = "#UploadTime0_0_s"
    FTP_UPLOAD_T2_SEL = "#UploadTime0_1_h"       # 上传时段2 时:分:秒
    FTP_UPLOAD_T2_M_SEL = "#UploadTime0_1_m"
    FTP_UPLOAD_T2_S_SEL = "#UploadTime0_1_s"
    FTP_SAVE_SEL = "#ftp_save"                   # 保存
    FTP_TEST_SEL = "#ftp_test"                    # 测试

    # ---- DDNS（#ddns_body）----
    DDNS_ENABLE_SEL = "#gaojiddns_primary"
    DDNS_PROVIDER_SEL = "#ddnsServiceselect_id"   # 服务器提供商（1=PubYun）
    DDNS_ADDR_SEL = "#ddnsselect_id"              # 服务器地址
    DDNS_DOMAIN_SEL = "#ddnsName"                 # 域名
    DDNS_USER_SEL = "#ddnsUserName"
    DDNS_PWD_SEL = "#ddnsPassword"
    DDNS_TOKEN_SEL = "#ddnsToken"                  # Token（部分提供商）
    DDNS_INTERVAL_SEL = "#Updateday_id"            # 更新周期 30s~2h
    DDNS_STATUS_SEL = "#ddnsStuts"                 # DDNS状态（只读）
    DDNS_REFRESH_SEL = "#ddns_reflesh"
    DDNS_SAVE_SEL = "#ddns_save"

    # ---- MQTT（#MQTT_body，默认隐藏）----
    MQTT_ENABLE_SEL = "#gaojiMQTT_primary"
    MQTT_ADDR_SEL = "#MQTT_Server_addr_val"
    MQTT_USER_SEL = "#MQTTUserName"
    MQTT_PWD_SEL = "#MQTTPassword"
    MQTT_PORT_SEL = "#MQTT_port"
    MQTT_CH4_ID_SEL = "#main_ch4_MQTT_val"             # 激光甲烷编号
    MQTT_CH4_CONC_SEL = "#sub_concentration_MQTT_val"  # 浓度编号
    MQTT_CH4_LIGHT_SEL = "#sub_light_intensity_MQTT_val"  # 光强编号
    MQTT_CH4_TEMP_SEL = "#sub_temperature_MQTT_val"     # 温度编号
    MQTT_SAVE_SEL = "#MQTT_save"

    # ---- AI 上报（#AIPost_body）----
    AISTAT_ENABLE_SEL = "#aistat_primary"
    AISTAT_ADDR_SEL = "#aistatAddr_id"      # 上报地址
    AISTAT_PORT_SEL = "#aistatPort"         # 端口号
    AISTAT_URL_SEL = "#aistatUrl"           # 请求连接（只读 textarea）
    AISTAT_NOZERO_GAP_SEL = "#aiNoZeroGap"   # 非0信息下发间隔
    AISTAT_ZERO_GAP_SEL = "#aiZeroGap"       # 全0信息下发间隔
    AISTAT_REFRESH_SEL = "#aistat_refresh"
    AISTAT_SAVE_SEL = "#aistat_save"

    # ---- Onvif（#Onvif_body）----
    ONVIF_TIME_SYNC_SEL = "#Network_Onvif_primary"   # Onvif时间同步开关
    ONVIF_SAVE_SEL = "#Onvif_save"

    # ---- HTTPS（#https_body）----
    HTTPS_ENABLE_SEL = "#https_primary"   # 自动跳转HTTPS
    HTTPS_SAVE_SEL = "#https_save"

    # ---- GB28181（#gb28181_body，当前国标走中心平台）----
    GB28181_ENABLE_SEL = "#gb28181_primary"
    GB28181_VERSION_SEL = "#gb28181_protocol_version_select"   # 0=2011 1=2016
    GB28181_SIP_PORT_SEL = "#gb28181_sip_port_input"           # 本地SIP端口
    GB28181_SERVER_ID_SEL = "#gb28181_sip_server_id_input"
    GB28181_SERVER_DOMAIN_SEL = "#gb28181_sip_server_domain_input"
    GB28181_SERVER_ADDR_SEL = "#gb28181_sip_server_addr_input"
    GB28181_SERVER_PORT_SEL = "#gb28181_sip_server_port_input"
    GB28181_USER_SEL = "#gb28181_sip_user_input"
    GB28181_USER_ID_SEL = "#gb28181_sip_user_id_input"
    GB28181_PWD_SEL = "#gb28181_pwd_input"
    GB28181_CONFIRM_PWD_SEL = "#gb28181_confirm_pwd_input"
    GB28181_VALIDITY_SEL = "#gb28181_register_validityPeriod_input"   # 注册有效期(秒)
    GB28181_STATUS_SEL = "#gb28181_register_status_select"            # 注册状态（只读）
    GB28181_HEARTBEAT_SEL = "#gb28181_heartbeat_cycle_input"          # 心跳周期(秒)
    GB28181_STREAM_INDEX_SEL = "#gb28181_stream_index_select"         # 码流索引
    GB28181_INTERVAL_SEL = "#gb28181_register_interval_input"         # 注册间隔(秒)
    GB28181_TIMEOUT_SEL = "#gb28181_maximum_timeout_input"            # 最大心跳超时次数
    GB28181_SAVE_SEL = "#gb28181_save"

    # ---- UPNP（#upnp_body，默认隐藏）----
    UPNP_ENABLE_SEL = "#gaojiupnp_primary"
    UPNP_METHOD_SEL = "#Network_workmethod_id"   # 端口映射方式：0自动 1手动
    UPNP_CARD_SEL = "#Network_cardType_id"       # 网卡类型：0有线 1WiFi
    UPNP_HOST_IP_SEL = "#ddnsID"                 # 映射主机IP（只读）
    UPNP_TCP_IN_SEL = "#DataPort_id"             # 内部TCP端口
    UPNP_WEB_IN_SEL = "#WebPortId"               # 内部Web端口
    UPNP_PHONE_IN_SEL = "#MobilePort_id"         # 内部手机端口
    UPNP_TCP_OUT_SEL = "#DataPort_dis"            # 外部TCP端口（只读）
    UPNP_WEB_OUT_SEL = "#WebPort_dis"            # 外部Web端口（只读）
    UPNP_PHONE_OUT_SEL = "#MobilePort_dis"       # 外部手机端口（只读）
    UPNP_SAVE_SEL = "#upnp_save"

    # ---- RTMP（#rtmp_body）----
    RTMP_ENABLE_SEL = "#autoRtmp_primary"
    RTMP_ADDR_SEL = "#rtmpServer_id"
    RTMP_SAVE_SEL = "#rtmp_save"

    # ---- SRT（#SRT_body）----
    SRT_ENABLE_SEL = "#SRT_primary"
    SRT_MODE_SEL = "#SRTSrtMode_id"          # SRT模式：listener/caller
    SRT_ADDR_SEL = "#SRTServer_id"           # 服务器地址
    SRT_SERVER_PORT_SEL = "#SRT_ServerProt_id"   # 服务器端口(1-65536)
    SRT_HOST_PORT_SEL = "#SRT_HostProt_id"       # 本机端口(1-65536)
    SRT_PWD_SEL = "#SRT_Password_id"             # 密码（10-79 位）
    SRT_SAVE_SEL = "#SRT_save"

    # ---- Mtu（#Mtu_body，默认隐藏）----
    MTU_ENABLE_SEL = "#autoMtu_primary"
    MTU_PORT_SEL = "#MtuPort_id"     # Mtu(576-1500)
    MTU_SAVE_SEL = "#Mtu_save"

    # ---- 中心平台（#centplat_body）----
    CENTER_TYPE_SEL = "#Network_plate_id"       # 平台类型（隐藏行）
    PLATFORM_TYPE_SEL = "#Network_platform_id"   # 平台类型：0平台1(国标) 1平台2(国标)
    PLATFORM_VERSION_SEL = "#Network_platform_Protocol_version_id"  # 协议版本（隐藏）
    CENTER_ENABLE_SEL = "#gaojiCenter_primary"  # 启用平台
    PLAT1_SIP_ADDR_SEL = "#plat1_sipAddress"     # SIP服务器地址
    PLAT1_SIP_PORT_SEL = "#plat1_sipPort"         # SIP服务器端口
    PLAT1_SIP_LOCAL_PORT_SEL = "#plat1_sip_local_Port"   # 本地SIP端口
    PLAT1_SIP_ID_SEL = "#plat1_sipId"             # SIP服务器ID
    PLAT1_SIP_DOMAIN_SEL = "#plat1_sipDomain"    # SIP服务器域
    PLAT1_SIP_USER_SEL = "#plat1_sipUserName"     # SIP用户名
    PLAT1_SIP_CONFIRM_ID_SEL = "#plat1_sipConfirmId"   # SIP用户认证ID
    PLAT1_SIP_PWD_SEL = "#plat1_sipConfirmpass"   # SIP用户认证密码
    PLAT1_VALIDITY_SEL = "#plat1_ValidPeriod"     # 注册有效期(秒)
    PLAT1_HEARTBEAT_SEL = "#plat1_HeartbeaTcycle"  # 心跳周期(秒)
    CENTER_TIME_SYNC_SEL = "#Network_Time_Sync_primary"   # 时间同步开关
    CENTER_GPS_TYPE_SEL = "#GPS_subscription_type_select"  # GPS上报周期：0平台下发 1设备指定
    CENTER_GPS_INTERVAL_SEL = "#GPS_subscription_Interval_input"   # 间隔秒(1~10000)
    CENTER_SIGNAL_MODE_SEL = "#Network_Stream_Signaling_TranMode_select_id"  # 信令传输 UDP/TCP
    CENTER_STREAM_TYPE_SEL = "#Network_streamTypeselect_id"   # 码流类型：0主 1子 4主+子
    CENTER_AUDIO_MODE_SEL = "#Network_Stream_Audio_TranMode_select_id"  # 音频传输 UDP/TCP
    CENTER_VIDEO_CH1_SEL = "#plat1_VideoChannel"     # 视频通道ID
    CENTER_VIDEO_CH2_SEL = "#plat1_VideoChannel2"   # 视频通道2 ID（隐藏）
    CENTER_VIDEO_CH3_SEL = "#plat1_VideoChannel3"   # 视频通道3 ID（隐藏）
    CENTER_VIDEO_CH4_SEL = "#plat1_VideoChannel4"   # 视频通道4 ID（隐藏）
    CENTER_ALARM_CH_SEL = "#plat1_AlarmChannel"    # 报警通道ID
    CENTER_STATUS_SEL = "#plat_reg_status_val"      # 当前状态（只读）
    # 平台2/4/5/6/7/9…（#plateOthers）
    CENTER2_ADDR_SEL = "#centerId"        # 服务器地址
    CENTER2_PORT_SEL = "#centerPortid"    # 服务器端口
    CENTER2_ID_SEL = "#centerNo"          # 服务器ID
    CENTER2_STREAM_SEL = "#streamselect_id"  # 码流类型
    CENTER2_REFRESH_SEL = "#advance_refresh"   # 刷新
    CENTER_SAVE_SEL = "#advance_save"           # 保存

    # ---- 路由功能（#route_body）----
    ROUTE_ENABLE_SEL = "#route_primary"
    ROUTE_SAVE_SEL = "#route_save"

    # ---- 页签切换 ----
    def switch_tab(self, tab: str = "ftp") -> None:
        """切换高级设置页签（platform/ftp/ddns/mqtt/https/onvif/rtmp/srt/
        mtu/upnp/route/video_update/gm/netsafe）。"""
        with self.action_mark(f"adv.tab:{tab}"):
            self.click(self._TAB_SEL[tab])

    # ---- FTP ----
    def set_ftp(self, addr: str, port: str, user: str, pwd: str) -> None:
        """设置 FTP 参数并保存。"""
        with self.action_mark(f"adv.set_ftp:{addr}:{port}"):
            self.toggle_fields({self.FTP_ENABLE_SEL: True})
            self.fill_fields({
                self.FTP_ADDR_SEL: addr, self.FTP_PORT_SEL: port,
                self.FTP_USER_SEL: user, self.FTP_PWD_SEL: pwd,
            })
            self.click(self.FTP_SAVE_SEL)

    def test_ftp(self) -> None:
        """FTP 连接测试。"""
        with self.action_mark("adv.test_ftp"):
            self.click(self.FTP_TEST_SEL)

    # ---- DDNS ----
    def set_ddns(self, domain: str, user: str, pwd: str,
                 provider: str = "1", addr: str = "") -> None:
        """设置 DDNS 并保存。"""
        with self.action_mark(f"adv.set_ddns:{domain}"):
            self.toggle_fields({self.DDNS_ENABLE_SEL: True})
            self.select_option(self.DDNS_PROVIDER_SEL, provider)
            self.fill(self.DDNS_ADDR_SEL, addr)
            self.fill_fields({self.DDNS_DOMAIN_SEL: domain,
                              self.DDNS_USER_SEL: user, self.DDNS_PWD_SEL: pwd})
            self.click(self.DDNS_SAVE_SEL)

    def refresh_ddns(self) -> None:
        """刷新 DDNS 状态。"""
        with self.action_mark("adv.refresh_ddns"):
            self.click(self.DDNS_REFRESH_SEL)

    # ---- MQTT ----
    def set_mqtt(self, addr: str, user: str, pwd: str, port: str) -> None:
        """设置 MQTT 并保存。"""
        with self.action_mark(f"adv.set_mqtt:{addr}:{port}"):
            self.toggle_fields({self.MQTT_ENABLE_SEL: True})
            self.fill_fields({
                self.MQTT_ADDR_SEL: addr, self.MQTT_USER_SEL: user,
                self.MQTT_PWD_SEL: pwd, self.MQTT_PORT_SEL: port,
            })
            self.click(self.MQTT_SAVE_SEL)

    # ---- HTTPS / Onvif / RTMP / SRT / MTU ----
    def set_https(self, on: bool = True) -> None:
        """设置自动跳转 HTTPS 并保存。"""
        with self.action_mark(f"adv.set_https:{on}"):
            self.toggle_fields({self.HTTPS_ENABLE_SEL: on})
            self.click(self.HTTPS_SAVE_SEL)

    def set_onvif_sync(self, on: bool = True) -> None:
        """设置 Onvif 时间同步并保存。"""
        with self.action_mark(f"adv.set_onvif_sync:{on}"):
            self.toggle_fields({self.ONVIF_TIME_SYNC_SEL: on})
            self.click(self.ONVIF_SAVE_SEL)

    def set_rtmp(self, addr: str) -> None:
        """设置 RTMP 推流地址并保存。"""
        with self.action_mark(f"adv.set_rtmp:{addr}"):
            self.toggle_fields({self.RTMP_ENABLE_SEL: True})
            self.fill(self.RTMP_ADDR_SEL, addr)
            self.click(self.RTMP_SAVE_SEL)

    def set_srt(self, mode: str, addr: str, server_port: str,
                host_port: str, pwd: str) -> None:
        """设置 SRT 并保存（mode: listener/caller）。"""
        with self.action_mark(f"adv.set_srt:{mode}"):
            self.toggle_fields({self.SRT_ENABLE_SEL: True})
            self.select_option(self.SRT_MODE_SEL, mode)
            self.fill_fields({
                self.SRT_ADDR_SEL: addr, self.SRT_SERVER_PORT_SEL: server_port,
                self.SRT_HOST_PORT_SEL: host_port, self.SRT_PWD_SEL: pwd,
            })
            self.click(self.SRT_SAVE_SEL)

    def set_mtu(self, mtu: str) -> None:
        """设置 MTU(576-1500) 并保存。"""
        with self.action_mark(f"adv.set_mtu:{mtu}"):
            self.toggle_fields({self.MTU_ENABLE_SEL: True})
            self.fill(self.MTU_PORT_SEL, mtu)
            self.click(self.MTU_SAVE_SEL)

    # ---- 中心平台（GB28181）----
    def set_center_platform(self, sip_addr: str, sip_port: str, sip_id: str,
                            sip_domain: str, user: str, pwd: str) -> None:
        """设置中心平台（平台1 国标 SIP 参数）并保存。"""
        with self.action_mark(f"adv.set_center:{sip_addr}:{sip_port}"):
            self.toggle_fields({self.CENTER_ENABLE_SEL: True})
            self.fill_fields({
                self.PLAT1_SIP_ADDR_SEL: sip_addr, self.PLAT1_SIP_PORT_SEL: sip_port,
                self.PLAT1_SIP_ID_SEL: sip_id, self.PLAT1_SIP_DOMAIN_SEL: sip_domain,
                self.PLAT1_SIP_USER_SEL: user, self.PLAT1_SIP_PWD_SEL: pwd,
            })
            self.click(self.CENTER_SAVE_SEL)

    def refresh_center_platform(self) -> None:
        """刷新中心平台状态。"""
        with self.action_mark("adv.refresh_center"):
            self.click(self.CENTER2_REFRESH_SEL)

    # ---- 路由 ----
    def set_route(self, on: bool = True) -> None:
        """启用/关闭路由功能并保存。"""
        with self.action_mark(f"adv.set_route:{on}"):
            self.toggle_fields({self.ROUTE_ENABLE_SEL: on})
            self.click(self.ROUTE_SAVE_SEL)
