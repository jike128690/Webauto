# -*- coding: utf-8 -*-
"""Poller 单 Loop 与唤醒机制测试（mock 查询，不连设备，可直接运行）。

  python -m unittest discover -s tests
"""

import asyncio
import time
import unittest

from core.polling.poller import Poller
from core.polling.sampling_level import SamplingLevel
from core.polling.sampling_request import SamplingRequestManager


async def wait_until(predicate, timeout_s: float = 3.0, step_s: float = 0.01) -> bool:
    """异步小步轮询直到条件成立或超时（返回最后结果）。"""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout_s
    while loop.time() < deadline:
        if predicate():
            return True
        await asyncio.sleep(step_s)
    return predicate()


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


class AsyncQueryTest(unittest.TestCase):
    """异步查询：协程函数 / 返回 awaitable 的同步函数都能写入 Store。"""

    def test_async_function_query_writes_store(self) -> None:
        async def query():
            await asyncio.sleep(0)
            return "async"

        async def scenario():
            store = ListStore()
            poller = Poller(query, store, interval_ms=20)
            poller.start()
            await wait_until(lambda: len(store.samples) >= 2)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertGreaterEqual(len(store.samples), 2)
        self.assertEqual(set(store.samples), {"async"})
        self.assertFalse(poller.stale)
        self.assertEqual(store.stale_reasons, [])

    def test_sync_query_returning_coroutine_is_awaited(self) -> None:
        async def query():
            await asyncio.sleep(0)
            return "lazy-async"

        async def scenario():
            store = ListStore()
            poller = Poller(lambda: query(), store, interval_ms=20)
            poller.start()
            await wait_until(lambda: len(store.samples) >= 1)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertEqual(store.samples, ["lazy-async"])
        self.assertFalse(poller.stale)

    def test_async_callable_object_query(self) -> None:
        class AsyncQuery:
            async def __call__(self):
                return "callable-obj"

        async def scenario():
            store = ListStore()
            poller = Poller(AsyncQuery(), store, interval_ms=20)
            poller.start()
            await wait_until(lambda: len(store.samples) >= 1)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertEqual(set(store.samples), {"callable-obj"})
        self.assertFalse(poller.stale)

    def test_async_failure_marks_stale_then_recovers(self) -> None:
        state = {"fail": True}

        async def query():
            if state["fail"]:
                raise RuntimeError("接口断连")
            return "ok"

        async def scenario():
            store = ListStore()
            poller = Poller(query, store, interval_ms=20)
            poller.start()
            await wait_until(lambda: store.stale_reasons)
            state["fail"] = False
            await wait_until(lambda: store.samples)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertTrue(store.samples)
        self.assertEqual(set(store.samples), {"ok"})
        self.assertFalse(poller.stale)
        self.assertTrue(any("接口断连" in r for r in store.stale_reasons))

    def test_async_query_timeout_marks_stale(self) -> None:
        async def slow():
            await asyncio.sleep(5)

        async def scenario():
            store = ListStore()
            poller = Poller(slow, store, interval_ms=20, query_timeout_ms=30)
            poller.start()
            await wait_until(lambda: store.stale_reasons)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertTrue(poller.stale)
        self.assertEqual(store.samples, [])
        self.assertTrue(store.stale_reasons)
        self.assertIn("TimeoutError", store.stale_reasons[0])
        self.assertIn("查询超时", store.stale_reasons[0])

    def test_sync_failure_marks_stale_then_recovers(self) -> None:
        state = {"fail": True}

        def query():
            if state["fail"]:
                raise RuntimeError("设备离线")
            return "ok"

        async def scenario():
            store = ListStore()
            poller = Poller(query, store, interval_ms=20)
            poller.start()
            await wait_until(lambda: store.stale_reasons)
            state["fail"] = False
            await wait_until(lambda: store.samples)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertTrue(store.samples)
        self.assertEqual(set(store.samples), {"ok"})
        self.assertFalse(poller.stale)
        self.assertTrue(any("设备离线" in r for r in store.stale_reasons))

    def test_sync_query_timeout_marks_stale_but_thread_keeps_running(self) -> None:
        """同步查询超时：只取消等待，线程池里的同步调用会继续跑完（限制）。"""
        finished = {"done": False}

        def slow_sync():
            time.sleep(0.15)
            finished["done"] = True
            return "late"

        async def scenario():
            store = ListStore()
            poller = Poller(slow_sync, store, interval_ms=100,
                            query_timeout_ms=30)
            poller.start()
            await wait_until(lambda: store.stale_reasons)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertTrue(poller.stale)
        self.assertEqual(store.samples, [])
        self.assertTrue(any("查询超时" in r for r in store.stale_reasons))
        # 线程在超时后仍跑完了（asyncio.run 关闭默认 executor 时会等它结束）
        self.assertTrue(finished["done"])


