"""consumers/stop_detector 单元测试：快/慢路径、超时诊断、需求释放（不连设备）。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import threading
import time
import unittest

from config import cfg
from consumers import StopDetector
from core.polling import SamplingLevel, SamplingRequestManager
from core.ptz import PtzPosition
from devices.ptz import PtzStore


class StubPoller:
    """测试用 Poller 替身：只记录 apply_level 调用（不真采样）。"""

    def __init__(self):
        self.applied = []

    def apply_level(self, level) -> None:
        self.applied.append(level)


def pos(pan: float = 1000.0, ts: float | None = None) -> PtzPosition:
    """构造一条接口读数（缺省带当前时间戳=新鲜）。"""
    return PtzPosition(pan=pan, tilt=0, zoom=0,
                       timestamp_ms=ts if ts is not None else time.time() * 1000)


def make_detector(timeout_s: float = 1.0):
    """装配被测对象：真实 store/manager + Poller 替身。"""
    store = PtzStore()
    stub = StubPoller()
    manager = SamplingRequestManager(stub)
    return StopDetector(store, manager, timeout_s=timeout_s), store, stub


class FastPathTest(unittest.TestCase):
    """快路径：窗口已收敛且新鲜 -> 立即返回，不登记采样需求。"""

    def test_fresh_converged_window_returns_immediately(self):
        detector, store, stub = make_detector()
        for _ in range(4):
            store.append(pos())
        window = detector.wait_stopped()
        self.assertEqual(len(window), 4)
        self.assertEqual(stub.applied, [])  # 未打扰采样循环

    def test_adaptive_budget_accepts_idle_age(self):
        # 无需求时生效等级 IDLE：预算 2×2000=4000ms，3 秒前的样本仍算新鲜
        detector, store, stub = make_detector()
        ts = time.time() * 1000 - 3000
        for _ in range(4):
            store.append(pos(ts=ts))
        self.assertEqual(len(detector.wait_stopped()), 4)
        self.assertEqual(stub.applied, [])

    def test_stale_window_falls_to_slow_path(self):
        # 收敛但太旧（60 秒前）：快路径拒绝；慢路径无新数据 -> 超时
        detector, store, stub = make_detector(timeout_s=0.1)
        ts = time.time() * 1000 - 60_000
        for _ in range(4):
            store.append(pos(ts=ts))
        with self.assertRaises(TimeoutError):
            detector.wait_stopped()
        # 慢路径登记过 PRECISION；异常退出也释放（回落 IDLE）
        self.assertEqual(stub.applied,
                         [SamplingLevel.PRECISION, SamplingLevel.IDLE])


class SlowPathTest(unittest.TestCase):
    """慢路径：登记 PRECISION 催生产，小步重查直到收敛。"""

    def test_converges_as_feeder_appends(self):
        detector, store, stub = make_detector(timeout_s=2.0)

        def feed():
            for _ in range(50):
                store.append(pos())
                time.sleep(0.005)

        worker = threading.Thread(target=feed)
        worker.start()
        window = detector.wait_stopped()
        worker.join()
        self.assertGreaterEqual(len(window), 4)
        # 成功路径同样登记并释放
        self.assertEqual(stub.applied,
                         [SamplingLevel.PRECISION, SamplingLevel.IDLE])

    def test_timeout_diagnosis_when_moving(self):
        detector, store, _ = make_detector(timeout_s=0.2)

        def feed_moving():
            for i in range(50):
                store.append(pos(pan=10_000 * i))  # 每步 100°，永不收敛
                time.sleep(0.005)

        worker = threading.Thread(target=feed_moving)
        worker.start()
        with self.assertRaises(TimeoutError) as ctx:
            detector.wait_stopped()
        worker.join()
        self.assertIn("最近采样", str(ctx.exception))

    def test_timeout_diagnosis_when_stale(self):
        detector, store, _ = make_detector(timeout_s=0.2)
        for _ in range(4):
            store.append(pos())  # 窗口收敛
        store.mark_stale("接口断连")  # 但采样断了
        with self.assertRaises(TimeoutError) as ctx:
            detector.wait_stopped()
        self.assertIn("采样中断", str(ctx.exception))
        self.assertIn("接口断连", str(ctx.exception))


class AssertStoppedTest(unittest.TestCase):
    """断言形态：成功返回 None，超时转 AssertionError。"""

    def test_success_returns_none(self):
        detector, store, _ = make_detector()
        for _ in range(4):
            store.append(pos())
        self.assertIsNone(detector.assert_stopped())

    def test_timeout_raises_assertion_error(self):
        detector, _, _ = make_detector(timeout_s=0.1)  # 空缓存必然超时
        with self.assertRaises(AssertionError) as ctx:
            detector.assert_stopped()
        self.assertIn("云台未停止", str(ctx.exception))
        self.assertIn("缓存为空", str(ctx.exception))

    def test_timeout_default_from_config(self):
        # 构造缺省超时读 config：poll_timeout_ms 折算为秒
        store = PtzStore()
        detector = StopDetector(store, SamplingRequestManager(StubPoller()))
        t = cfg.thresholds.ptz
        self.assertEqual(detector.timeout_s, t.poll_timeout_ms / 1000)


if __name__ == "__main__":
    unittest.main()
