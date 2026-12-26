# -*- coding: utf-8 -*-
"""其他设置面板组件：串口网络/VISCA/国标文件/远程扫描/组播/VPN（定位 + 交互）。

对应侧栏“网络设置 -> 其他设置”（#network_others）；远程扫描与预览页重名，
选择器按设置页容器区分。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class OthersPanel(BaseComponent, FormOpsMixin):
    """其他设置：串口 / VISCA / 国标文件服务器 / 远程扫描 / 组播 / VPN 客户端。"""

    # ---- 串口网络（#uart_network_id）----
    UART_ENABLE_SEL = "#uart_network_primary"
    UART_PORT_SEL = "#uart_network_port_id"       # 端口
    UART_SPEED_SEL = "#uart_network_select_id"     # 串口参数下拉
    UART_SAVE_SEL = "#save_uart_network"

    # ---- VISCA 网络（#visca_network_id）----
    VISCA_UDP_ENABLE_SEL = "#visca_UDP_primary"
    VISCA_UDP_PORT_SEL = "#visca_UDP_port_id"
    VISCA_TCP_ENABLE_SEL = "#visca_TCP_primary"
    VISCA_TCP_PORT_SEL = "#visca_TCP_port_id"
    VISCA_SONY_ENABLE_SEL = "#visca_SONY_primary"
    VISCA_SAVE_SEL = "#save_visca_network"

    # ---- 国标文件服务器（#bl_cgi_id）----
    GB_FILE_IP_SEL = "#GBFIleIP_id"
    GB_FILE_PORT_SEL = "#GBFIlePort_id"
    GB_FILE_SAVE_SEL = "#save_bl_cgi"

    # ---- 远程扫描（#remote_scan_id，与预览页重名 -> 按设置页容器区分）----
    REMOTE_SCAN_BOX_SEL = "#remoteconfig_centent #remote_scan_id"
    REMOTE_SCAN_START_SEL = "#remoteconfig_centent #remote_scan_start_id"
    REMOTE_SCAN_STOP_SEL = "#remoteconfig_centent #remote_scan_stop_id"
    REMOTE_SCAN_EXPORT_SEL = "#remoteconfig_centent #remote_scan_export"

    # ---- 组播配置（#Multicast_config_id）----
    MULTICAST_ENABLE_SEL = "#Multicast_config_primary"
    MULTICAST_ADDR_SEL = "#Multicast_config_address_id"
    MULTICAST_PORT_SEL = "#Multicast_config_port_id"
    MULTICAST_STREAM_SEL = "#Multicast_config_select_id"   # 码流
    MULTICAST_SAVE_SEL = "#save_Multicast_config"

    # ---- VPN 客户端（#vpn_client_body_id）----
    VPN_PROTOCOL_SEL = "#vpn_client_protocol_select"        # 协议选择
    VPN_ENABLE_SEL = "#vpn_client_primary"                  # 启用开关
    VPN_IP_SEL = "#vpn_client_ip_val"                       # VPN IP
    VPN_USER_SEL = "#vpn_client_Username_val"
    VPN_PWD_SEL = "#vpn_client_Password_val"
    VPN_SERVER_ADDR_SEL = "#vpn_client_VPNServerIpAddress_val"   # VPN服务器地址
    VPN_AUTH_METHOD_SEL = "#vpn_client_Auth_Method_val"     # 认证方式
    VPN_ENCRYPTION_SEL = "#vpn_client_Encryption_val"       # 加密方式
    VPN_MRU_SEL = "#vpn_client_MRU_val"
    VPN_MTU_SEL = "#vpn_client_MTU_val"
    VPN_KEY_EXCHANGE_SEL = "#vpn_client_KeyExchange_val"    # 密钥交换
    VPN_PSK_SEL = "#vpn_client_PSK_val"                     # 预共享密钥
    VPN_IKE_AUTH_SEL = "#vpn_client_IKE_Auth_val"
    VPN_IKE_DH_GROUP_SEL = "#vpn_client_IKE_DH_Group_val"
    VPN_IKE_ENCRYPTION_SEL = "#vpn_client_IKE_Encryption_val"
    VPN_ESP_ENCRYPTION_SEL = "#vpn_client_ESP_Encryption_val"
    VPN_ESP_AUTH_SEL = "#vpn_client_ESP_Auth_val"
    VPN_ESP_DH_SEL = "#vpn_client_ESP_DH_val"
    VPN_STATE_SEL = "#vpn_client_state_val"                 # VPN状态（只读）
    VPN_FILE_DELETE_SEL = "#file_list_del"                  # 证书列表-删除
    VPN_FILE_SAVE_SEL = "#file_list_save_val"                # 证书文件选择
    VPN_REFRESH_SEL = "#vpn_client_refresh"
    VPN_SAVE_SEL = "#save_vpn_client"
    VPN_LOG_DELETE_SEL = "#vpn_log_del"      # VPN日志-清空
    VPN_LOG_REFRESH_SEL = "#vpn_log_refresh"  # VPN日志-刷新
    VPN_LOG_BOX_SEL = "#vpn_log_show_box"     # VPN日志内容（textarea）

    # ---- 串口网络 ----
    def set_uart(self, port: str, speed: str, on: bool = True) -> None:
        """设置串口网络参数并保存。"""
        with self.action_mark(f"others.set_uart:{port}"):
            self.toggle_fields({self.UART_ENABLE_SEL: on})
            self.fill(self.UART_PORT_SEL, port)
            self.select_option(self.UART_SPEED_SEL, speed)
            self.click(self.UART_SAVE_SEL)

    # ---- VISCA ----
    def set_visca(self, udp: bool = True, tcp: bool = False, sony: bool = False) -> None:
        """设置 VISCA 网络各通道开关并保存。"""
        with self.action_mark("others.set_visca"):
            self.toggle_fields({self.VISCA_UDP_ENABLE_SEL: udp,
                                self.VISCA_TCP_ENABLE_SEL: tcp,
                                self.VISCA_SONY_ENABLE_SEL: sony})
            self.click(self.VISCA_SAVE_SEL)

    # ---- 国标文件服务器 ----
    def set_gb_file_server(self, ip: str, port: str) -> None:
        """设置国标文件服务器并保存。"""
        with self.action_mark(f"others.set_gb_file:{ip}:{port}"):
            self.fill_fields({self.GB_FILE_IP_SEL: ip, self.GB_FILE_PORT_SEL: port})
            self.click(self.GB_FILE_SAVE_SEL)

    # ---- 远程扫描 ----
    def remote_scan_start(self) -> None:
        """开始远程扫描。"""
        with self.action_mark("others.remote_scan_start"):
            self.click(self.REMOTE_SCAN_START_SEL)

    def remote_scan_stop(self) -> None:
        """停止远程扫描。"""
        with self.action_mark("others.remote_scan_stop"):
            self.click(self.REMOTE_SCAN_STOP_SEL)

    def remote_scan_export(self) -> None:
        """导出扫描数据。"""
        with self.action_mark("others.remote_scan_export"):
            self.click(self.REMOTE_SCAN_EXPORT_SEL)

    # ---- 组播 ----
    def set_multicast(self, addr: str, port: str, stream: str = "0") -> None:
        """设置组播并保存。"""
        with self.action_mark(f"others.set_multicast:{addr}:{port}"):
            self.toggle_fields({self.MULTICAST_ENABLE_SEL: True})
            self.fill_fields({self.MULTICAST_ADDR_SEL: addr,
                              self.MULTICAST_PORT_SEL: port})
            self.select_option(self.MULTICAST_STREAM_SEL, stream)
            self.click(self.MULTICAST_SAVE_SEL)

    # ---- VPN ----
    def set_vpn(self, protocol: str, server_addr: str, user: str, pwd: str,
                psk: str = "") -> None:
        """设置 VPN 客户端基本参数并保存。"""
        with self.action_mark(f"others.set_vpn:{protocol}"):
            self.select_option(self.VPN_PROTOCOL_SEL, protocol)
            self.toggle_fields({self.VPN_ENABLE_SEL: True})
            self.fill_fields({
                self.VPN_SERVER_ADDR_SEL: server_addr,
                self.VPN_USER_SEL: user, self.VPN_PWD_SEL: pwd,
            })
            if psk:
                self.fill(self.VPN_PSK_SEL, psk)
            self.click(self.VPN_SAVE_SEL)

    def refresh_vpn(self) -> None:
        """刷新 VPN 状态。"""
        with self.action_mark("others.refresh_vpn"):
            self.click(self.VPN_REFRESH_SEL)

    def clear_vpn_log(self) -> None:
        """清空 VPN 日志。"""
        with self.action_mark("others.clear_vpn_log"):
            self.click(self.VPN_LOG_DELETE_SEL)

    def refresh_vpn_log(self) -> None:
        """刷新 VPN 日志。"""
        with self.action_mark("others.refresh_vpn_log"):
            self.click(self.VPN_LOG_REFRESH_SEL)