class CancellationTest(unittest.TestCase):
    """取消信号按 asyncio 约定传播，不被当作查询失败吞掉。"""

    def test_cancel_propagates_and_does_not_mark_stale(self) -> None:
        async def slow():
            await asyncio.sleep(5)

        async def scenario():
            store = ListStore()
            poller = Poller(slow, store, interval_ms=20)
            task = asyncio.create_task(poller.run())
            await asyncio.sleep(0.03)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertFalse(poller.stale)
        self.assertEqual(store.stale_reasons, [])


class FixedIntervalTest(unittest.TestCase):
    """固定周期模式：按 interval_ms 运行；与动态等级互斥。"""

    def test_fixed_cadence_runs_per_config(self) -> None:
        async def scenario():
            store = ListStore()
            poller = Poller(lambda: "s", store, interval_ms=30)
            poller.start()
            await asyncio.sleep(0.2)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertEqual(poller.fixed_interval_ms, 30)
        # 首拍立即 + 每 30ms 一拍：0.2s 内约 7 拍（留足调度抖动余量）
        self.assertGreaterEqual(len(store.samples), 4)
        self.assertLessEqual(len(store.samples), 9)
        self.assertFalse(poller.stale)

    def test_fixed_and_level_are_mutually_exclusive(self) -> None:
        with self.assertRaises(ValueError):
            Poller(lambda: "s", ListStore(), interval_ms=10,
                   level=SamplingLevel.IDLE)

    def test_apply_level_rejected_in_fixed_mode(self) -> None:
        poller = Poller(lambda: "s", ListStore(), interval_ms=10)
        with self.assertRaises(RuntimeError):
            poller.apply_level(SamplingLevel.PRECISION)

    def test_invalid_interval_and_timeout_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Poller(lambda: "s", ListStore(), interval_ms=0)
        with self.assertRaises(ValueError):
            Poller(lambda: "s", ListStore(), query_timeout_ms=0)

    def test_fixed_mode_keeps_cadence_on_failure(self) -> None:
        def broken():
            raise RuntimeError("离线")

        async def scenario():
            store = ListStore()
            poller = Poller(broken, store, interval_ms=20)
            poller.start()
            await asyncio.sleep(0.13)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertTrue(poller.stale)
        self.assertEqual(store.samples, [])
        # 固定周期不套用动态模式的 2000ms 失败退避：应多次重试
        self.assertGreaterEqual(len(store.stale_reasons), 3)


class DynamicModeTest(unittest.TestCase):
    """动态等级模式原有行为保持：失败后退避、成功后恢复。"""

    def test_dynamic_failure_backoff_preserved(self) -> None:
        def broken():
            raise RuntimeError("离线")

        async def scenario():
            store = ListStore()
            poller = Poller(broken, store)  # 缺省动态等级 IDLE(2000ms)
            poller.start()
            await asyncio.sleep(0.15)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertTrue(poller.stale)
        # 失败后退避 2000ms：0.15s 内只有首拍失败一次
        self.assertEqual(len(store.stale_reasons), 1)


