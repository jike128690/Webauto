"""devices/ptz/ptz_poller 单元测试：专线程 bootstrap 生命周期与全链路接通（不连设备）。

注入假查询即可离线跑通 bootstrap -> Poller -> PtzStore -> StopDetector 全链路。
不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import time
import unittest

from consumers import StopDetector
from core.polling import SamplingLevel
from core.ptz import PtzPosition
from devices.ptz import PtzPoller


def pos(pan: float = 1000.0) -> PtzPosition:
    """构造一条新鲜的接口读数。"""
    return PtzPosition(pan=pan, tilt=0, zoom=213,
                       timestamp_ms=time.time() * 1000)


def wait_until(predicate, timeout_s: float = 3.0) -> bool:
    """小步轮询直到条件成立或超时（返回最后结果）。"""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return predicate()


class PtzPollerLifecycleTest(unittest.TestCase):
    """生命周期：start/stop、幂等、一次性限制、上下文管理器。"""

    def setUp(self):
        self.ptz = PtzPoller(query=lambda: pos())

    def tearDown(self):
        self.ptz.stop()  # 幂等，失败用例也能安全收尾

    def test_start_produces_first_sample(self):
        # 首拍立即：启动后很快出现第一条采样
        self.ptz.start()
        self.assertTrue(self.ptz.is_running)
        self.assertTrue(wait_until(
            lambda: len(self.ptz.store.snapshot()) >= 1))

    def test_stop_joins_thread_idempotent(self):
        self.ptz.start()
        self.ptz.stop()
        self.assertFalse(self.ptz.is_running)
        self.ptz.stop()  # 幂等

    def test_restart_requires_new_instance(self):
        # Poller 唤醒事件绑定首个事件循环：stop 后重启必须新建实例
        self.ptz.start()
        self.ptz.stop()
        with self.assertRaises(RuntimeError):
            self.ptz.start()

    def test_context_manager_lifecycle(self):
        with PtzPoller(query=lambda: pos()) as ptz:
            self.assertTrue(ptz.is_running)
        self.assertFalse(ptz.is_running)


class PtzPollerSamplingTest(unittest.TestCase):
    """采样行为：需求切换节奏、查询失败标记 stale。"""

    def setUp(self):
        self.ptz = PtzPoller(query=lambda: pos())

    def tearDown(self):
        self.ptz.stop()

    def test_manager_request_speeds_sampling(self):
        # IDLE(2000ms) 首拍后基本无新样本；登记 PRECISION(200ms)
        # 经专线程唤醒后 1.5 秒内明显增采
        self.ptz.start()
        self.assertTrue(wait_until(
            lambda: len(self.ptz.store.snapshot()) >= 1))
        idle_count = len(self.ptz.store.snapshot())
        request = self.ptz.manager.register(SamplingLevel.PRECISION,
                                            purpose="测试")
        try:
            time.sleep(1.5)
        finally:
            self.ptz.manager.release(request)
        precision_count = len(self.ptz.store.snapshot())
        self.assertGreater(precision_count - idle_count, 3)

    def test_query_failure_marks_stale(self):
        def broken_query():
            raise RuntimeError("接口断连")

        ptz = PtzPoller(query=broken_query)
        try:
            ptz.start()
            self.assertTrue(wait_until(lambda: ptz.store.stale))
            self.assertIn("接口断连", ptz.store.stale_reason)
        finally:
            ptz.stop()


class PtzPollerChainTest(unittest.TestCase):
    """全链路接通：bootstrap 专线程 -> Poller -> PtzStore -> StopDetector。"""

    def test_stop_detector_through_real_thread(self):
        # 假查询：前 3 拍在移动（每步 100°），之后静止
        calls = {"n": 0}

        def query() -> PtzPosition:
            calls["n"] += 1
            return pos(pan=10_000 * min(calls["n"], 3))

        with PtzPoller(query=query) as ptz:
            detector = StopDetector(ptz.store, ptz.manager, timeout_s=3.0)
            window = detector.wait_stopped()
        # 收敛窗口至少覆盖 stop_count+1 条静止样本
        self.assertGreaterEqual(len(window), 4)
        self.assertEqual([s.position.pan for s in window[-4:]],
                         [30_000.0] * 4)


if __name__ == "__main__":
    unittest.main()
