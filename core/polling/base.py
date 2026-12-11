# -*- coding: utf-8 -*-
"""轮询器基类：run() 按周期驱动 check()，条件满足返回 True，超时抛 TimeoutError。"""

import asyncio
from abc import ABC, abstractmethod


class BasePoll(ABC):
    """轮询器基类：子类实现 check()，调用 run() 完成一次完整轮询。

    interval/timeout 单位为**秒**；
    run() 首轮立即 check（不等待一个周期），条件满足即返回 True，
    超时抛 TimeoutError（业务上下文由调用方补充）。
    """

    def __init__(self, interval: float = 0.5, timeout: float = 30):
        """interval=轮询周期（秒），timeout=轮询总超时（秒）。"""
        self.interval = interval
        self.timeout = timeout

    @abstractmethod
    async def check(self) -> bool:
        """检查目标状态是否满足条件。"""
        pass

    async def run(self) -> bool:
        """驱动轮询：条件满足返回 True，超时抛 TimeoutError。"""
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self.timeout

        while loop.time() < deadline:
            if await self.check():
                return True

            await asyncio.sleep(self.interval)

        raise TimeoutError("轮询超时")
