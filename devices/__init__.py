# -*- coding: utf-8 -*-
"""设备域适配层：把 core/polling 的通用采样机制落到具体设备接口（client/）。
每个设备域一个子包，本层不承载业务判定（判定在 consumers/）。"""
from .rtsp import (RtspInfoStaleError, RtspInfoStore, RtspStreamInfo,
                   RtspStreamPoller)
from .web_preview import (PreviewFrameHealth, PreviewFrameStaleError,
                          PreviewFrameStore, WebPreviewPoller)

__all__ = ["PreviewFrameHealth", "PreviewFrameStaleError", "PreviewFrameStore",
           "RtspInfoStaleError", "RtspInfoStore", "RtspStreamInfo",
           "RtspStreamPoller", "WebPreviewPoller"]
