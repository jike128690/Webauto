# -*- coding: utf-8 -*-
"""扩展功能定位器：dataclass 集中管理扩展面板控件。"""

from dataclasses import dataclass


@dataclass
class ExtendControl:
    """扩展功能面板各控件定位器。"""

    tab: str = "扩展功能"
    icon_3d: str = ".icon_3D"
    icon_area_focus: str = ".icon_Area_focus"
    icon_zone_exposure: str = ".icon_Zone_exposure"
    auto_scan: str = ".auto-scan"
    func_voice: str = ".func_voice"
