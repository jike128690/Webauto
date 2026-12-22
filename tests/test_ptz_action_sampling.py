"""用例动作采样登记单测：_action_sampling 行为（不连设备）。

  python -m unittest discover -s tests
"""

import unittest

from cases.ptz_api_case import _action_sampling
from consumers import StopDetector
from core.polling import SamplingLevel, SamplingRequestManager
from devices.ptz import PtzStore


class StubPoller:
    """测试用 Poller 替身：只记录 apply_level 调用。"""

    def __init__(self):
        self.applied = []

    def apply_level(self, level) -> None:
        self.applied.append(level)


class ActionSamplingTest(unittest.TestCase):
    """动作期间登记 ACTIVE、退出回落；旧链路无 detector 时为空操作。"""

    def test_no_detector_is_noop(self) -> None:
        with _action_sampling(None, "left"):
            pass  # 不抛异常即通过

    def test_registers_active_and_releases(self) -> None:
        stub = StubPoller()
        manager = SamplingRequestManager(stub)
        detector = StopDetector(PtzStore(), manager, timeout_s=0.1)
        with _action_sampling(detector, "zoom_out"):
            self.assertEqual(manager.effective_level, SamplingLevel.ACTIVE)
        self.assertEqual(manager.effective_level, SamplingLevel.IDLE)
        self.assertEqual(stub.applied, [SamplingLevel.ACTIVE, SamplingLevel.IDLE])

    def test_releases_on_exception(self) -> None:
        stub = StubPoller()
        manager = SamplingRequestManager(stub)
        detector = StopDetector(PtzStore(), manager, timeout_s=0.1)
        with self.assertRaises(RuntimeError):
            with _action_sampling(detector, "zoom_in"):
                raise RuntimeError("动作中断")
        self.assertEqual(manager.effective_level, SamplingLevel.IDLE)
        self.assertEqual(stub.applied[-1], SamplingLevel.IDLE)


if __name__ == "__main__":
    unittest.main()
