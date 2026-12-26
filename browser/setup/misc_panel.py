# -*- coding: utf-8 -*-
"""其他面板组件：蓝牙/加热设置/测温设置/系统信息（定位 + 交互）。

对应侧栏“蓝牙设置”“其他设置”“测温设置”“系统信息”各菜单面板。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class MiscPanel(BaseComponent, FormOpsMixin):
    """杂项面板：蓝牙设置 / 加热设置 / 测温设置（含热点跟踪） / 系统信息。"""

    # ================= 蓝牙设置（#bluetooth_id）=================
    BLUETOOTH_BOX_SEL = "#bluetooth_id"
    BLUETOOTH_ENABLE_SEL = "#bluetooth_Enable_primary"
    BLUETOOTH_ON_SEL = "#bluetooth_Enable_button"     # 开启蓝牙
    BLUETOOTH_OFF_SEL = "#bluetooth_close_button"     # 关闭蓝牙
    BLUETOOTH_SCAN_ON_SEL = "#bluetooth_Scan_ON_button"    # 开启扫描
    BLUETOOTH_SCAN_OFF_SEL = "#bluetooth_Scan_OFF_button"  # 关闭扫描
    BLUETOOTH_REFRESH_SEL = "#bluetooth_Refresh_button"   # 刷新
    BLUETOOTH_PAIRING_SEL = "#bluetooth_pairing_button"   # 配对
    BLUETOOTH_DEL_SEL = "#bluetooth_del_button"           # 取消配对
    BLUETOOTH_LINK_SEL = "#bluetooth_link_button"         # 连接设备
    BLUETOOTH_UNLINK_SEL = "#bluetooth_unlink_button"     # 断开连接

    # ================= 加热设置（#system_heating_setup_module）=================
    HEATING_BOX_SEL = "#system_heating_setup_module"
    HEATING_AUTO_SEL = "#system_turn_auto_heat_select"      # 自动加热
    HEATING_SINGLE_SEL = "#system_Single_Heating_select"   # 单次加热

    # ================= 测温设置（#temp_set_box）=================
    TEMP_BOX_SEL = "#temp_set_box"
    TEMP_AREA_SEL = "#TempDe_select_area"          # 测温区域选择
    TEMP_POINT_ENABLE_SEL = "#TempDe_point_primary"  # 点测温开关
    TEMP_ENABLE_SEL = "#TempDe_primary"            # 区域测温开关
    TEMP_VALUE_SEL = "#TempDe_input"               # 温度值
    TEMP_SAVE_SEL = "#TempDe_save"                 # 保存
    TEMP_PREVIEW_VLC_SEL = "#vlcTempDe"            # 测温预览 VLC
    TEMP_PREVIEW_CANVAS_SEL = "#canvas_TempDe"     # 测温预览 canvas
    TEMP_TRACK_ENABLE_SEL = "#temp_track_primary"  # 热点跟踪开关（#temp_track_body）
    TEMP_TRACK_TIME_SEL = "#temp_track_input"      # 跟踪时间
    TEMP_TRACK_SAVE_SEL = "#temp_track_save"

    # ================= 系统信息（#information_id，全部只读）=================
    INFO_BOX_SEL = "#information_id"
    INFO_SERIAL_SEL = "#Serial_number_input"        # 序列号
    INFO_OCX_VERSION_SEL = "#ocx_version"            # 插件版本
    INFO_SERVER_VERSION_SEL = "#ServerVersion_id"    # 服务版本
    INFO_HARDWARE_SEL = "#hardwareVersion_id"       # 硬件版本
    INFO_AF_VERSION_SEL = "#SysInfo_Af_version_id"   # 自动聚焦版本
    INFO_POWER_VERSION_SEL = "#SysInfo_Power_version_id"  # 电源版本
    INFO_PTZ_VERSION_SEL = "#SysInfo_PTZ_version_id"      # 云台版本
    INFO_SERIAL2_SEL = "#serial_Number"             # 序列号2
    INFO_BUILD_SEL = "#Setupinformation_id"         # 编译信息（x2 重名，读取第一个）
    INFO_MODEL_SEL = "#Model_number_id"             # 型号

    # ---- 蓝牙 ----
    def bluetooth_on(self) -> None:
        """开启蓝牙。"""
        with self.action_mark("misc.bluetooth_on"):
            self.click(self.BLUETOOTH_ON_SEL)

    def bluetooth_off(self) -> None:
        """关闭蓝牙。"""
        with self.action_mark("misc.bluetooth_off"):
            self.click(self.BLUETOOTH_OFF_SEL)

    def bluetooth_scan_on(self) -> None:
        """开启蓝牙扫描。"""
        with self.action_mark("misc.bluetooth_scan_on"):
            self.click(self.BLUETOOTH_SCAN_ON_SEL)

    def bluetooth_scan_off(self) -> None:
        """关闭蓝牙扫描。"""
        with self.action_mark("misc.bluetooth_scan_off"):
            self.click(self.BLUETOOTH_SCAN_OFF_SEL)

    def bluetooth_refresh(self) -> None:
        """刷新蓝牙列表。"""
        with self.action_mark("misc.bluetooth_refresh"):
            self.click(self.BLUETOOTH_REFRESH_SEL)

    def bluetooth_pair(self) -> None:
        """配对选中蓝牙设备。"""
        with self.action_mark("misc.bluetooth_pair"):
            self.click(self.BLUETOOTH_PAIRING_SEL)

    def bluetooth_unpair(self) -> None:
        """取消配对。"""
        with self.action_mark("misc.bluetooth_unpair"):
            self.click(self.BLUETOOTH_DEL_SEL)

    def bluetooth_connect(self) -> None:
        """连接选中蓝牙设备。"""
        with self.action_mark("misc.bluetooth_connect"):
            self.click(self.BLUETOOTH_LINK_SEL)

    def bluetooth_disconnect(self) -> None:
        """断开蓝牙连接。"""
        with self.action_mark("misc.bluetooth_disconnect"):
            self.click(self.BLUETOOTH_UNLINK_SEL)

    # ---- 加热 ----
    def set_auto_heating(self, mode: str) -> None:
        """设置自动加热模式。"""
        with self.action_mark(f"misc.set_auto_heating:{mode}"):
            self.select_option(self.HEATING_AUTO_SEL, mode)

    def single_heating(self, mode: str) -> None:
        """设置单次加热。"""
        with self.action_mark(f"misc.single_heating:{mode}"):
            self.select_option(self.HEATING_SINGLE_SEL, mode)

    # ---- 测温 ----
    def set_temp_area(self, area: str, on: bool, value: str) -> None:
        """设置测温区域（area 为 option 值）并保存。"""
        with self.action_mark(f"misc.set_temp_area:{area},{value}"):
            self.select_option(self.TEMP_AREA_SEL, area)
            self.toggle_fields({self.TEMP_ENABLE_SEL: on})
            self.fill(self.TEMP_VALUE_SEL, value)
            self.click(self.TEMP_SAVE_SEL)

    def set_temp_point(self, on: bool) -> None:
        """开关点测温并保存。"""
        with self.action_mark(f"misc.set_temp_point:{on}"):
            self.toggle_fields({self.TEMP_POINT_ENABLE_SEL: on})
            self.click(self.TEMP_SAVE_SEL)

    def set_temp_track(self, on: bool, track_time: str) -> None:
        """设置热点跟踪并保存。"""
        with self.action_mark(f"misc.set_temp_track:{on},{track_time}"):
            self.toggle_fields({self.TEMP_TRACK_ENABLE_SEL: on})
            self.fill(self.TEMP_TRACK_TIME_SEL, track_time)
            self.click(self.TEMP_TRACK_SAVE_SEL)

    # ---- 系统信息（只读取）----
    def get_serial_number(self) -> str:
        """读取设备序列号。"""
        return self.page.locator(self.INFO_SERIAL_SEL).input_value()

    def get_server_version(self) -> str:
        """读取服务版本号。"""
        return self.page.locator(self.INFO_SERVER_VERSION_SEL).input_value()

    def get_hardware_version(self) -> str:
        """读取硬件版本号。"""
        return self.page.locator(self.INFO_HARDWARE_SEL).input_value()

    def get_ptz_version(self) -> str:
        """读取云台版本号。"""
        return self.page.locator(self.INFO_PTZ_VERSION_SEL).input_value()
