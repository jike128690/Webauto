# -*- coding: utf-8 -*-
"""速度滑块组件：云台速度面板的打开/读取/拖动调速（定位 + 交互知识）。"""

from ..base_component import BaseComponent


class SpeedSlider(BaseComponent):
    """云台速度滑块：范围 1~8，支持来回拖动与按档调节。"""

    # ---- 定位器 ----
    SPEED_BTN_SEL = "#ptzspeed"                            # “速度”按钮（打开速度面板）
    SLIDER_HANDLE_SEL = "#horizontal_slider .ui-slider-handle"  # 滑块
    SLIDER_VAL_SEL = "#horizontal_slider_val"             # 速度值显示

    MAX_SPEED = 8
    MIN_SPEED = 1

    def speed(self) -> int:
        """读取当前速度值。"""
        return int(self.text(self.SLIDER_VAL_SEL))

    def speed_panel(self, rounds: int = 2) -> None:
        """打开速度面板，按住滑块左右来回滑动，模拟拖动调速。

        滑动规则：
          1. 速度范围 1~8（MAX_SPEED=8 最大、MIN_SPEED=1 最小）；
          2. 滑动前先读取当前速度值（SLIDER_VAL_SEL 显示的数值）；
          3. 未达 8 才向右拖 10px（加速），拖后实时读取新速度值；
          4. 未达 1 才向左拖 10px（减速），拖后实时读取新速度值；
          5. 速度=8 时只能向左滑，速度=1 时只能向右滑，2~7 可来回。

        参数:
          rounds: 左右来回滑动的趟数（每趟 = 一次向右 + 一次向左），默认 2 趟。
        """
        with self.action_mark("speed.drag_panel"):
            self.click(self.SPEED_BTN_SEL)   # 点击“速度”打开速度面板
            handle = self.page.locator(self.SLIDER_HANDLE_SEL)
            box = handle.bounding_box()      # 滑块位置与尺寸
            cx = box["x"] + box["width"] / 2
            cy = box["y"] + box["height"] / 2
            speed = self.speed()             # 滑动前先读取当前速度值
            self.page.mouse.move(cx, cy)
            self.page.mouse.down()           # 按住左键（抓住滑块）
            for _ in range(rounds):
                if speed < type(self).MAX_SPEED:
                    self.page.mouse.move(cx + 10, cy, steps=5)   # 向右拖 10px
                    speed = self.speed()
                if speed > type(self).MIN_SPEED:
                    self.page.mouse.move(cx - 10, cy, steps=5)   # 向左拖 10px
                    speed = self.speed()
            self.page.mouse.up()             # 松开左键（放下滑块）

    def _handle_center(self) -> tuple[float, float]:
        """打开速度面板，返回滑块中心坐标。"""
        self.click(self.SPEED_BTN_SEL)
        box = self.page.locator(self.SLIDER_HANDLE_SEL).bounding_box()
        return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

    def increase(self, amount: int = 1) -> None:
        """增大云台速度（每档向右拖 10px，最多到 8）。"""
        with self.action_mark("speed.increase"):
            cx, cy = self._handle_center()
            self.page.mouse.move(cx, cy)
            self.page.mouse.down()
            for _ in range(amount):
                if self.speed() >= type(self).MAX_SPEED:
                    break
                cx += 10
                self.page.mouse.move(cx, cy, steps=5)
            self.page.mouse.up()

    def decrease(self, amount: int = 1) -> None:
        """减小云台速度（每档向左拖 10px，最少到 1）。"""
        with self.action_mark("speed.decrease"):
            cx, cy = self._handle_center()
            self.page.mouse.move(cx, cy)
            self.page.mouse.down()
            for _ in range(amount):
                if self.speed() <= type(self).MIN_SPEED:
                    break
                cx -= 10
                self.page.mouse.move(cx, cy, steps=5)
            self.page.mouse.up()

    def set(self, target: int) -> None:
        """调整云台速度到目标值（1~8），微调直到一致。"""
        target = min(max(target, type(self).MIN_SPEED), type(self).MAX_SPEED)
        with self.action_mark(f"speed.set:{target}"):
            cx, cy = self._handle_center()
            speed = self.speed()
            self.page.mouse.move(cx, cy)
            self.page.mouse.down()
            for _ in range(16):
                if speed == target:
                    break
                cx += 10 if speed < target else -10
                self.page.mouse.move(cx, cy, steps=5)
                speed = self.speed()
            self.page.mouse.up()
