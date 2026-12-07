# -*- coding: utf-8 -*-
"""云台停止/收敛判定：连续采样位移收敛（环绕感知）。

静止判定用“环绕最短路径”的相邻位移，跨越 0°/330° 边界时不会误判为大幅移动。
"""

import time
from collections.abc import Callable, Sequence

from .kinematics import PtzKinematics, PtzPosition


def is_converged(samples: Sequence[PtzPosition], *,
                 eps_deg: float = 0.1, count: int = 3,
                 kinematics: PtzKinematics | None = None) -> bool:
    """判断最近 count 次相邻采样是否全部收敛到 eps_deg 以内。"""
    if len(samples) < count + 1:
        return False
    k = kinematics or PtzKinematics()
    for prev, cur in zip(samples[-count - 1:], samples[-count:]):
        if k.displacement_deg(prev, cur) > eps_deg:
            return False
    return True


def wait_until_stopped(query: Callable[[], PtzPosition], *,
                       interval_ms: int = 500, timeout_ms: int = 15000,
                       eps_deg: float = 0.1, count: int = 3,
                       kinematics: PtzKinematics | None = None
                       ) -> list[PtzPosition]:
    """轮询 query 直到云台停止（连续 count 次采样收敛），返回采样序列。

    超时未停止抛 TimeoutError；接口/网络异常由 query 侧自行包装处理。
    """
    k = kinematics or PtzKinematics()
    samples: list[PtzPosition] = []
    deadline = time.monotonic() + timeout_ms / 1000
    while time.monotonic() < deadline:
        samples.append(query())
        if is_converged(samples, eps_deg=eps_deg, count=count, kinematics=k):
            return samples
        time.sleep(interval_ms / 1000)
    last = k.describe(samples[-1]) if samples else "无采样"
    raise TimeoutError(f"云台 {timeout_ms}ms 内未停止（最近采样: {last}）")
