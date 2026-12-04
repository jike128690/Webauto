# -*- coding: utf-8 -*-
"""云台断言：组合 core.ptz 结果与 config 阈值。"""

from collections.abc import Callable

from config import cfg
from config.logger import logger
from core.ptz import PtzPosition, check_offset, wait_until_stopped


def assert_ptz_moved(before: PtzPosition, after: PtzPosition) -> None:
    """断言调节前后云台综合偏移达到配置阈值（未达标抛 AssertionError）。"""
    t = cfg.thresholds.ptz
    result = check_offset(before, after,
                          magnitude_min_deg=t.magnitude_min_deg)
    logger.info(result.summary())
    if not result.moved:
        raise AssertionError(f"云台偏移未达标: {result.summary()}")


def assert_ptz_stopped(query: Callable[[], PtzPosition]) -> None:
    """断言轮询后云台已停止（收敛参数取自配置；超时抛 AssertionError）。"""
    t = cfg.thresholds.ptz
    try:
        samples = wait_until_stopped(query,
                                     interval_ms=t.poll_interval_ms,
                                     timeout_ms=t.poll_timeout_ms,
                                     eps_deg=t.stop_eps_deg,
                                     count=t.stop_count)
        logger.info(f"云台已停止（{len(samples)} 次采样收敛）")
    except TimeoutError as e:
        raise AssertionError(
            f"云台未在 {t.poll_timeout_ms}ms 内停止: {e}") from e
