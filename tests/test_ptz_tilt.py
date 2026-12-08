# -*- coding: utf-8 -*-
"""core.ptz 俯仰坐标模型测试：360° 垂直圆（0°=水平、上仰为正、下俯为圆周角）。

模型依据（设备语义 + 实测）：
  - 原生读数 = 垂直圆周角 × 100，整圆 360° = 36000；
  - 0°=水平、向上为正：上仰 0~9000 即 0~+90°（9000 为上仰上限）；
  - 下俯以圆周角表示，机械下限为下俯 30°（原生 33000，圆周角 330°）；
    实测下俯读数 34840~35063 即 −11.6°~−9.37°，均在下限之内。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import unittest

from core.ptz import PtzKinematics, PtzPosition


def pos(tilt: float) -> PtzPosition:
    """构造只关注俯仰的位置采样。"""
    return PtzPosition(pan=0, tilt=tilt, zoom=0)


class TiltSignedAngleTest(unittest.TestCase):
    """圆周角 -> 带符号角度（0°=水平，上仰为正、下俯为负）。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_up_region(self) -> None:
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(0)), 0.0)
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(197)), 1.97)
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(9000)), 90.0)

    def test_down_region_as_circle_angle(self) -> None:
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(33000)), -30.0)
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(27000)), -90.0)
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(34911)), -10.89)
        self.assertAlmostEqual(self.k.tilt_signed_deg(pos(35063)), -9.37)


class TiltDeltaTest(unittest.TestCase):
    """俯仰位移：360° 圆最短路径（穿越水平 0°/360° 边界不产生假位移）。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_measured_down_move(self) -> None:
        # 实测（2026-12-07）：上仰上限长按下 3 秒，9000 -> 34911（−10.89°）
        self.assertAlmostEqual(
            self.k.delta_deg(pos(9000), pos(34911), "tilt"), -100.89)

    def test_boundary_crossing(self) -> None:
        # 下俯 1° -> 上仰 1°：真实位移 +2°，而非 ±358° 假位移
        self.assertAlmostEqual(
            self.k.delta_deg(pos(35900), pos(100), "tilt"), 2.0)
        self.assertAlmostEqual(
            self.k.delta_deg(pos(100), pos(35900), "tilt"), -2.0)

    def test_up_to_down_across_level(self) -> None:
        # +20.63° -> −9.37°：下俯 30°（实测 12-08 序列 2063 -> 35063）
        self.assertAlmostEqual(
            self.k.delta_deg(pos(2063), pos(35063), "tilt"), -30.0)


class TiltUpLimitDistanceTest(unittest.TestCase):
    """距上仰上限（+90°/原生 9000）的上仰行程。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_distances(self) -> None:
        self.assertAlmostEqual(self.k.up_limit_distance_deg(pos(9000)), 0.0)
        self.assertAlmostEqual(self.k.up_limit_distance_deg(pos(197)), 88.03)
        self.assertAlmostEqual(
            self.k.up_limit_distance_deg(pos(34911)), 100.89)
        self.assertAlmostEqual(
            self.k.up_limit_distance_deg(pos(33000)), 120.0)


class TiltDownLimitDistanceTest(unittest.TestCase):
    """距下俯下限（−30°/原生 33000，即圆周角 330°）的下俯行程。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_distances(self) -> None:
        self.assertAlmostEqual(self.k.down_limit_distance_deg(pos(33000)), 0.0)
        self.assertAlmostEqual(self.k.down_limit_distance_deg(pos(197)), 31.97)
        self.assertAlmostEqual(
            self.k.down_limit_distance_deg(pos(34911)), 19.11)
        self.assertAlmostEqual(
            self.k.down_limit_distance_deg(pos(9000)), 120.0)

    def test_up_plus_down_room_equals_travel_range(self) -> None:
        # 上仰上限 +90° 与下俯下限 −30° 相距 120°：
        # 任意位置的“距上限 + 距下限”恒等于总行程 120°
        for raw in (0, 197, 2063, 9000, 33000, 34911, 35900):
            total = (self.k.up_limit_distance_deg(pos(raw))
                     + self.k.down_limit_distance_deg(pos(raw)))
            self.assertAlmostEqual(total, 120.0)


class DescribeTest(unittest.TestCase):
    """describe 用带符号俯仰角度：下俯显示为负角。"""

    def test_describe_shows_signed_tilt(self) -> None:
        k = PtzKinematics()
        text = k.describe(PtzPosition(pan=10356, tilt=34911, zoom=213))
        self.assertIn("tilt=-10.89", text)
        self.assertIn("(34911)", text)


if __name__ == "__main__":
    unittest.main()
