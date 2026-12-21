"""云台镜像归类与幅度主判定测试：方向辅助标注、镜像成对分类、单边反向判失败。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import unittest

from assertions.ptz import assert_ptz_moved
from core.ptz import MirrorTracker, PtzPosition, check_motion


def pos(pan: float = 0.0, tilt: float = 0.0, zoom: float = 0.0) -> PtzPosition:
    """构造一条接口读数。"""
    return PtzPosition(pan=pan, tilt=tilt, zoom=zoom)


class CheckMotionAmplitudeTest(unittest.TestCase):
    """check_motion：幅度主判定 + reversed 辅助标注（方向反向不判错）。"""

    def test_forward_passes(self) -> None:
        r = check_motion(pos(pan=1000), pos(pan=2000), axis="pan",
                         expected_sign=1, min_delta_deg=10)
        self.assertTrue(r.ok)
        self.assertFalse(r.reversed)

    def test_reversed_passes_and_marked(self) -> None:
        r = check_motion(pos(pan=2000), pos(pan=1000), axis="pan",
                         expected_sign=1, min_delta_deg=10)
        self.assertTrue(r.ok)
        self.assertTrue(r.reversed)

    def test_below_threshold_fails_both_directions(self) -> None:
        fwd = check_motion(pos(pan=1000), pos(pan=1500), axis="pan",
                           expected_sign=1, min_delta_deg=10)
        rev = check_motion(pos(pan=1500), pos(pan=1000), axis="pan",
                           expected_sign=1, min_delta_deg=10)
        self.assertFalse(fwd.ok)
        self.assertFalse(fwd.reversed)
        self.assertFalse(rev.ok)
        self.assertTrue(rev.reversed)  # 幅度不足仍失败，但与方向无关


class AssertMovedAmplitudeTest(unittest.TestCase):
    """assert_ptz_moved：幅度达标即通过（方向反了仅标注 reversed）。"""

    def test_reversed_direction_passes(self) -> None:
        # left 期望 pan 增，实测反向下移 -100°：幅度达标 -> 通过并标 reversed
        result = assert_ptz_moved(pos(pan=20000), pos(pan=10000), "left")
        self.assertTrue(result.reversed)

    def test_normal_direction_passes_not_reversed(self) -> None:
        result = assert_ptz_moved(pos(pan=10000), pos(pan=20000), "left")
        self.assertFalse(result.reversed)

    def test_small_move_fails(self) -> None:
        with self.assertRaises(AssertionError):
            assert_ptz_moved(pos(pan=1000), pos(pan=1500), "left")

    def test_up_limit_guard_kept(self) -> None:
        with self.assertRaises(AssertionError) as ctx:
            assert_ptz_moved(pos(tilt=9000), pos(tilt=9000), "up")
        self.assertIn("上仰上限", str(ctx.exception))

    def test_zoom_reversed_passes_marked(self) -> None:
        result = assert_ptz_moved(pos(zoom=8192), pos(zoom=4096), "zoom_in")
        self.assertTrue(result.reversed)

    def test_zoom_small_move_fails(self) -> None:
        with self.assertRaises(AssertionError):
            assert_ptz_moved(pos(zoom=1000), pos(zoom=1010), "zoom_in")


class MirrorTrackerTest(unittest.TestCase):
    """镜像归类：左右 / 上下 / 全反 / 变倍反向；单边反向判失败。"""

    def _tracker(self, **observed: bool) -> MirrorTracker:
        tracker = MirrorTracker()
        for direction, reversed_ in observed.items():
            tracker.record(direction, reversed_)
        return tracker

    def test_no_mirror(self) -> None:
        tracker = self._tracker(left=False, right=False, up=False, down=False,
                                zoom_in=False, zoom_out=False)
        self.assertEqual(tracker.findings(), ["无镜像（方向全部符合预期）"])
        self.assertEqual(tracker.single_sided(), [])

    def test_left_right_mirror(self) -> None:
        tracker = self._tracker(left=True, right=True, up=False, down=False)
        self.assertIn("云台左右镜像（pan 轴方向与预期相反）", tracker.findings())
        self.assertEqual(tracker.single_sided(), [])

    def test_up_down_mirror(self) -> None:
        tracker = self._tracker(left=False, right=False, up=True, down=True)
        self.assertIn("云台上下镜像（tilt 轴方向与预期相反）", tracker.findings())
        self.assertEqual(tracker.single_sided(), [])

    def test_full_mirror(self) -> None:
        tracker = self._tracker(left=True, right=True, up=True, down=True)
        findings = tracker.findings()
        self.assertIn("云台镜像（左右、上下方向均与预期相反）", findings)
        # 全反只出整机结论，不再重复左右/上下
        self.assertEqual(len(findings), 1)
        self.assertEqual(tracker.single_sided(), [])

    def test_zoom_reversed_marked(self) -> None:
        tracker = self._tracker(left=False, right=False, up=False, down=False,
                                zoom_in=True, zoom_out=True)
        findings = tracker.findings()
        self.assertIn("变倍反向（zoom 轴方向与预期相反）", findings)

    def test_single_sided_fail(self) -> None:
        tracker = self._tracker(left=True, right=False, up=False, down=False)
        self.assertEqual(tracker.single_sided(), ["left"])
        self.assertIn("单边反向（不成对，判失败）：left", tracker.findings())

    def test_unpaired_not_failed_but_suspected(self) -> None:
        # 对侧未测（如幅度失败未记录）：不定罪，标疑似
        tracker = self._tracker(left=True)
        self.assertEqual(tracker.single_sided(), [])
        self.assertIn("疑似镜像（对侧未测）：left", tracker.findings())

    def test_empty_observations(self) -> None:
        tracker = MirrorTracker()
        self.assertEqual(tracker.findings(), ["未收集到方向观测"])
        self.assertEqual(tracker.single_sided(), [])


if __name__ == "__main__":
    unittest.main()
