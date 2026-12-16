"""devices/ptz/ptz_store 单元测试：环形缓冲/盖戳/stale 自愈/clear/消费侧读取。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import threading
import time
import unittest

from config import cfg
from core.ptz import PtzPosition
from devices.ptz import PtzStore, StaleSampleError


def pos(pan: float = 0.0, ts: float | None = 1000.0) -> PtzPosition:
    """构造一条接口读数（默认带采样时间戳）。"""
    return PtzPosition(pan=pan, tilt=0, zoom=0, timestamp_ms=ts)


class PtzStoreInitTest(unittest.TestCase):
    """构造：maxlen 推导与下限校验。"""

    def test_default_capacity_from_config(self) -> None:
        # 超过默认容量后 snapshot 恒为推导值：2×(stop_count+1)
        store = PtzStore()
        for i in range(9):
            store.append(pos(i))
        t = cfg.thresholds.ptz
        self.assertEqual(len(store.snapshot()), 2 * (t.stop_count + 1))

    def test_maxlen_below_window_rejected(self) -> None:
        t = cfg.thresholds.ptz
        with self.assertRaises(ValueError):
            PtzStore(maxlen=t.stop_count)  # 比判停窗口少 1，构造期拒绝


class PtzStoreAppendTest(unittest.TestCase):
    """append：盖序号戳、环形淘汰、stale 自愈。"""

    def test_append_stamps_seq_and_wraps(self) -> None:
        store = PtzStore()
        store.append(pos(100))
        store.append(pos(200))
        samples = store.snapshot()
        self.assertEqual([s.seq for s in samples], [1, 2])
        self.assertEqual(samples[-1].position.pan, 200)

    def test_ring_evicts_oldest_when_full(self) -> None:
        store = PtzStore(maxlen=4)  # 允许的最小值（=判停窗口）
        for pan in range(5):
            store.append(pos(pan))
        samples = store.snapshot()
        self.assertEqual([s.seq for s in samples], [2, 3, 4, 5])
        self.assertEqual(samples[0].position.pan, 1.0)

    def test_append_heals_stale(self) -> None:
        store = PtzStore()
        store.append(pos())
        store.mark_stale("TransportError: 超时")
        self.assertTrue(store.stale)
        store.append(pos())
        self.assertFalse(store.stale)
        self.assertEqual(store.stale_reason, "")


class PtzStoreStaleTest(unittest.TestCase):
    """mark_stale：置位记原因，保留历史。"""

    def test_mark_stale_keeps_history(self) -> None:
        store = PtzStore()
        store.append(pos())
        store.mark_stale("TransportError: 超时")
        self.assertTrue(store.stale)
        self.assertIn("超时", store.stale_reason)
        self.assertEqual(len(store.snapshot()), 1)  # 历史不被清掉


class PtzStoreClearTest(unittest.TestCase):
    """clear：清历史与 stale，序号不复位。"""

    def test_clear_resets_history_seq_keeps_going(self) -> None:
        store = PtzStore()
        store.append(pos())
        store.append(pos())
        store.clear()
        self.assertFalse(store.stale)
        self.assertEqual(store.snapshot(), [])
        store.append(pos())
        self.assertEqual(store.snapshot()[-1].seq, 3)  # 跨 clear 序号单调


class SnapshotTest(unittest.TestCase):
    """snapshot：拷贝隔离，stale 时照样返回历史。"""

    def test_snapshot_returns_isolated_copy(self) -> None:
        store = PtzStore()
        store.append(pos(100))
        samples = store.snapshot()
        samples.clear()  # 改返回值不影响缓冲
        self.assertEqual(len(store.snapshot()), 1)

    def test_snapshot_keeps_history_when_stale(self) -> None:
        store = PtzStore()
        store.append(pos(100))
        store.mark_stale("断连")
        self.assertEqual(len(store.snapshot()), 1)  # 旧样本保留供诊断


class LatestTest(unittest.TestCase):
    """latest：现值获取与三种失败路径。"""

    def test_latest_returns_newest_without_pop(self) -> None:
        store = PtzStore()
        store.append(pos(100))
        store.append(pos(200))
        newest = store.latest()
        self.assertEqual(newest.position.pan, 200)
        self.assertEqual(len(store.snapshot()), 2)  # 只读不取走

    def test_latest_empty_raises(self) -> None:
        store = PtzStore()
        with self.assertRaises(StaleSampleError) as ctx:
            store.latest()
        self.assertIn("缓存为空", str(ctx.exception))

    def test_latest_stale_raises_even_if_samples_recent(self) -> None:
        store = PtzStore()
        store.append(pos(ts=time.time() * 1000))  # 很新
        store.mark_stale("接口断连")
        with self.assertRaises(StaleSampleError) as ctx:
            store.latest(max_age_ms=10_000)
        self.assertIn("采样中断", str(ctx.exception))

    def test_latest_expired_raises(self) -> None:
        store = PtzStore()
        store.append(pos(ts=time.time() * 1000 - 5000))  # 5 秒前
        with self.assertRaises(StaleSampleError) as ctx:
            store.latest(max_age_ms=1000)
        self.assertIn("> 1000ms", str(ctx.exception))

    def test_latest_fresh_within_budget(self) -> None:
        store = PtzStore()
        store.append(pos(ts=time.time() * 1000 - 100))  # 100ms 前
        self.assertEqual(store.latest(max_age_ms=1000).seq, 1)

    def test_latest_missing_timestamp_raises(self) -> None:
        store = PtzStore()
        store.append(pos(ts=None))  # 手工构造的无戳读数
        with self.assertRaises(StaleSampleError) as ctx:
            store.latest(max_age_ms=1000)
        self.assertIn("缺时间戳", str(ctx.exception))

    def test_latest_without_budget_ignores_age(self) -> None:
        store = PtzStore()
        store.append(pos(ts=1000.0))  # 很旧
        self.assertEqual(store.latest().seq, 1)  # 不传预算不查年龄


class IsFreshTest(unittest.TestCase):
    """is_fresh：快路径的布尔探测。"""

    def test_fresh_when_recent(self) -> None:
        store = PtzStore()
        store.append(pos(ts=time.time() * 1000))
        self.assertTrue(store.is_fresh(1000))

    def test_not_fresh_when_empty(self) -> None:
        self.assertFalse(PtzStore().is_fresh(1000))

    def test_not_fresh_when_stale(self) -> None:
        store = PtzStore()
        store.append(pos(ts=time.time() * 1000))
        store.mark_stale("断连")
        self.assertFalse(store.is_fresh(1000))

    def test_not_fresh_when_expired(self) -> None:
        store = PtzStore()
        store.append(pos(ts=time.time() * 1000 - 5000))
        self.assertFalse(store.is_fresh(1000))


class PtzStoreThreadTest(unittest.TestCase):
    """跨线程：循环线程 append 期间，主线程 snapshot/读状态不炸。"""

    def test_concurrent_append_and_snapshot(self) -> None:
        store = PtzStore()

        def produce() -> None:
            for pan in range(200):
                store.append(pos(pan, ts=time.time() * 1000))

        worker = threading.Thread(target=produce)
        worker.start()
        while worker.is_alive():
            self.assertIsInstance(store.stale, bool)  # 只读不炸即可
            store.snapshot()  # 迭代期间并发 append 不撕裂
        worker.join()
        self.assertEqual(len(store.snapshot()), 8)  # 默认容量淘汰生效


if __name__ == "__main__":
    unittest.main()
