# -*- coding: utf-8 -*-
"""网络设置面板组件：有线/无线/蜂窝/端口/优先级/云服务/邮件（定位 + 交互）。

对应侧栏“网络设置”各二级面板；经 SetupPage.open_panel("network", xxx) 打开。
批量填表用 FormOpsMixin 的 fill_fields / select_fields / toggle_fields。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class NetworkPanel(BaseComponent, FormOpsMixin):
    """网络设置：有线网络 / 无线网络 / 蜂窝网络 / 网络端口 / 网络优先级 / 云服务 / 邮件设置。"""

    # ---- 有线设置（#right_wlsetContent_id）----
    WIRED_BOX_SEL = "#right_wlsetContent_id"
    AUTO_GET_IP_SEL = "#autoGetip_primary"   # 自动获取IP开关
    IP_SEL = "#Wirednetwork_id"              # IP地址
    NETMASK_SEL = "#netMask_id"              # 子网掩码
    GATEWAY_SEL = "#defaultNet"             # 默认网关
    MAC_SEL = "#maaddr"                      # MAC（只读）
    FIRST_DNS_SEL = "#firstDNS"              # 首选DNS
    LAST_DNS_SEL = "#lastDNS"                # 备用DNS
    WIRED_SAVE_SEL = "#Network_wlsave"       # 保存

    # ---- 无线网络（#wifi_id）----
    WIFI_BOX_SEL = "#wifi_id"
    WIFI_SAVED_LIST_TAB_SEL = "#Wireless_network_save_list_head"   # “已保存列表”页签
    WIFI_ENABLE_SEL = "#autowifi_primary"        # 启用开关
    WIFI_MODE_SEL = "#wifiMode_id"                # 无线模式：0=station 1=ap2.4g
    ESSID_SEL = "#ess_id"                         # ESSID
    WIFI_FIND_SEL = "#findid"                     # 查找
    WIFI_ENCRYPTION_SEL = "#EncryptionMode_id"     # 加密模式 none/WPAPSK-TKIP/WPAPSK-AES/WPA2PSK-*
    WIFI_KEY_SEL = "#webkey"                      # 密码
    WIFI_EYE_SEL = "#net_eye"                      # 密码可见切换
    WIFI_AUTO_IP_SEL = "#autoIP_primary"          # 自动获取IP
    WIFI_IP_SEL = "#wifiip_address"
    WIFI_MASK_SEL = "#sonMac"
    WIFI_GATEWAY_SEL = "#wguan"
    WIFI_DNS_SEL = "#dnsOnlion_id"
    WIFI_STATUS_SEL = "#ConnectionStatus"         # 连接状态（只读）
    WIFI_STATUS_REFRESH_SEL = "#wifi_status"       # 刷新
    WIFI_CHANGE_ENABLE_SEL = "#wifi_change_primary"       # WIFI切换启用
    WIFI_CHANGE_WEAK_SEL = "#wifi_change_range_input1"    # 信号弱于阈值(%)
    WIFI_CHANGE_STRONG_SEL = "#wifi_change_range_input2"  # 切换目标阈值(%)
    WIFI_SAVE_SEL = "#Wireless_network_body .saveBtn"            # 主面板保存（wifi_id 内重名，按容器区分）
    WIFI_LIST_SAVE_SEL = "#Wireless_network_save_list_body .saveBtn"    # 已保存列表-保存
    WIFI_LIST_DELETE_SEL = "#Wireless_network_save_list_body .clearBtn"  # 已保存列表-删除

    # ---- 蜂窝网络（#right_4gContent_id，SIM1/SIM2 两栏）----
    CELLULAR_BOX_SEL = "#right_4gContent_id"
    SIM1_ENABLE_SEL = "#switch_mobile_network"     # SIM1 启用网络
    SIM1_RAT_SEL = "#dial_status_type1_id"         # 无线接入技术：0自动 1仅5G SA 2仅5G NSA 3仅4G
    SIM1_DIAL_STATUS_SEL = "#dial_status_id"       # 拨号状态（只读）
    SIM1_SIM_STATUS_SEL = "#sim_status_id"          # SIM卡状态（只读）
    SIM1_SIGNAL_SEL = "#signal_strength_id"         # 信号强度（只读）
    SIM1_IP_SEL = "#get_ip_addr_id"                 # 拨号IP（只读）
    SIM1_MODE_SEL = "#model_id"                     # 当前网络模式（只读）
    SIM1_OPERATOR_SEL = "#Network_operator_id"      # 运营商（只读）
    SIM1_IMEI_SEL = "#Network_imei_id"              # IMEI（只读）
    SIM1_APN_SEL = "#apn_id"
    SIM1_USER_SEL = "#user_id"
    SIM1_PWD_SEL = "#pwd_id"
    SIM1_PROTOCOL_SEL = "#ver_protocol"              # 验证协议：0无 1PAP 2CHAP
    SIM2_ENABLE_SEL = "#switch_mobile_network2"
    SIM2_RAT_SEL = "#dial_status_type2_id"
    SIM2_DIAL_STATUS_SEL = "#dial_status_id2"
    SIM2_SIM_STATUS_SEL = "#sim_status_id2"
    SIM2_SIGNAL_SEL = "#signal_strength_id2"
    SIM2_IP_SEL = "#get_ip_addr_id2"
    SIM2_MODE_SEL = "#model_id2"
    SIM2_OPERATOR_SEL = "#Network_operator_id2"
    SIM2_IMEI_SEL = "#Network_imei_id2"
    SIM2_APN_SEL = "#apn_id2"
    SIM2_USER_SEL = "#user_id2"
    SIM2_PWD_SEL = "#pwd_id2"
    SIM2_PROTOCOL_SEL = "#ver_protocol2"
    CELLULAR_REFRESH_SEL = "#Network_4g_refresh"    # 刷新
    CELLULAR_SAVE_SEL = "#Network_4g_save"           # 保存

    # ---- 网络端口（#port_id）----
    PORT_BOX_SEL = "#port_id"
    TCP_PORT_SEL = "#tcpPort_id"
    WEB_PORT_SEL = "#webPort_id"
    RTSP_PORT_SEL = "#rtspConfirm"
    HTTPS_PORT_SEL = "#https_port_id"
    PHONE_PORT_SEL = "#PhotoPort_id"                 # 手机端口（隐藏）
    PORT_SAVE_SEL = "#port_save"

    # ---- 网络优先级（#net_priority_id）----
    PRIORITY_BOX_SEL = "#net_priority_id"
    PRIORITY_SEL = "#Network_priority_id"   # 0自动选择 1仅蜂窝 2仅网线 3仅WiFi
    CURR_NET_SEL = "#curr_net_val"          # 当前网络（只读）
    PRIORITY_REFRESH_SEL = "#priority_refresh"
    PRIORITY_SAVE_SEL = "#priority_save"

    # ---- 云服务（#yunfuwu_id，侧栏入口已屏蔽，面板保留）----
    CLOUD_BOX_SEL = "#yunfuwu_id"
    CLOUD_ENABLE_SEL = "#autoCloud_primary"
    CLOUD_SERVER_SEL = "#cloudAddr"            # 服务器（只读）
    P2P_ID_SEL = "#p2p_id"                      # P2P ID（只读）
    CLOUD_NAME_SEL = "#yunDomain_id"           # 名称
    CLOUD_NEW_DOMAIN_SEL = "#nDomainName"       # 域名（只读）
    CLOUD_INTERVAL_SEL = "#CloudUpdateInterval_id"   # 更新周期 30s~2h
    CLOUD_STATUS_SEL = "#p2pStatus_id"          # 状态（只读）
    CLOUD_QR_SEL = "#code"                      # P2P 二维码
    CLOUD_APP_QR_SEL = "#code1"                 # APP 下载二维码
    CLOUD_SAVE_SEL = "#colud_save"

    # ---- 邮件设置（#myEmail_id）----
    EMAIL_BOX_SEL = "#myEmail_id"
    EMAIL_ENABLE_SEL = "#autoEmail_primary"    # 启用
    EMAIL_USER_SEL = "#email_Nameid"           # 用户名
    EMAIL_PWD_SEL = "#ePassword"               # 密码/授权码
    EMAIL_SERVER_SEL = "#email_serverid"       # SMTP服务器
    EMAIL_PORT_SEL = "#email_PortId"           # SMTP端口
    EMAIL_SSL_SEL = "#SSLEmail_primary"        # SSL加密开关
    EMAIL_SENDER_SEL = "#TheSender_id"         # 发件人
    EMAIL_RECIPIENT_SEL = "#TheRcipient_id"    # 收件人
    EMAIL_CC_SEL = "#CcEmail_id"               # 抄送
    EMAIL_BCC_SEL = "#BccEmail_id"             # 密送
    EMAIL_ATTACH_SEL = "#autoEmailadd_primary"  # 附加图片开关
    EMAIL_TEST_SEL = "#test_email"              # 测试
    EMAIL_SAVE_SEL = "#email_save"              # 保存
    EMAIL_TIP_TESTING_SEL = "#Network_Tips_testing"      # 测试中提示
    EMAIL_TIP_SUCCESS_SEL = "#Network_Tips_test_success"  # 成功提示
    EMAIL_TIP_ERROR_SEL = "#Network_Tips_test_error"       # 失败提示

    # ---- 有线设置 ----
    def set_wired_network(self, ip: str, netmask: str, gateway: str,
                          dns1: str, dns2: str = "", auto_ip: bool = False) -> None:
        """设置有线网络参数并保存。"""
        with self.action_mark(f"net.set_wired:{ip}"):
            self.toggle_fields({self.AUTO_GET_IP_SEL: auto_ip})
            self.fill_fields({
                self.IP_SEL: ip, self.NETMASK_SEL: netmask,
                self.GATEWAY_SEL: gateway, self.FIRST_DNS_SEL: dns1,
                self.LAST_DNS_SEL: dns2,
            })
            self.click(self.WIRED_SAVE_SEL)

    def save_wired(self) -> None:
        """仅点击有线设置保存。"""
        with self.action_mark("net.save_wired"):
            self.click(self.WIRED_SAVE_SEL)

    # ---- 无线网络 ----
    def set_wifi(self, essid: str, key: str, encryption: str = "8",
                 mode: str = "0", auto_ip: bool = True) -> None:
        """设置无线网络参数（默认 WPA2PSK-AES）并保存。"""
        with self.action_mark(f"net.set_wifi:{essid}"):
            self.toggle_fields({self.WIFI_ENABLE_SEL: True,
                                self.WIFI_AUTO_IP_SEL: auto_ip})
            self.select_option(self.WIFI_MODE_SEL, mode)
            self.fill(self.ESSID_SEL, essid)
            self.select_option(self.WIFI_ENCRYPTION_SEL, encryption)
            self.fill(self.WIFI_KEY_SEL, key)
            self.click(self.WIFI_SAVE_SEL)

    def find_wifi(self) -> None:
        """按 ESSID 查找无线网络。"""
        with self.action_mark("net.find_wifi"):
            self.click(self.WIFI_FIND_SEL)

    def refresh_wifi_status(self) -> None:
        """刷新无线连接状态。"""
        with self.action_mark("net.refresh_wifi_status"):
            self.click(self.WIFI_STATUS_REFRESH_SEL)

    def open_saved_list(self) -> None:
        """打开“已保存列表”页签。"""
        with self.action_mark("net.open_saved_list"):
            self.click(self.WIFI_SAVED_LIST_TAB_SEL)

    def save_wifi_list(self) -> None:
        """已保存列表-保存。"""
        with self.action_mark("net.save_wifi_list"):
            self.click(self.WIFI_LIST_SAVE_SEL)

    def delete_wifi_list(self) -> None:
        """已保存列表-删除。"""
        with self.action_mark("net.delete_wifi_list"):
            self.click(self.WIFI_LIST_DELETE_SEL)

    # ---- 蜂窝网络 ----
    def set_cellular(self, sim: int = 1, apn: str = "", user: str = "",
                     pwd: str = "", protocol: str = "0", rat: str = "0") -> None:
        """设置蜂窝网络配置参数（sim=1/2）并保存。"""
        prefix = "" if sim == 1 else "2"
        fields = {
            f"#apn_id{prefix}": apn,
            f"#user_id{prefix}": user,
            f"#pwd_id{prefix}": pwd,
        }
        with self.action_mark(f"net.set_cellular:sim{sim}"):
            self.select_option(f"#dial_status_type{sim}_id", rat)
            self.fill_fields(fields)
            self.select_option(f"#ver_protocol{prefix}", protocol)
            self.click(self.CELLULAR_SAVE_SEL)

    def save_cellular(self) -> None:
        """仅点击蜂窝网络保存。"""
        with self.action_mark("net.save_cellular"):
            self.click(self.CELLULAR_SAVE_SEL)

    def refresh_cellular(self) -> None:
        """刷新蜂窝网络状态。"""
        with self.action_mark("net.refresh_cellular"):
            self.click(self.CELLULAR_REFRESH_SEL)

    # ---- 网络端口 ----
    def set_ports(self, tcp: str, web: str, rtsp: str, https: str) -> None:
        """设置网络端口并保存。"""
        with self.action_mark("net.set_ports"):
            self.fill_fields({
                self.TCP_PORT_SEL: tcp, self.WEB_PORT_SEL: web,
                self.RTSP_PORT_SEL: rtsp, self.HTTPS_PORT_SEL: https,
            })
            self.click(self.PORT_SAVE_SEL)

    # ---- 网络优先级 ----
    def set_priority(self, priority: str) -> None:
        """设置网络优先级（0自动/1仅蜂窝/2仅网线/3仅WiFi）并保存。"""
        with self.action_mark(f"net.set_priority:{priority}"):
            self.select_option(self.PRIORITY_SEL, priority)
            self.click(self.PRIORITY_SAVE_SEL)

    def refresh_priority(self) -> None:
        """刷新网络优先级状态。"""
        with self.action_mark("net.refresh_priority"):
            self.click(self.PRIORITY_REFRESH_SEL)

    # ---- 云服务 ----
    def save_cloud(self) -> None:
        """保存云服务设置。"""
        with self.action_mark("net.save_cloud"):
            self.click(self.CLOUD_SAVE_SEL)

    # ---- 邮件 ----
    def set_email(self, user: str, pwd: str, server: str, port: str,
                  sender: str, recipient: str, ssl: bool = True) -> None:
        """设置邮件参数（不点击测试）。"""
        with self.action_mark(f"net.set_email:{sender}->{recipient}"):
            self.toggle_fields({self.EMAIL_ENABLE_SEL: True, self.EMAIL_SSL_SEL: ssl})
            self.fill_fields({
                self.EMAIL_USER_SEL: user, self.EMAIL_PWD_SEL: pwd,
                self.EMAIL_SERVER_SEL: server, self.EMAIL_PORT_SEL: port,
                self.EMAIL_SENDER_SEL: sender, self.EMAIL_RECIPIENT_SEL: recipient,
            })

    def test_email(self) -> None:
        """发送邮件测试。"""
        with self.action_mark("net.test_email"):
            self.click(self.EMAIL_TEST_SEL)

    def save_email(self) -> None:
        """保存邮件设置。"""
        with self.action_mark("net.save_email"):
            self.click(self.EMAIL_SAVE_SEL)
