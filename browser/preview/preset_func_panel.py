# -*- coding: utf-8 -*-
"""预置位/巡航/扫描功能面板组件：三页签 + 巡航设置 + 扫描设置（定位 + 交互）。"""

from ..base_component import BaseComponent


class PresetFuncPanel(BaseComponent):
    """预置位/巡航/扫描：#preset_func_box 三页签及其行内操作。"""

    # ---- 定位器：页签 ----
    BOX_SEL = "#preset_func_box"
    PRESET_TAB_SEL = "#preset_point_icon"   # “预置位”页签
    CURISE_TAB_SEL = "#curise_point_icon"   # “巡航”页签
    SCAN_TAB_SEL = "#scan_point_icon"       # “扫描”页签

    # ---- 预置位 ----
    PRESET_TABLE_SEL = "#preset_point_tab"  # 预置位表格（行由 JS 动态生成）

    # ---- 巡航路线（每行图标）----
    ROUTE_PLAY_SEL = "#curise_route_tab .curise_play_icon"   # 巡航路线1 播放
    ROUTE_STOP_SEL = "#curise_route_tab .curise_stop_icon"   # 巡航路线1 停止
    ROUTE_SET_SEL = "#curise_route_tab .curise_set_icon"     # 巡航路线1 设置（展开巡航设置）

    # ---- 巡航设置（#curise_setPoint_body）----
    SETPOINT_BODY_SEL = "#curise_setPoint_body"
    CURISE_ADD_SEL = "#curise_add_icon"        # 添加预置点
    CURISE_DEL_SEL = "#curise_del_icon"        # 删除预置点
    CURISE_UP_SEL = "#curise_up_icon"          # 上移
    CURISE_DOWN_SEL = "#curise_down_icon"      # 下移
    CURISE_OK_SEL = "#curise_OK_btn"            # 确认
    CURISE_CANCEL_SEL = "#curise_cancel_btn"    # 取消

    # ---- 扫描（#scan_point_body）----
    SCAN_PLAY_SEL = "#scan_point_tab .scan_play_icon"     # 播放
    SCAN_STOP_SEL = "#scan_point_tab .scan_stop_icon"     # 停止（默认隐藏）
    SCAN_START_SEL = "#scan_point_tab .scan_start_icon"   # 设置起点
    SCAN_END_SEL = "#scan_point_tab .scan_end_icon"       # 设置终点
    SCAN_SPEED_SEL = "#scan_point_tab .scan_speed_icon"   # 速度设置（展开速度/停留时间）
    SCAN_SPEED_SELECT_SEL = "#scan_speed_input .scan_select_td"  # 速度下拉（0/1/2）
    SCAN_STAY_TIME_SEL = "#scan_time_input .scan_input_td"        # 停留时间（秒）
    SCAN_OK_SEL = "#scan_OK_btn"              # 确认
    SCAN_CANCEL_SEL = "#scan_cancel_btn"      # 取消

    _TAB_SEL = {"preset": PRESET_TAB_SEL, "curise": CURISE_TAB_SEL,
                "scan": SCAN_TAB_SEL}

    def switch_tab(self, tab: str = "preset") -> None:
        """切换功能页签（preset/curise/scan）。"""
        with self.action_mark(f"preset_func.tab:{tab}"):
            self.click(self._TAB_SEL[tab])

    # ---- 巡航路线 ----
    def route_play(self, route: int = 1) -> None:
        """播放巡航路线。"""
        with self.action_mark(f"preset_func.route_play:{route}"):
            self.click(self.ROUTE_PLAY_SEL)

    def route_stop(self, route: int = 1) -> None:
        """停止巡航路线。"""
        with self.action_mark(f"preset_func.route_stop:{route}"):
            self.click(self.ROUTE_STOP_SEL)

    def open_route_set(self, route: int = 1) -> None:
        """打开巡航设置（点击路线行的设置图标）。"""
        with self.action_mark(f"preset_func.route_set:{route}"):
            self.click(self.ROUTE_SET_SEL)

    # ---- 巡航设置 ----
    def cruise_add(self) -> None:
        """巡航设置-添加预置点。"""
        with self.action_mark("preset_func.cruise_add"):
            self.click(self.CURISE_ADD_SEL)

    def cruise_del(self) -> None:
        """巡航设置-删除预置点。"""
        with self.action_mark("preset_func.cruise_del"):
            self.click(self.CURISE_DEL_SEL)

    def cruise_up(self) -> None:
        """巡航设置-上移。"""
        with self.action_mark("preset_func.cruise_up"):
            self.click(self.CURISE_UP_SEL)

    def cruise_down(self) -> None:
        """巡航设置-下移。"""
        with self.action_mark("preset_func.cruise_down"):
            self.click(self.CURISE_DOWN_SEL)

    def cruise_confirm(self) -> None:
        """巡航设置-确认。"""
        with self.action_mark("preset_func.cruise_confirm"):
            self.click(self.CURISE_OK_SEL)

    def cruise_cancel(self) -> None:
        """巡航设置-取消。"""
        with self.action_mark("preset_func.cruise_cancel"):
            self.click(self.CURISE_CANCEL_SEL)

    # ---- 扫描 ----
    def scan_play(self) -> None:
        """扫描-播放。"""
        with self.action_mark("preset_func.scan_play"):
            self.click(self.SCAN_PLAY_SEL)

    def scan_stop(self) -> None:
        """扫描-停止（按钮默认隐藏，停止后才显示）。"""
        with self.action_mark("preset_func.scan_stop"):
            self.click(self.SCAN_STOP_SEL)

    def scan_set_start(self) -> None:
        """扫描-设置起点。"""
        with self.action_mark("preset_func.scan_set_start"):
            self.click(self.SCAN_START_SEL)

    def scan_set_end(self) -> None:
        """扫描-设置终点。"""
        with self.action_mark("preset_func.scan_set_end"):
            self.click(self.SCAN_END_SEL)

    def open_scan_speed(self) -> None:
        """扫描-打开速度/停留时间设置。"""
        with self.action_mark("preset_func.scan_speed_open"):
            self.click(self.SCAN_SPEED_SEL)

    def set_scan_speed(self, speed: str, stay_seconds: str) -> None:
        """扫描-设置速度（0/1/2）与停留时间（秒）并确认。"""
        with self.action_mark(f"preset_func.scan_speed:{speed}"):
            self.click(self.SCAN_SPEED_SEL)
            self.select_option(self.SCAN_SPEED_SELECT_SEL, speed)
            self.fill(self.SCAN_STAY_TIME_SEL, stay_seconds)
            self.click(self.SCAN_OK_SEL)

    def scan_confirm(self) -> None:
        """扫描-确认。"""
        with self.action_mark("preset_func.scan_confirm"):
            self.click(self.SCAN_OK_SEL)

    def scan_cancel(self) -> None:
        """扫描-取消。"""
        with self.action_mark("preset_func.scan_cancel"):
            self.click(self.SCAN_CANCEL_SEL)
