# -*- coding: utf-8 -*-
"""Poller 单 Loop 与唤醒机制测试（mock 查询，不连设备，可直接运行）。

  python -m unittest discover -s tests
"""

import asyncio
import unittest

from core.polling.poller import Poller
from core.polling.sampling_level import SamplingLevel
from core.polling.sampling_request import SamplingRequestManager


class ListStore:
    """测试用存储：记录样本与 stale 标记（SampleStore 协议的最小实现）。"""

    def __init__(self):
        self.samples = []
        self.stale_reasons = []

    def append(self, sample) -> None:
        self.samples.append(sample)

    def mark_stale(self, reason: str) -> None:
        self.stale_reasons.append(reason)


class StubPoller:
    """测试用 Poller 替身：只记录 apply_level 调用。"""

    def __init__(self):
        self.applied = []

    def apply_level(self, level) -> None:
        self.applied.append(level)


class PollerLoopTest(unittest.TestCase):
    """单 Loop：首拍立即、等级升级唤醒、停止唤醒、幂等 start。"""

    def test_first_sample_immediate_then_idle_cadence(self) -> None:
        async def scenario() -> list:
            store = ListStore()
            poller = Poller(lambda: "s", store)
            poller.start()
            await asyncio.sleep(0.2)  # 远小于 IDLE 2000ms
            poller.stop()
            await poller.wait_stopped()
            return store.samples

        # 首拍立即；IDLE 周期内不出现第二拍
        self.assertEqual(asyncio.run(scenario()), ["s"])

    def test_level_upgrade_wakes_sleeping_loop(self) -> None:
        async def scenario() -> list:
            store = ListStore()
            poller = Poller(lambda: "s", store)  # IDLE(2000ms) 沉睡
            manager = SamplingRequestManager(poller)
            poller.start()
            await asyncio.sleep(0.1)
            manager.register(SamplingLevel.PRECISION, purpose="判停")
            await asyncio.sleep(0.45)
            poller.stop()
            await poller.wait_stopped()
            return store.samples

        # 唤醒失败时第二拍要等满 2000ms，总共只有 1 拍；
        # 唤醒成功则以 PRECISION(200ms) 节奏快速累积
        self.assertGreaterEqual(len(asyncio.run(scenario())), 3)

    def test_start_twice_keeps_single_loop(self) -> None:
        async def scenario() -> bool:
            poller = Poller(lambda: "s", ListStore())
            poller.start()
            task = poller._task
            poller.start()  # 幂等：不得另起第二个循环
            return poller._task is task

        self.assertTrue(asyncio.run(scenario()))

    def test_stop_wakes_sleeping_loop(self) -> None:
        async def scenario() -> bool:
            poller = Poller(lambda: "s", ListStore())
            poller.start()
            await asyncio.sleep(0.05)
            poller.stop()  # IDLE 沉睡中也应立即退出
            await asyncio.wait_for(poller.wait_stopped(), timeout=1.0)
            return poller.is_running

        self.assertFalse(asyncio.run(scenario()))


class PollerErrorTest(unittest.TestCase):
    """采样失败：标记 stale、留原因、不留样本。"""

    def test_error_marks_stale_without_samples(self) -> None:
        def broken_query():
            raise RuntimeError("接口断连")

        async def scenario() -> Poller:
            poller = Poller(broken_query, store)
            poller.start()
            await asyncio.sleep(0.05)
            poller.stop()
            await poller.wait_stopped()
            return poller

        store = ListStore()
        poller = asyncio.run(scenario())
        self.assertTrue(poller.stale)
        self.assertEqual(store.samples, [])
        self.assertEqual(len(store.stale_reasons), 1)
        self.assertIn("接口断连", store.stale_reasons[0])

    def test_success_keeps_healthy(self) -> None:
        async def scenario() -> Poller:
            poller = Poller(lambda: "s", ListStore())
            poller.start()
            await asyncio.sleep(0.05)
            poller.stop()
            await poller.wait_stopped()
            return poller

        poller = asyncio.run(scenario())
        self.assertFalse(poller.stale)


class SamplingRequestManagerTest(unittest.TestCase):
    """需求管理：最快者生效、释放回落、等级不变不打扰循环。"""

    def test_fastest_active_wins_and_falls_back(self) -> None:
        stub = StubPoller()
        manager = SamplingRequestManager(stub)
        first = manager.register(SamplingLevel.NORMAL, purpose="准备")
        second = manager.register(SamplingLevel.PRECISION, purpose="判停")
        self.assertEqual(manager.effective_level, SamplingLevel.PRECISION)
        self.assertEqual(stub.applied,
                         [SamplingLevel.NORMAL, SamplingLevel.PRECISION])

        manager.release(second)
        self.assertEqual(manager.effective_level, SamplingLevel.NORMAL)
        self.assertEqual(stub.applied[-1], SamplingLevel.NORMAL)

        manager.release(first)
        self.assertEqual(manager.effective_level, SamplingLevel.IDLE)
        self.assertEqual(stub.applied[-1], SamplingLevel.IDLE)

    def test_sampling_at_context_manager(self) -> None:
        stub = StubPoller()
        manager = SamplingRequestManager(stub)
        with manager.sampling_at(SamplingLevel.ACTIVE, purpose="运动"):
            self.assertEqual(manager.effective_level, SamplingLevel.ACTIVE)
        self.assertEqual(manager.effective_level, SamplingLevel.IDLE)

    def test_slower_request_does_not_disturb_loop(self) -> None:
        stub = StubPoller()
        manager = SamplingRequestManager(stub)
        manager.register(SamplingLevel.NORMAL)
        manager.register(SamplingLevel.IDLE)  # 更慢，不改变生效等级
        self.assertEqual(len(stub.applied), 1)


if __name__ == "__main__":
    unittest.main()
