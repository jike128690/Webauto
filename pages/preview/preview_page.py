# -*- coding: utf-8 -*-
"""实时预览页页面对象。"""

from time import sleep

from ..base_page import BasePage
from .extend_control import ExtendControl
from .ptz_control import PTZControl
from .tool_box import ToolBox
from config.logger import logger

class PreviewPage(BasePage):
    """实时预览视图。"""

    ptz_control : PTZControl = PTZControl()
    extend_control : ExtendControl = ExtendControl()
    tool_box : ToolBox = ToolBox()
    open_left : str = "#open_left"
    close_left : str = "#close_left"
    
    _PTZ_DIR = {
        "up": "ptz_up", "rightup": "ptz_right_up", "right": "ptz_right",
        "rightdown": "ptz_right_down", "down": "ptz_down",
        "leftdown": "ptz_left_down", "left": "ptz_left", "leftup": "ptz_left_up",
    }
    MAX_SPEED = 8
    MIN_SPEED = 1
    _VIDEO_SIZE = {"fit": "fit_window", "default": "default_scale", "original": "original"}
    _STREAM = {"main": "main_stream", "sub": "sub_stream"}

    def open(self) -> None:
        """点击导航进入本视图。"""
        self.page.get_by_role("link", name="预览", description="实时预览监控画面").click()
        self.wait_ready()


    def ptz_move(self, direction: str, count: int = 1) -> None:
        """云台方向移动。"""
        sel = getattr(self.ptz_control, self._PTZ_DIR[direction])
        self.click(sel, click_count=count)

    def ptz_move_and_hold(self, direction: str, duration_ms: int = 3000) -> None:
        """云台方向移动并按住指定毫秒。"""
        sel = getattr(self.ptz_control, self._PTZ_DIR[direction])
        self.press_and_hold(sel, duration_ms=duration_ms)

    def ptz_press_all(self, duration_ms: int = 3000) -> None:
        """依次长按全部方向键。"""
        for attr in self._PTZ_DIR.values():
            self.press_and_hold(getattr(self.ptz_control, attr), duration_ms=duration_ms)
            logger.info(f"云台 {attr}键 长按 {duration_ms/1000} 秒")
            sleep(duration_ms / 1000)  # 每个方向按住后停顿一段时间

    def ptz_zoom(self, amount: int = 1) -> None:
        """云台变倍（正=放大，负=缩小）。"""
        self.page.get_by_text(self.ptz_control.zoom_tab, exact=True).click()
        sel = self.ptz_control.ptz_zoom_add if amount > 0 else self.ptz_control.ptz_zoom_sub
        self.click(sel, click_count=abs(amount))

    def ptz_focus(self, amount: int = 1) -> None:
        """云台聚焦（正=近焦，负=远焦）。"""
        self.click(self.ptz_control.focus_label)
        sel = self.ptz_control.ptz_focus_add if amount > 0 else self.ptz_control.ptz_focus_sub
        self.click(sel, click_count=abs(amount))

    def ptz_iris(self, amount: int = 1) -> None:
        """云台光圈（正=增大，负=减小）。"""
        self.page.get_by_text(self.ptz_control.iris_tab, exact=True).click()
        sel = self.ptz_control.ptz_iris_add if amount > 0 else self.ptz_control.ptz_iris_sub
        self.click(sel, click_count=abs(amount))

    
    def get_ptz_speed(self) -> int:
        """获取云台速度值。"""
        val = self.text(self.ptz_control.slider_val)
        return int(val)

    def ptz_speed_panel(self, rounds: int = 2) -> None:
        """
        打开云台速度面板，按住速度滑块左右来回滑动，模拟拖动调速。

        滑动规则：
          1. 云台速度范围 1~8（MAX_SPEED=8 最大、MIN_SPEED=1 最小）；
          2. 滑动前先读取当前速度值（slider_val 显示的数值）；
          3. 每次向右滑（增大速度）后实时读取新速度值：
             - 速度已到 8（最大）时停止向右，防止越界；
             - 速度未到 8 才允许继续向右滑；
          4. 每次向左滑（减小速度）后实时读取新速度值：
             - 速度已到 1（最小）时停止向左；
             - 速度未到 1 才允许继续向左滑；
          5. 因此速度=8 时只能向左滑，速度=1 时只能向右滑，
             2~7 之间可左右来回滑动。

        参数:
          rounds: 左右来回滑动的趟数（每趟 = 一次向右 + 一次向左），默认 2 趟。

        实现说明:
          - slider_handle: 速度条滑块（#horizontal_slider .ui-slider-handle）；
          - bounding_box() 取滑块中心坐标，作为鼠标按下与拖动的起点；
          - mouse.down() 按住滑块后，用 mouse.move(±50px, steps=5)
            平滑拖动，steps 让鼠标按 5 小步移动（更接近真实拖动）；
          - 最后 mouse.up() 松开滑块结束拖动。
        """
        self.click(self.ptz_control.ptz_speed)   # 点击"速度"打开速度面板
        handle = self.page.locator(self.ptz_control.slider_handle)  # 定位滑块
        box = handle.bounding_box()              # 获取滑块在页面上的位置与尺寸
        cx = box["x"] + box["width"] / 2         # 滑块中心 X 坐标
        cy = box["y"] + box["height"] / 2        # 滑块中心 Y 坐标
        speed = self.get_ptz_speed()             # 滑动前先读取当前速度值
        self.page.mouse.move(cx, cy)             # 鼠标移动到滑块中心
        self.page.mouse.down()                   # 按住左键（抓住滑块）
        for _ in range(rounds):                  # 按指定趟数来回滑动
            if speed < type(self).MAX_SPEED:     # 未达最大速度 8，允许向右
                self.page.mouse.move(cx + 10, cy, steps=5)   # 向右拖动 50px（加速）
                speed = self.get_ptz_speed()     # 拖动后实时读取新速度值
            if speed > type(self).MIN_SPEED:     # 未达最小速度 1，允许向左
                self.page.mouse.move(cx - 10, cy, steps=5)   # 向左拖动 50px（减速）
                speed = self.get_ptz_speed()     # 拖动后实时读取新速度值
        self.page.mouse.up()                     # 松开左键（放下滑块）

    def _speed_handle(self) -> tuple[float, float]:
        """打开速度面板，返回滑块中心坐标。"""
        self.click(self.ptz_control.ptz_speed)
        box = self.page.locator(self.ptz_control.slider_handle).bounding_box()
        return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

    def increase_speed(self, amount: int = 1) -> None:
        """增大云台速度（每档向右拖 10px，最多到 8）。"""
        cx, cy = self._speed_handle()
        self.page.mouse.move(cx, cy)
        self.page.mouse.down()
        for _ in range(amount):
            if self.get_ptz_speed() >= type(self).MAX_SPEED:
                break
            cx += 10
            self.page.mouse.move(cx, cy, steps=5)
        self.page.mouse.up()

    def decrease_speed(self, amount: int = 1) -> None:
        """减小云台速度（每档向左拖 10px，最少到 1）。"""
        cx, cy = self._speed_handle()
        self.page.mouse.move(cx, cy)
        self.page.mouse.down()
        for _ in range(amount):
            if self.get_ptz_speed() <= type(self).MIN_SPEED:
                break
            cx -= 10
            self.page.mouse.move(cx, cy, steps=5)
        self.page.mouse.up()

    def set_speed(self, target: int) -> None:
        """调整云台速度到目标值（1~8），微调直到一致。"""
        target = min(max(target, type(self).MIN_SPEED), type(self).MAX_SPEED)
        cx, cy = self._speed_handle()
        speed = self.get_ptz_speed()
        self.page.mouse.move(cx, cy)
        self.page.mouse.down()
        for _ in range(16):
            if speed == target:
                break
            cx += 10 if speed < target else -10
            self.page.mouse.move(cx, cy, steps=5)
            speed = self.get_ptz_speed()
        self.page.mouse.up()

    def preset_set(self, index: str) -> None:
        """设置预置点。"""
        self.page.get_by_role("link", name=self.ptz_control.preset_label).click()
        self.click(self.ptz_control.prepoint)
        self.fill(self.ptz_control.prepoint, index)
        self.page.get_by_title(self.ptz_control.preset_set_title).click()

    def preset_call(self, index: str) -> None:
        """调用预置点。"""
        self.page.get_by_role("link", name=self.ptz_control.preset_label).click()
        self.click(self.ptz_control.prepoint)
        self.fill(self.ptz_control.prepoint, index)
        self.page.get_by_title(self.ptz_control.preset_call_title).click()

    def open_extend(self) -> None:
        """打开扩展功能面板。"""
        self.page.get_by_text(self.extend_control.tab, exact=True).click()

    def extend_3d(self) -> None:
        """3D 定位。"""
        self.click(self.extend_control.icon_3d)

    def extend_area_focus(self) -> None:
        """区域聚焦。"""
        self.click(self.extend_control.icon_area_focus)

    def extend_zone_exposure(self) -> None:
        """区域曝光。"""
        self.click(self.extend_control.icon_zone_exposure)

    def extend_auto_scan(self) -> None:
        """自动扫描。"""
        self.click(self.extend_control.auto_scan)

    def extend_voice(self) -> None:
        """语音对讲。"""
        self.click(self.extend_control.func_voice)

    def video_size(self, mode: str = "fit") -> None:
        """切换画面尺寸（fit/default/original）。"""
        self.click(getattr(self.tool_box, self._VIDEO_SIZE[mode]))

    def video_switch_stream(self, stream: str = "main") -> None:
        """切换码流（main/sub）。"""
        self.click(getattr(self.tool_box, self._STREAM[stream]))

    def video_fullscreen(self) -> None:
        """全屏。"""
        self.click(self.tool_box.fullscreen)

    def video_eleczoom(self) -> None:
        """局部放大。"""
        self.click(self.tool_box.eleczoom)

    def video_voice(self) -> None:
        """开关声音。"""
        self.click(self.tool_box.voice)

    def video_record(self) -> None:
        """手动录像。"""
        self.click(self.tool_box.record)

    def video_snap(self) -> None:
        """抓图。"""
        self.click(self.tool_box.snap)

    def open_left(self) -> None:
        """打开左侧栏。"""
        self.click("#open_left")

    def close_left(self) -> None:
        """关闭左侧栏。"""
        self.click("#close_left")

    def video_draw_box(self, from_ratio: tuple[float, float] = (0.25, 0.25),
                       to_ratio: tuple[float, float] = (0.75, 0.75)) -> None:
        """在播放画面按住画框（起点拖对角到终点后松开）。"""
        box = self.page.locator(self.tool_box.player_screen).bounding_box()
        x1 = box["x"] + box["width"] * from_ratio[0]
        y1 = box["y"] + box["height"] * from_ratio[1]
        x2 = box["x"] + box["width"] * to_ratio[0]
        y2 = box["y"] + box["height"] * to_ratio[1]
        self.page.mouse.move(x1, y1)
        self.page.mouse.down()
        self.page.mouse.move(x2, y2, steps=10)
        self.page.mouse.up()
