"""云台停止/收敛判定：连续采样位移收敛（环绕感知，含变倍轴）。

静止判定用“环绕最短路径”的相邻位移，跨越 0°/360° 圆边界时不会误判为大幅移动；
变倍没有环绕，按 **Z 原生增量** 是否收敛判定，避免变倍动作仍在进行时被误判为停止。
"""

from collections.abc import Sequence

from .kinematics import PtzKinematics, PtzPosition


def is_converged(
    samples: Sequence[PtzPosition],
    *,
    eps_deg: float = 0.1,
    count: int = 3,
    eps_raw: float = 7.0,
    kinematics: PtzKinematics | None = None,
) -> bool:
    """判断最近 count 次相邻采样是否全部收敛。

    收敛条件：相邻采样 pan/tilt 角位移 <= eps_deg，且 Z 原生增量
    <= eps_raw（变倍轴参与判停，长按变倍结束后才能确认停止；
    默认 7 个原生单位，线性约 0.01x）。
    """
    if len(samples) < count + 1:
        return False
    k = kinematics or PtzKinematics()
    for prev, cur in zip(samples[-count - 1 :], samples[-count:]):
        if k.displacement_deg(prev, cur) > eps_deg:
            return False
        if abs(k.zoom_delta_raw(prev, cur)) > eps_raw:
            return False
    return True

