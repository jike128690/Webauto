# -*- coding: utf-8 -*-
"""业务轮询器：组合 client 采样与 core 判定的具体状态轮询。"""

from .ptz_poll import PtzStoppedPoll

__all__ = ["PtzStoppedPoll"]
