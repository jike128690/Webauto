# -*- coding: utf-8 -*-
"""热成像模块组件：图像/菜单/区域/聚焦/OSD/热成像控制（定位 + 交互）。

涵盖 #thrm_box 内的 thrm_pic_page / ZS_pic_page / thrm_home_page /
zs_thrm_home_page / zs_thrm_pic_page / thrm_region_page / thrm_focus_page，
以及 #cloud_OSD_switch_box 与 #infrared_image_ctrl_nav_id。
注意：#thrm_func_Enter 在两个菜单面板中重名，选择器按父容器区分。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class ThermalPanel(BaseComponent, FormOpsMixin):
    """热成像模块：热成像页可见的图像调节、菜单控制与区域/聚焦操作。"""

    # ---- 图像（#thrm_pic_page）----
    THRM_PIC_PAGE_SEL = "#thrm_pic_page"
    THRM_DDE_SEL = "#yun_module_dde_select_id"          # DDE 档位下拉
    THRM_PSEUDO_SEL = "#yun_module_pseudo_color_select"  # 伪彩（0白热/1黑热/2铁红/3反铁红/4彩虹）
    THRM_FREEZE_SEL = "#thrm_pic_page #thrm_func_Freezing"   # 图像冻结
    THRM_SHUTTER_SEL = "#thrm_pic_page #thrm_func_Shutter"   # 打档

    # ---- 图像（#ZS_pic_page）----
    ZS_PIC_PAGE_SEL = "#ZS_pic_page"
    ZS_DDE_SEL = "#ZS_dde_select_id"                    # DDE（DDE1~DDE10）
    ZS_PSEUDO_SEL = "#ZS_pseudo_color_select"           # 伪彩（白热/黑热/彩虹/铁红/熔岩…13 种）
    ZS_NOISE_SLIDER_SEL = "#ZS_noiseReduction_slider"   # 降噪滑条
    ZS_NOISE_VAL_SEL = "#ZS_noiseReduction_val"
    ZS_CONTRAST_SLIDER_SEL = "#ZS_contrast_slider"      # 对比度滑条
    ZS_CONTRAST_VAL_SEL = "#ZS_contrast_val"
    ZS_BRIGHTNESS_SLIDER_SEL = "#ZS_brightness_slider"  # 亮度滑条
    ZS_BRIGHTNESS_VAL_SEL = "#ZS_brightness_val"
    ZS_SAVE_SEL = "#ZS_func_save"                       # 保存
    ZS_FREEZE_SEL = "#ZS_func_Freezing"                 # 图像冻结
    ZS_SHUTTER_SEL = "#ZS_func_Shutter"                 # 快门校正

    # ---- 菜单（#thrm_home_page，机芯菜单导航）----
    THRM_MENU_PAGE_SEL = "#thrm_home_page"
    THRM_MENU_LEFT_SEL = "#thrm_control_left1"
    THRM_MENU_UP_SEL = "#thrm_control_top1"
    THRM_MENU_DOWN_SEL = "#thrm_control_bottom1"
    THRM_MENU_RIGHT_SEL = "#thrm_control_right1"
    THRM_MENU_ENTER_SEL = "#thrm_home_page #thrm_func_Enter"   # 确认（重名，按容器区分）
    THRM_MENU_CANCEL_SEL = "#thrm_func_Cancel"                  # 取消

    # ---- 菜单控制（#zs_thrm_home_page，ZS 机芯）----
    ZS_MENU_PAGE_SEL = "#zs_thrm_home_page"
    ZS_MENU_SWITCH_SEL = "#zs_thrm_switch"               # 主菜单开关
    ZS_MENU_LEFT_SEL = "#zs_thrm_control_left"
    ZS_MENU_UP_SEL = "#zs_thrm_control_top"
    ZS_MENU_DOWN_SEL = "#zs_thrm_control_bottom"
    ZS_MENU_RIGHT_SEL = "#zs_thrm_control_right"
    ZS_MENU_ENTER_SEL = "#zs_thrm_home_page #thrm_func_Enter"   # 确认
    ZS_MENU_LONG_ENTER_SEL = "#thrm_func_crowCertainty"         # 长确认

    # ---- 图像控制（#zs_thrm_pic_page）----
    ZS_CTRL_PAGE_SEL = "#zs_thrm_pic_page"
    ZS_AUTO_FOCUS_SEL = "#thrm_func_autoFocus"         # 自动聚焦
    ZS_NEXT_COLOR_SEL = "#thrm_func_nextColor"         # 伪彩切换
    ZS_WHITEHOT_SEL = "#thrm_func_oneClickWhiteHot"   # 一键白热
    ZS_ZERO_SHUTTER_SEL = "#thrm_func_shuttercorr"    # 调零打档

    # ---- 区域（#thrm_region_page）----
    REGION_PAGE_SEL = "#thrm_region_page"
    REGION_LEFT_SEL = "#thrm_control_left2"
    REGION_UP_SEL = "#thrm_control_top2"
    REGION_DOWN_SEL = "#thrm_control_bottom2"
    REGION_RIGHT_SEL = "#thrm_control_right2"
    REGION_ENLARGE_SEL = "#thrm_func_Enlarge"   # 放大
    REGION_REDUCE_SEL = "#thrm_func_Reduce"     # 缩小

    # ---- 聚焦（#thrm_focus_page）----
    FOCUS_PAGE_SEL = "#thrm_focus_page"
    FOCUS_MODE_SEL = "#yun_focus_module_select_id"   # 0=手动 1=半自动
    ONE_PUSH_FOCUS_SEL = "#thrm_func_focus"          # 一键聚焦

    # ---- OSD 开关 ----
    OSD_SWITCH_SEL = "#cloud_OSD_switch"   # OSD 开关（默认开）

    # ---- 热成像控制（#infrared_image_ctrl_nav_id）----
    INFRARED_BOX_SEL = "#infrared_image_ctrl_nav_id"
    INFRARED_PSEUDO_SEL = "#infrared_image_pseudo_color_select_id"  # 伪彩模式
    INFRARED_FLIP_SEL = "#infrared_image_pseudo_image_flip_id"       # 画面镜像（0无/1Y/2X/3XY）
    INFRARED_DDE_SEL = "#infrared_DDE_id"                            # DDE（DDE0~DDE10）
    INFRARED_SCENE_SEL = "#infrared_SenceMode_select_id"             # 场景模式
    INFRARED_OUTLINE_SEL = "#infrared_OutlineMode_id"                # 勾边档位
    INFRARED_2DNR_SEL = "#infrared_SpatialDenoising_select_id"       # 2D 降噪
    INFRARED_3DNR_SEL = "#infrared_TemporalDenoising_id"             # 3D 降噪
    INFRARED_DETAIL_SLIDER_SEL = "#infrared_image_horizontal_slider"  # 细节增强滑条
    INFRARED_DETAIL_VAL_SEL = "#infrared_image_horizontal_slider_val"
    INFRARED_MAGNIFICATION_SEL = "#infrared_image_image_magnification_id"  # 电子放大（隐藏）
    INFRARED_SAVE_SEL = "#infrared_image_save"          # 保存
    INFRARED_SHUTTER_SEL = "#shutter_correction_button"  # 快门校正
    INFRARED_FREEZE_SEL = "#imagefreeze_button"          # 图像冻结

    # ---- 机芯菜单方向 -> 选择器直查表（thrm 菜单）----
    _MENU_DIR_SEL = {
        "left": THRM_MENU_LEFT_SEL, "up": THRM_MENU_UP_SEL,
        "down": THRM_MENU_DOWN_SEL, "right": THRM_MENU_RIGHT_SEL,
    }
    # ---- ZS 菜单方向 -> 选择器直查表 ----
    _ZS_MENU_DIR_SEL = {
        "left": ZS_MENU_LEFT_SEL, "up": ZS_MENU_UP_SEL,
        "down": ZS_MENU_DOWN_SEL, "right": ZS_MENU_RIGHT_SEL,
    }
    # ---- 区域方向 -> 选择器直查表 ----
    _REGION_DIR_SEL = {
        "left": REGION_LEFT_SEL, "up": REGION_UP_SEL,
        "down": REGION_DOWN_SEL, "right": REGION_RIGHT_SEL,
    }

    # ---- 图像（thrm_pic_page）----
    def set_thrm_image(self, dde: str, pseudo: str) -> None:
        """设置热成像图像：DDE 档位与伪彩模式。"""
        with self.action_mark(f"thermal.set_image:dde={dde},pseudo={pseudo}"):
            self.select_option(self.THRM_DDE_SEL, dde)
            self.select_option(self.THRM_PSEUDO_SEL, pseudo)

    def thrm_freeze(self) -> None:
        """热成像图像冻结。"""
        with self.action_mark("thermal.thrm_freeze"):
            self.click(self.THRM_FREEZE_SEL)

    def thrm_shutter(self) -> None:
        """热成像打档。"""
        with self.action_mark("thermal.thrm_shutter"):
            self.click(self.THRM_SHUTTER_SEL)

    # ---- 图像（ZS_pic_page）----
    def set_zs_image(self, dde: str, pseudo: str) -> None:
        """设置 ZS 图像：DDE 与伪彩。"""
        with self.action_mark(f"thermal.set_zs_image:dde={dde},pseudo={pseudo}"):
            self.select_option(self.ZS_DDE_SEL, dde)
            self.select_option(self.ZS_PSEUDO_SEL, pseudo)

    def set_zs_noise(self, ratio: float) -> None:
        """拖动 ZS 降噪滑条到指定比例（0~1）。"""
        with self.action_mark(f"thermal.set_zs_noise:{ratio:.2f}"):
            self.drag_slider(self.ZS_NOISE_SLIDER_SEL, ratio)

    def set_zs_contrast(self, ratio: float) -> None:
        """拖动 ZS 对比度滑条到指定比例（0~1）。"""
        with self.action_mark(f"thermal.set_zs_contrast:{ratio:.2f}"):
            self.drag_slider(self.ZS_CONTRAST_SLIDER_SEL, ratio)

    def set_zs_brightness(self, ratio: float) -> None:
        """拖动 ZS 亮度滑条到指定比例（0~1）。"""
        with self.action_mark(f"thermal.set_zs_brightness:{ratio:.2f}"):
            self.drag_slider(self.ZS_BRIGHTNESS_SLIDER_SEL, ratio)

    def zs_save(self) -> None:
        """保存 ZS 图像设置。"""
        with self.action_mark("thermal.zs_save"):
            self.click(self.ZS_SAVE_SEL)

    def zs_freeze(self) -> None:
        """ZS 图像冻结。"""
        with self.action_mark("thermal.zs_freeze"):
            self.click(self.ZS_FREEZE_SEL)

    def zs_shutter(self) -> None:
        """ZS 快门校正。"""
        with self.action_mark("thermal.zs_shutter"):
            self.click(self.ZS_SHUTTER_SEL)

    # ---- 机芯菜单（thrm_home_page）----
    def menu_nav(self, direction: str, count: int = 1) -> None:
        """机芯菜单方向键（left/up/down/right，连点 count 次）。"""
        with self.action_mark(f"thermal.menu_nav:{direction}x{count}"):
            self.click(self._MENU_DIR_SEL[direction], click_count=count)

    def menu_enter(self) -> None:
        """机芯菜单确认。"""
        with self.action_mark("thermal.menu_enter"):
            self.click(self.THRM_MENU_ENTER_SEL)

    def menu_cancel(self) -> None:
        """机芯菜单取消。"""
        with self.action_mark("thermal.menu_cancel"):
            self.click(self.THRM_MENU_CANCEL_SEL)

    # ---- 机芯菜单控制（zs_thrm_home_page）----
    def zs_menu_toggle(self, on: bool = True) -> None:
        """打开/关闭 ZS 主菜单。"""
        with self.action_mark(f"thermal.zs_menu_toggle:{on}"):
            (self.check if on else self.uncheck)(self.ZS_MENU_SWITCH_SEL)

    def zs_menu_nav(self, direction: str, count: int = 1) -> None:
        """ZS 菜单方向键（left/up/down/right，连点 count 次）。"""
        with self.action_mark(f"thermal.zs_menu_nav:{direction}x{count}"):
            self.click(self._ZS_MENU_DIR_SEL[direction], click_count=count)

    def zs_menu_enter(self) -> None:
        """ZS 菜单确认。"""
        with self.action_mark("thermal.zs_menu_enter"):
            self.click(self.ZS_MENU_ENTER_SEL)

    def zs_menu_long_enter(self) -> None:
        """ZS 菜单长确认。"""
        with self.action_mark("thermal.zs_menu_long_enter"):
            self.click(self.ZS_MENU_LONG_ENTER_SEL)

    # ---- 图像控制（zs_thrm_pic_page）----
    def zs_auto_focus(self) -> None:
        """自动聚焦。"""
        with self.action_mark("thermal.zs_auto_focus"):
            self.click(self.ZS_AUTO_FOCUS_SEL)

    def zs_next_color(self) -> None:
        """伪彩切换（循环切换下一种伪彩）。"""
        with self.action_mark("thermal.zs_next_color"):
            self.click(self.ZS_NEXT_COLOR_SEL)

    def zs_one_click_whitehot(self) -> None:
        """一键白热。"""
        with self.action_mark("thermal.zs_whitehot"):
            self.click(self.ZS_WHITEHOT_SEL)

    def zs_zero_shutter(self) -> None:
        """调零打档。"""
        with self.action_mark("thermal.zs_zero_shutter"):
            self.click(self.ZS_ZERO_SHUTTER_SEL)

    # ---- 区域（thrm_region_page）----
    def region_nav(self, direction: str, count: int = 1) -> None:
        """区域方向键（left/up/down/right，连点 count 次）。"""
        with self.action_mark(f"thermal.region_nav:{direction}x{count}"):
            self.click(self._REGION_DIR_SEL[direction], click_count=count)

    def region_enlarge(self) -> None:
        """区域放大。"""
        with self.action_mark("thermal.region_enlarge"):
            self.click(self.REGION_ENLARGE_SEL)

    def region_reduce(self) -> None:
        """区域缩小。"""
        with self.action_mark("thermal.region_reduce"):
            self.click(self.REGION_REDUCE_SEL)

    # ---- 聚焦（thrm_focus_page）----
    def set_focus_mode(self, mode: str) -> None:
        """聚焦模式（0=手动 1=半自动）。"""
        with self.action_mark(f"thermal.set_focus_mode:{mode}"):
            self.select_option(self.FOCUS_MODE_SEL, mode)

    def one_push_focus(self) -> None:
        """一键聚焦。"""
        with self.action_mark("thermal.one_push_focus"):
            self.click(self.ONE_PUSH_FOCUS_SEL)

    # ---- OSD 开关 ----
    def toggle_osd(self, on: bool = True) -> None:
        """打开/关闭 OSD 叠加。"""
        with self.action_mark(f"thermal.toggle_osd:{on}"):
            (self.check if on else self.uncheck)(self.OSD_SWITCH_SEL)

    # ---- 热成像控制（infrared_image_ctrl_nav_id）----
    def set_infrared(self, pseudo: str, flip: str, dde: str,
                     scene: str, outline: str, nr2d: str, nr3d: str,
                     detail_ratio: float | None = None) -> None:
        """批量设置热成像控制参数并保存。

        各参数均传 option 的 value（如伪彩 "1"、镜像 "2"、DDE "3"…）。
        detail_ratio 传入时把细节增强滑条拖到该比例（0~1）。
        """
        with self.action_mark(f"thermal.set_infrared:{pseudo},{flip},{dde}"):
            self.select_fields({
                self.INFRARED_PSEUDO_SEL: pseudo,
                self.INFRARED_FLIP_SEL: flip,
                self.INFRARED_DDE_SEL: dde,
                self.INFRARED_SCENE_SEL: scene,
                self.INFRARED_OUTLINE_SEL: outline,
                self.INFRARED_2DNR_SEL: nr2d,
                self.INFRARED_3DNR_SEL: nr3d,
            })
            if detail_ratio is not None:
                self.drag_slider(self.INFRARED_DETAIL_SLIDER_SEL, detail_ratio)
            self.click(self.INFRARED_SAVE_SEL)

    def infrared_shutter(self) -> None:
        """热成像控制-快门校正。"""
        with self.action_mark("thermal.infrared_shutter"):
            self.click(self.INFRARED_SHUTTER_SEL)

    def infrared_freeze(self) -> None:
        """热成像控制-图像冻结。"""
        with self.action_mark("thermal.infrared_freeze"):
            self.click(self.INFRARED_FREEZE_SEL)
