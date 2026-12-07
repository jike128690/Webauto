# -*- coding: utf-8 -*-
"""视频流/图像采集接入层：按流媒体类型扩展 FrameSource 实现。"""

from .base import Frame, FrameSource
from .rtsp_source import RtspFrameSource
from .screenshot_source import ScreenshotFrameSource

__all__ = ["Frame", "FrameSource", "RtspFrameSource", "ScreenshotFrameSource"]
