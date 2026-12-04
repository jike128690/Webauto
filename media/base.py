# -*- coding: utf-8 -*-
"""帧源抽象：Frame 数据模型 + FrameSource 采集协议。"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Frame:
    """一帧采集：图像 + 采集时间戳（毫秒，与动作打标同一时钟）。"""

    timestamp_ms: float
    image: np.ndarray
    source: str = ""


class FrameSource(ABC):
    """帧源协议：start/stop 控制采集，capture 取一帧。

    实现可按流媒体类型扩展：页面截图序列（PoC）、canvas 抓帧、
    RTSP/WebRTC 拉流等；时间戳必须在 capture() 内部现场采集，
    保证与动作时间戳可对齐。采集失败时抛异常（由用例层留证处理）。
    """

    @abstractmethod
    def start(self) -> None:
        """开始/初始化采集资源。"""

    @abstractmethod
    def stop(self) -> None:
        """停止并释放采集资源。"""

    @abstractmethod
    def capture(self) -> Frame:
        """采集一帧（阻塞直到取到帧）。"""
