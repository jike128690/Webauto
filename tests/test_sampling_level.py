# -*- coding: utf-8 -*-
"""采样等级定义测试：四级成员值（即采样周期）与单调性（不连设备，可直接运行）。

  python -m unittest discover -s tests
"""

import unittest

from core.polling.sampling_level import SamplingLevel


class SamplingLevelTest(unittest.TestCase):
    """四级定义：成员值 = 采样周期（毫秒），周期单调递减。"""

    def test_four_levels_exist(self) -> None:
        self.assertEqual({level.value for level in SamplingLevel},
                         {2000, 1000, 500, 200})

    def test_values_are_intervals(self) -> None:
        self.assertEqual(SamplingLevel.IDLE.value, 2000)
        self.assertEqual(SamplingLevel.NORMAL.value, 1000)
        self.assertEqual(SamplingLevel.ACTIVE.value, 500)
        self.assertEqual(SamplingLevel.PRECISION.value, 200)

    def test_interval_ms_property(self) -> None:
        for level in SamplingLevel:
            self.assertEqual(level.interval_ms, level.value)

    def test_monotonic_intervals(self) -> None:
        # 周期单调递减：IDLE > NORMAL > ACTIVE > PRECISION
        order = [SamplingLevel.IDLE, SamplingLevel.NORMAL,
                 SamplingLevel.ACTIVE, SamplingLevel.PRECISION]
        for slower, faster in zip(order, order[1:]):
            self.assertGreater(slower.interval_ms, faster.interval_ms)


if __name__ == "__main__":
    unittest.main()
