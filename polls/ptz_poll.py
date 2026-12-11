# -*- coding: utf-8 -*-
"""球机 PTZ 轮询：按周期采样云台位置，判定是否已停止（收敛）。

core.ptz.wait_until_stopped 的异步形态：
  - 采样：注入的 query（通常传 PtzClient.get_position）；
  - 判定：复用 core.ptz.is_converged（pan/tilt 角位移与变倍 Z 增量
    均收敛才算停止），阈值与同步版同源（config thresholds.ptz）。
"""

import asyncio
from collections.abc import Callable

from config import cfg
from core.polling import BasePoll
from core.ptz import PtzKinematics, PtzPosition, is_converged


def _kinematics_from_config() -> PtzKinematics:
    """按 config 的 ptz_kinematics 段构建换算关系（与 assertions/cases 同源映射）。"""
    k = cfg.ptz_kinematics
    return PtzKinematics(raw_per_deg=k.raw_per_deg,
                         pan_wrap_deg=k.pan_wrap_deg,
                         tilt_wrap_deg=k.tilt_wrap_deg,
                         tilt_up_limit_deg=k.tilt_up_limit_deg,
                         tilt_down_limit_deg=k.tilt_down_limit_deg,
                         zoom_raw_max=k.zoom_raw_max,
                         zoom_factor_min=k.zoom_factor_min,
                         zoom_factor_max=k.zoom_factor_max)


class PtzStoppedPoll(BasePoll):
    """轮询云台位置直到停止：连续 count 次相邻采样收敛即条件满足。

    interval/timeout 缺省读 config thresholds.ptz 的
    poll_interval_ms / poll_timeout_ms（毫秒折算为秒）；
    收敛参数（stop_eps_deg / stop_count / zoom_stop_eps_raw）同样取自 config。
    超时抛 TimeoutError 意为“timeout 秒内云台未停止”。
    """

    def __init__(self, query: Callable[[], PtzPosition], *,
                 interval: float | None = None,
                 timeout: float | None = None,
                 kinematics: PtzKinematics | None = None):
        """query=位置采样函数（同步，通常传 PtzClient.get_position）。"""
        t = cfg.thresholds.ptz
        super().__init__(
            interval=interval if interval is not None
            else t.poll_interval_ms / 1000,
            timeout=timeout if timeout is not None
            else t.poll_timeout_ms / 1000)
        self.query = query
        self.kinematics = (kinematics if kinematics is not None
                           else _kinematics_from_config())
        # 收敛参数快照：构造时读一次 config，轮询期间不再重复读
        self.eps_deg = t.stop_eps_deg
        self.count = t.stop_count
        self.eps_raw = t.zoom_stop_eps_raw
        # 采样序列：每次 check 追加一个，供日志/证据复用
        self.samples: list[PtzPosition] = []

    async def check(self) -> bool:
        """采样一次云台位置并追加到 samples，返回是否已收敛停止。

        query 底层是同步 urllib（传输层自带重试），经 asyncio.to_thread
        放线程池执行，避免阻塞事件循环；重试耗尽后的接口异常直接上抛，
        由调用方决定终止或容错。
        """
        pos = await asyncio.to_thread(self.query)
        self.samples.append(pos)
        return is_converged(self.samples, eps_deg=self.eps_deg,
                            count=self.count, eps_raw=self.eps_raw,
                            kinematics=self.kinematics)
