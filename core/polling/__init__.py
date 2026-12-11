# -*- coding: utf-8 -*-
"""通用轮询框架：按周期检查状态，直到条件满足或超时。"""

from .base import BasePoll
from .factory import create_poll

__all__ = ["BasePoll", "create_poll"]
