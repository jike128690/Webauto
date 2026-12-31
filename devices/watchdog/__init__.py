# -*- coding: utf-8 -*-
"""预览看门狗：页面通道常驻监控 + RTSP 流信息交叉诊断，页面无图（连续 2 窗口）停止测试。

组成：
    StopController   BRT 触发 <-> 主线程消费的停止标志
    PreviewFramePoller   页面通道常驻采样（宿主 BRT loop）
    PreviewWatchdog  20s 窗口判定 + 交叉诊断（RTSP 数据取自 devices/rtsp）+ 证据归档
    WatchdogService   总装（conftest 一行起停）
"""

from .frame_pollers import PreviewFramePoller
from .stop_controller import StopController
from .watchdog import PreviewWatchdog, WatchdogVerdict
from .service import WatchdogService

__all__ = [
    "PreviewFramePoller",
    "PreviewWatchdog",
    "StopController",
    "WatchdogService",
    "WatchdogVerdict",
]
