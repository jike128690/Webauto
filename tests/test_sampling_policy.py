# -*- coding: utf-8 -*-
"""采样策略测试：等级合并规则与节奏退避（不连设备，可直接运行）。

  python -m unittest discover -s tests
"""

import unittest

from core.polling.sampling_level import SamplingLevel
from core.polling.sampling_policy import (ERROR_BACKOFF_MS, fastest_level,
                                          next_interval_ms)


class FastestLevelTest(unittest.TestCase):
    """合并规则：按 interval_ms 取最快（周期最小的等级胜出）。"""

    def test_all_none_means_no_demand(self) -> None:
        self.assertIsNone(fastest_level(None, None))
        self.assertIsNone(fastest_level())

    def test_single_level_passthrough(self) -> None:
        self.assertIs(fastest_level(SamplingLevel.ACTIVE),
                      SamplingLevel.ACTIVE)

    def test_precision_fastest_when_all_registered(self) -> None:
        self.assertIs(fastest_level(SamplingLevel.IDLE,
                                    SamplingLevel.NORMAL,
                                    SamplingLevel.ACTIVE,
                                    SamplingLevel.PRECISION),
                      SamplingLevel.PRECISION)

    def test_faster_level_wins(self) -> None:
        # IDLE(2000) vs NORMAL(1000) -> NORMAL；ACTIVE(500) vs IDLE -> ACTIVE
        self.assertIs(fastest_level(SamplingLevel.IDLE,
                                    SamplingLevel.NORMAL),
                      SamplingLevel.NORMAL)
        self.assertIs(fastest_level(SamplingLevel.IDLE,
                                    SamplingLevel.ACTIVE),
                      SamplingLevel.ACTIVE)
        self.assertIs(fastest_level(SamplingLevel.ACTIVE,
                                    SamplingLevel.PRECISION),
                      SamplingLevel.PRECISION)


class NextIntervalTest(unittest.TestCase):
    """节奏决策：正常按等级周期，采样失败后退避。"""

    def test_healthy_uses_level_interval(self) -> None:
        for level in SamplingLevel:
            self.assertEqual(next_interval_ms(level, healthy=True),
                             level.interval_ms)

    def test_error_backs_off_for_all_levels(self) -> None:
        for level in SamplingLevel:
            self.assertEqual(next_interval_ms(level, healthy=False),
                             ERROR_BACKOFF_MS)
        # 退避必须慢于最快等级，防止按原节拍猛打设备
        self.assertGreater(ERROR_BACKOFF_MS,
                           SamplingLevel.PRECISION.interval_ms)
        # 退避也不应快于最慢等级（IDLE 心跳）——坏路径不比空闲更急
        self.assertGreaterEqual(ERROR_BACKOFF_MS,
                                SamplingLevel.IDLE.interval_ms)


if __name__ == "__main__":
    unittest.main()
