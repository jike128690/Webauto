# -*- coding: utf-8 -*-
"""云台停止/收敛判定：连续采样位移收敛（环绕感知，含变倍轴）。

静止判定用“环绕最短路径”的相邻位移，跨越 0°/360° 圆边界时不会误判为大幅移动；
变倍没有环绕，按 **Z 原生增量** 是否收敛判定，避免变倍动作仍在进行时被误判为停止。
"""

import time
from collections.abc import Callable, Sequence

from .kinematics import PtzKinematics, PtzPosition


def is_converged(samples: Sequence[PtzPosition], *,
                 eps_deg: float = 0.1, count: int = 3,
                 eps_raw: float = 7.0,
                 kinematics: PtzKinematics | None = None) -> bool:
    """判断最近 count 次相邻采样是否全部收敛。

    收敛条件：相邻采样 pan/tilt 角位移 <= eps_deg，且 Z 原生增量
    <= eps_raw（变倍轴参与判停，长按变倍结束后才能确认停止；
    默认 7 个原生单位，线性约 0.01x）。
    """
    if len(samples) < count + 1:
        return False
    k = kinematics or PtzKinematics()
    for prev, cur in zip(samples[-count - 1:], samples[-count:]):
        if k.displacement_deg(prev, cur) > eps_deg:
            return False
        if abs(k.zoom_delta_raw(prev, cur)) > eps_raw:
            return False
    return True


def wait_until_stopped(query: Callable[[], PtzPosition], *,
                       interval_ms: int = 500, timeout_ms: int = 15000,
                       eps_deg: float = 0.1, count: int = 3,
                       eps_raw: float = 7.0,
                       kinematics: PtzKinematics | None = None
                       ) -> list[PtzPosition]:
    """轮询 query 直到云台停止（连续 count 次采样收敛），返回采样序列。

    角度与变倍任一轴仍在变化都不算停止；超时抛 TimeoutError，
    接口/网络异常由 query 侧自行包装处理。
    """
    k = kinematics or PtzKinematics()
    samples: list[PtzPosition] = []
    deadline = time.monotonic() + timeout_ms / 1000
    while time.monotonic() < deadline:
        samples.append(query())
        if is_converged(samples, eps_deg=eps_deg, count=count,
                        eps_raw=eps_raw, kinematics=k):
            return samples
        time.sleep(interval_ms / 1000)
    last = k.describe(samples[-1]) if samples else "无采样"
    raise TimeoutError(f"云台 {timeout_ms}ms 内未停止（最近采样: {last}）")
