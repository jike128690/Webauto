# -*- coding: utf-8 -*-
"""core.ptz 变倍判定单元测试：Z 0~16384 与 1~25x 线性换算、幅度主判定与方向标注。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import unittest

from core.ptz import (PtzKinematics, PtzPosition, check_motion, check_zoom,
                      is_converged, is_zoomed_in)


def pos(zoom: float = 0.0, pan: float = 0.0, tilt: float = 0.0) -> PtzPosition:
    """构造位置采样（默认 pan/tilt 不变，只关注变倍）。"""
    return PtzPosition(pan=pan, tilt=tilt, zoom=zoom)


class ZoomConversionTest(unittest.TestCase):
    """原生读数与实际倍数换算。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_endpoints(self) -> None:
        self.assertAlmostEqual(self.k.zoom_factor(0), 1.0)
        self.assertAlmostEqual(self.k.zoom_factor(16384), 25.0)

    def test_linear_midpoint(self) -> None:
        self.assertAlmostEqual(self.k.zoom_factor(8192), 13.0)

    def test_out_of_range_clamped(self) -> None:
        self.assertAlmostEqual(self.k.zoom_factor(-10), 1.0)
        self.assertAlmostEqual(self.k.zoom_factor(20000), 25.0)

    def test_inverse_roundtrip(self) -> None:
        for raw in (0, 1024, 8192, 16384):
            self.assertAlmostEqual(
                self.k.zoom_raw_for(self.k.zoom_factor(raw)), float(raw))

    def test_configurable_max_factor(self) -> None:
        k = PtzKinematics(zoom_factor_max=30.0)
        self.assertAlmostEqual(k.zoom_factor(16384), 30.0)


class ZoomJudgeTest(unittest.TestCase):
    """check_zoom / is_zoomed_in 的幅度主判定与方向辅助标注。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_zoom_in_pass(self) -> None:
        result = check_zoom(pos(0), pos(4096), expected_sign=1,
                            min_delta_raw=341, kinematics=self.k)
        self.assertTrue(result.ok)
        self.assertFalse(result.reversed)
        self.assertEqual(result.direction, "放大")
        self.assertAlmostEqual(result.before_factor, 1.0)
        self.assertAlmostEqual(result.after_factor, 7.0)
        self.assertAlmostEqual(result.delta_factor, 6.0)
        self.assertAlmostEqual(result.delta_raw, 4096.0)

    def test_zoom_out_pass(self) -> None:
        result = check_zoom(pos(8192), pos(4096), expected_sign=-1,
                            min_delta_raw=341, kinematics=self.k)
        self.assertTrue(result.ok)
        self.assertFalse(result.reversed)
        self.assertEqual(result.direction, "缩小")
        self.assertAlmostEqual(result.delta_factor, -6.0)

    def test_opposite_direction_passes_marked_reversed(self) -> None:
        # 方向辅助判定：反向不判错，幅度达标即通过，仅标 reversed（变倍反向）
        result = check_zoom(pos(0), pos(4096), expected_sign=-1,
                            min_delta_raw=341, kinematics=self.k)
        self.assertTrue(result.ok)
        self.assertTrue(result.reversed)

    def test_below_threshold_fails(self) -> None:
        # Z 增量 10 < 341（线性约 0.0146x）
        result = check_zoom(pos(1000), pos(1010), expected_sign=1,
                            min_delta_raw=341, kinematics=self.k)
        self.assertFalse(result.ok)

    def test_threshold_boundary(self) -> None:
        # 判定按 Z 原生增量：恰好 341 达标，340 不达标
        ok = check_zoom(pos(1000), pos(1341), expected_sign=1,
                        min_delta_raw=341, kinematics=self.k)
        self.assertTrue(ok.ok)
        low = check_zoom(pos(1000), pos(1340), expected_sign=1,
                         min_delta_raw=341, kinematics=self.k)
        self.assertFalse(low.ok)

    def test_no_change_fails(self) -> None:
        result = check_zoom(pos(5000), pos(5000), expected_sign=1,
                            min_delta_raw=341, kinematics=self.k)
        self.assertFalse(result.ok)
        self.assertFalse(result.reversed)
        self.assertEqual(result.direction, "无变化")

    def test_is_zoomed_in(self) -> None:
        self.assertTrue(is_zoomed_in(pos(1000), pos(1001)))
        self.assertFalse(is_zoomed_in(pos(1000), pos(999)))
        self.assertFalse(is_zoomed_in(pos(1000), pos(1000)))
        self.assertTrue(is_zoomed_in(pos(1000), pos(2000), eps_raw=100))
        self.assertFalse(is_zoomed_in(pos(1000), pos(1100), eps_raw=200))


class ZoomAxisGuardTest(unittest.TestCase):
    """变倍不是角度量：角度接口显式拒绝，避免量纲混用。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_check_motion_rejects_zoom(self) -> None:
        with self.assertRaises(ValueError):
            check_motion(pos(0), pos(100), axis="zoom",
                         expected_sign=1, min_delta_deg=1.0)

    def test_delta_deg_rejects_zoom(self) -> None:
        with self.assertRaises(ValueError):
            self.k.delta_deg(pos(0), pos(100), "zoom")


class ZoomHeadroomTest(unittest.TestCase):
    """变倍端点剩余行程（供端点守卫/诊断）。"""

    def setUp(self) -> None:
        self.k = PtzKinematics()

    def test_endpoint_headroom(self) -> None:
        full_span = 24.0
        self.assertAlmostEqual(self.k.zoom_headroom_factor(pos(0), 1), full_span)
        self.assertAlmostEqual(self.k.zoom_headroom_factor(pos(0), -1), 0.0)
        self.assertAlmostEqual(self.k.zoom_headroom_factor(pos(16384), -1),
                               full_span)
        self.assertAlmostEqual(self.k.zoom_headroom_factor(pos(16384), 1), 0.0)

    def test_endpoint_headroom_raw(self) -> None:
        self.assertAlmostEqual(self.k.zoom_headroom_raw(pos(0), 1), 16384.0)
        self.assertAlmostEqual(self.k.zoom_headroom_raw(pos(0), -1), 0.0)
        self.assertAlmostEqual(self.k.zoom_headroom_raw(pos(16384), -1),
                               16384.0)
        self.assertAlmostEqual(self.k.zoom_headroom_raw(pos(16384), 1), 0.0)
        self.assertAlmostEqual(self.k.zoom_headroom_raw(pos(1000), 1), 15384.0)
        self.assertAlmostEqual(self.k.zoom_headroom_raw(pos(1000), -1), 1000.0)


class ZoomStopTest(unittest.TestCase):
    """判停必须包含变倍轴：仅 pan/tilt 静止但 Z 仍在变化时不能判停。"""

    def test_zoom_change_prevents_convergence(self) -> None:
        samples = [pos(1000), pos(2000), pos(3000), pos(4000)]
        self.assertFalse(is_converged(samples, eps_deg=0.1, count=3,
                                      eps_raw=7))

    def test_stable_zoom_converges(self) -> None:
        samples = [pos(1000), pos(1001), pos(1001), pos(1000)]
        self.assertTrue(is_converged(samples, eps_deg=0.1, count=3,
                                     eps_raw=7))


if __name__ == "__main__":
    unittest.main()
