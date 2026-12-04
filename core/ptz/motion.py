# -*- coding: utf-8 -*-
"""云台停止/收敛判定：结合移动状态字段或连续采样变化量收敛。"""

import time
from collections.abc import Callable, Sequence

from .position import PtzPosition


def is_converged(samples: Sequence[PtzPosition], *,
                 eps_deg: float = 0.1, count: int = 3) -> bool:
    """判断最近 count 次相邻采样变化量是否全部收敛到 eps_deg 以内。"""
    if len(samples) < count + 1:
        return False
    for prev, cur in zip(samples[-count - 1:], samples[-count:]):
        if prev.diff(cur).magnitude_deg > eps_deg:
            return False
    return True


def wait_until_stopped(query: Callable[[], PtzPosition], *,
                       interval_ms: int = 500, timeout_ms: int = 15000,
                       eps_deg: float = 0.1, count: int = 3
                       ) -> list[PtzPosition]:
    """轮询 query 直到云台停止（连续 count 次采样收敛），返回采样序列。

    超时未停止抛 TimeoutError；接口/网络异常由 query 侧自行包装处理。
    """
    samples: list[PtzPosition] = []
    deadline = time.monotonic() + timeout_ms / 1000
    while time.monotonic() < deadline:
        samples.append(query())
        if is_converged(samples, eps_deg=eps_deg, count=count):
            return samples
        time.sleep(interval_ms / 1000)
    last = samples[-1] if samples else "无采样"
    raise TimeoutError(f"云台 {timeout_ms}ms 内未停止（最近采样: {last}）")
