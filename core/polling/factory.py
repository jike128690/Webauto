# -*- coding: utf-8 -*-
"""轮询工厂：按业务名创建轮询器（新增轮询器在此登记）。

具体轮询器在函数内延迟导入：core.polling 不在模块级依赖上层模块，
也避免“必须先导入 polls 才能用工厂”的隐性顺序要求。
"""

from .base import BasePoll


def create_poll(name: str, **kwargs) -> BasePoll:
    """按业务名创建轮询器实例，参数透传给轮询器构造器。"""
    if name == "ptz_stopped":
        from polls.ptz_poll import PtzStoppedPoll
        return PtzStoppedPoll(**kwargs)
    raise ValueError(f"未知轮询器: {name}")
