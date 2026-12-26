# -*- coding: utf-8 -*-
"""云台面板组件：方向移动、变倍/聚焦/光圈、预置位（定位 + 交互知识）。

原 PTZControl 定位器 dataclass 并入本类（定位与操作同处），
方向 -> 选择器改为直查表，去掉 direction->attr->getattr 三层间接。
"""

from config.logger import logger

from ..base_component import BaseComponent


class PTZPanel(BaseComponent):
    """云台面板：方向键 + 变倍/聚焦/光圈标签页 + 预置位。"""

    # ---- 定位器 ----
    PTZ_ID_SEL = "#yun_id"
    PTZ_UP_SEL = "#ptzup"
    PTZ_RIGHT_UP_SEL = "#ptzrightup"
    PTZ_RIGHT_SEL = "#ptz_right"
    PTZ_RIGHT_DOWN_SEL = "#ptzrightdown"
    PTZ_DOWN_SEL = "#ptzdown"
    PTZ_LEFT_DOWN_SEL = "#ptzleftdown"
    PTZ_LEFT_SEL = "#ptzleft"
    PTZ_LEFT_UP_SEL = "#ptzleftup"
    ZOOM_TAB_SEL = "#zoomlbl"          # “变倍/Zoom”页签（跨语言稳定 id）
    PTZ_ZOOM_ADD_SEL = "#ptz_zoomAdd"
    PTZ_ZOOM_SUB_SEL = "#ptz_zoomSub"
    FOCUS_LABEL_SEL = "#focuslbl"
    PTZ_FOCUS_ADD_SEL = "#ptz_focusAdd"
    PTZ_FOCUS_SUB_SEL = "#ptz_focusSub"
    IRIS_TAB_SEL = "#irislbl"          # “光圈/Iris”页签（跨语言稳定 id）
    PTZ_IRIS_ADD_SEL = "#ptz_irisAdd"
    PTZ_IRIS_SUB_SEL = "#ptz_irisSub"
    PRESET_LABEL_SEL = "#prepointlbl"  # “预置位/Preset”标签（跨语言稳定 id）
    PREPOINT_SEL = "#prepoint"
    PRESET_CALL_SEL = "#prepoint_call"  # 调用预置点按钮（title 仅是悬浮提示，id 才稳定）
    PRESET_SET_SEL = "#prepoint_set"    # 设置预置点按钮（同上）
    # ---- 巡航（#advanced_ul2，默认隐藏）----
    CRUISE_LABEL_SEL = "#cruisePathlbl"   # “巡航”标签
    CRUISE_INPUT_SEL = "#cruise"
    CRUISE_SET_SEL = "#cruise_set"        # 调用巡航路径
    CRUISE_STOP_SEL = "#cruise_stop"      # 停止巡航路径
    # ---- 云台中心自动巡航（与各迷你云台重名，按主云台容器区分）----
    AUTO_CRUISE_SEL = "#PTZCtrlLayer #autocruise"

    # 方向 -> 选择器直查表
    _DIR_SEL = {
        "up": PTZ_UP_SEL, "rightup": PTZ_RIGHT_UP_SEL,
        "right": PTZ_RIGHT_SEL, "rightdown": PTZ_RIGHT_DOWN_SEL,
        "down": PTZ_DOWN_SEL, "leftdown": PTZ_LEFT_DOWN_SEL,
        "left": PTZ_LEFT_SEL, "leftup": PTZ_LEFT_UP_SEL,
    }
    #: 合法方向名（供用例遍历）
    DIRECTIONS = tuple(_DIR_SEL)

    def move(self, direction: str, count: int = 1) -> None:
        """云台方向移动（连点 count 次）。"""
        with self.action_mark(f"ptz.move:{direction}"):
            self.click(self._DIR_SEL[direction], click_count=count)

    def move_and_hold(self, direction: str, duration_ms: int = 3000) -> None:
        """云台方向移动并按住指定毫秒。"""
        with self.action_mark(f"ptz.move_hold:{direction}"):
            self.press_and_hold(self._DIR_SEL[direction], duration_ms=duration_ms)

    def press_all(self, duration_ms: int = 3000) -> None:
        """依次长按全部方向键。"""
        for direction, sel in self._DIR_SEL.items():
            with self.action_mark(f"ptz.press_all:{direction}"):
                self.press_and_hold(sel, duration_ms=duration_ms)
            logger.info(f"云台 {direction} 方向键长按 {duration_ms/1000} 秒")
            self.page.wait_for_timeout(duration_ms)

    def zoom(self, amount: int = 1) -> None:
        """云台变倍（正=放大，负=缩小）。"""
        sel = self.PTZ_ZOOM_ADD_SEL if amount > 0 else self.PTZ_ZOOM_SUB_SEL
        with self.action_mark(f"ptz.zoom:{amount:+d}"):
            self.click(self.ZOOM_TAB_SEL)
            self.click(sel, click_count=abs(amount))

    def hold_zoom(self, duration_ms: int, *, out: bool = True) -> None:
        """长按变倍指定毫秒（默认缩小；按住前确保“变倍”页签已选中）。"""
        sel = self.PTZ_ZOOM_SUB_SEL if out else self.PTZ_ZOOM_ADD_SEL
        with self.action_mark("ptz.hold_zoom"):
            self.click(self.ZOOM_TAB_SEL)
            self.press_and_hold(sel, duration_ms=duration_ms)

    def focus(self, amount: int = 1) -> None:
        """云台聚焦（正=近焦，负=远焦）。"""
        sel = self.PTZ_FOCUS_ADD_SEL if amount > 0 else self.PTZ_FOCUS_SUB_SEL
        with self.action_mark(f"ptz.focus:{amount:+d}"):
            self.click(self.FOCUS_LABEL_SEL)
            self.click(sel, click_count=abs(amount))

    def iris(self, amount: int = 1) -> None:
        """云台光圈（正=增大，负=减小）。"""
        sel = self.PTZ_IRIS_ADD_SEL if amount > 0 else self.PTZ_IRIS_SUB_SEL
        with self.action_mark(f"ptz.iris:{amount:+d}"):
            self.click(self.IRIS_TAB_SEL)
            self.click(sel, click_count=abs(amount))

    def preset_set(self, index: str) -> None:
        """设置预置点。"""
        with self.action_mark(f"ptz.preset_set:{index}"):
            self.click(self.PRESET_LABEL_SEL)
            self.click(self.PREPOINT_SEL)
            self.fill(self.PREPOINT_SEL, index)
            self.click(self.PRESET_SET_SEL)

    def preset_call(self, index: str) -> None:
        """调用预置点。"""
        with self.action_mark(f"ptz.preset_call:{index}"):
            self.click(self.PRESET_LABEL_SEL)
            self.click(self.PREPOINT_SEL)
            self.fill(self.PREPOINT_SEL, index)
            self.click(self.PRESET_CALL_SEL)

    # ---- 巡航 ----
    def auto_cruise(self) -> None:
        """云台中心键：启动/停止自动巡航。"""
        with self.action_mark("ptz.auto_cruise"):
            self.click(self.AUTO_CRUISE_SEL)

    def cruise_call(self, index: str) -> None:
        """调用巡航路径（面板默认隐藏，设备启用巡航时可见）。"""
        with self.action_mark(f"ptz.cruise_call:{index}"):
            self.click(self.CRUISE_LABEL_SEL)
            self.click(self.CRUISE_INPUT_SEL)
            self.fill(self.CRUISE_INPUT_SEL, index)
            self.click(self.CRUISE_SET_SEL)

    def cruise_stop(self) -> None:
        """停止巡航路径。"""
        with self.action_mark("ptz.cruise_stop"):
            self.click(self.CRUISE_LABEL_SEL)
            self.click(self.CRUISE_STOP_SEL)