class PrestartStateTest(unittest.TestCase):
    """启动前设置的等级/需求不丢失；start/stop 重复调用行为明确。"""

    def test_apply_level_before_start_is_kept(self) -> None:
        async def scenario():
            store = ListStore()
            poller = Poller(lambda: "s", store)
            poller.apply_level(SamplingLevel.PRECISION)  # 启动前设置
            self.assertEqual(poller.level, SamplingLevel.PRECISION)
            poller.start()
            await asyncio.sleep(0.7)
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        # PRECISION=200ms：0.7s 内约 3~4 拍；若启动前设置被丢弃则是 IDLE(2000ms) 仅 1 拍
        self.assertGreaterEqual(len(store.samples), 3)

    def test_manager_request_before_start_is_not_dropped(self) -> None:
        async def scenario():
            store = ListStore()
            poller = Poller(lambda: "s", store)
            manager = SamplingRequestManager(poller)
            request = manager.register(SamplingLevel.PRECISION, purpose="提前登记")
            self.assertEqual(poller.level, SamplingLevel.PRECISION)
            poller.start()
            await asyncio.sleep(0.7)
            manager.release(request)
            poller.stop()
            await poller.wait_stopped()
            return poller, store, manager

        poller, store, manager = asyncio.run(scenario())
        self.assertGreaterEqual(len(store.samples), 3)
        self.assertEqual(manager.effective_level, SamplingLevel.IDLE)
        self.assertEqual(poller.level, SamplingLevel.IDLE)

    def test_stop_before_start_is_noop(self) -> None:
        async def scenario():
            store = ListStore()
            poller = Poller(lambda: "s", store, interval_ms=20)
            poller.stop()  # 尚未启动：安全空操作，不影响后续 start
            self.assertFalse(poller.is_running)
            poller.start()
            await asyncio.sleep(0.4)  # 预算 ~20 拍，强容忍调度抖动（实测 0.06/0.15 均偶发不足）
            poller.stop()
            await poller.wait_stopped()
            return poller, store

        poller, store = asyncio.run(scenario())
        self.assertGreaterEqual(len(store.samples), 2)

    def test_repeated_stop_and_restart_after_stop(self) -> None:
        async def scenario():
            poller = Poller(lambda: "s", ListStore(), interval_ms=20)
            poller.start()
            await asyncio.sleep(0.03)
            poller.stop()
            await poller.wait_stopped()
            poller.stop()  # 重复 stop 安全
            self.assertFalse(poller.is_running)
            with self.assertRaises(RuntimeError):
                poller.start()  # 一次性生命周期：stop 后重启需新建实例

        asyncio.run(scenario())

    def test_wait_stopped_without_start_returns_immediately(self) -> None:
        async def scenario():
            poller = Poller(lambda: "s", ListStore())
            await asyncio.wait_for(poller.wait_stopped(), timeout=0.5)

        asyncio.run(scenario())


class PollerIsolationTest(unittest.TestCase):
    """多个独立 Poller 互不影响：一个失败不拖累另一个。"""

    def test_failure_in_one_poller_does_not_affect_other(self) -> None:
        def broken():
            raise RuntimeError("接口断连")

        async def scenario():
            good_store, bad_store = ListStore(), ListStore()
            good = Poller(lambda: "ok", good_store, interval_ms=20)
            bad = Poller(broken, bad_store, interval_ms=20)
            good.start()
            bad.start()
            await asyncio.sleep(0.15)
            good.stop()
            bad.stop()
            await good.wait_stopped()
            await bad.wait_stopped()
            return good, bad, good_store, bad_store

        good, bad, good_store, bad_store = asyncio.run(scenario())
        self.assertGreaterEqual(len(good_store.samples), 3)
        self.assertFalse(good.stale)
        self.assertEqual(good_store.stale_reasons, [])
        self.assertTrue(bad.stale)
        self.assertEqual(bad_store.samples, [])
        self.assertTrue(bad_store.stale_reasons)


if __name__ == "__main__":
    unittest.main()
