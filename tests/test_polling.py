# -*- coding: utf-8 -*-
"""core.polling / polls 单元测试：轮询基类与 PTZ 停止轮询（mock 采样，不连设备）。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import asyncio
import unittest

from client.base_client import TransportError
from config import cfg
from core.polling import BasePoll, create_poll
from core.ptz import PtzPosition
from polls import PtzStoppedPoll


class _FakePoll(BasePoll):
    """测试用轮询器：check 调用次数达到 succeed_at 后返回 True。"""

    def __init__(self, succeed_at: int, **kwargs):
        super().__init__(**kwargs)
        self.succeed_at = succeed_at
        self.checks = 0

    async def check(self) -> bool:
        self.checks += 1
        return self.checks >= self.succeed_at


class BasePollTest(unittest.TestCase):
    """基类轮询语义：首轮立即 check、条件满足返回 True、超时抛 TimeoutError。"""

    def test_condition_met_returns_true(self):
        poll = _FakePoll(succeed_at=3, interval=0.001, timeout=1)
        self.assertTrue(asyncio.run(poll.run()))
        self.assertEqual(poll.checks, 3)

    def test_first_check_immediate(self):
        # 首轮立即 check：条件首轮即满足时，interval 再大也不影响
        poll = _FakePoll(succeed_at=1, interval=999, timeout=1)
        self.assertTrue(asyncio.run(poll.run()))
        self.assertEqual(poll.checks, 1)

    def test_timeout_raises(self):
        poll = _FakePoll(succeed_at=10 ** 9, interval=0.001, timeout=0.05)
        with self.assertRaises(TimeoutError):
            asyncio.run(poll.run())


class PtzStoppedPollTest(unittest.TestCase):
    """PTZ 停止轮询：采样收敛判定复用 is_converged，参数取自 config。"""

    @staticmethod
    def _pos(pan: float = 0.0) -> PtzPosition:
        return PtzPosition(pan=pan, tilt=0, zoom=0)

    def test_defaults_from_config(self):
        t = cfg.thresholds.ptz
        poll = PtzStoppedPoll(self._pos)
        self.assertEqual(poll.interval, t.poll_interval_ms / 1000)
        self.assertEqual(poll.timeout, t.poll_timeout_ms / 1000)
        self.assertEqual(poll.count, t.stop_count)

    def test_stopped_when_samples_converge(self):
        # 静止读数：需要 count+1 个采样（count 段相邻位移全部收敛）
        readings = [self._pos(1000)] * 10
        poll = PtzStoppedPoll(lambda: readings.pop(0),
                              interval=0.001, timeout=1)
        self.assertTrue(asyncio.run(poll.run()))
        self.assertEqual(len(poll.samples),
                         cfg.thresholds.ptz.stop_count + 1)

    def test_moving_then_stopped(self):
        # 前 3 个采样在移动（每步 100°，远超收敛阈值），之后静止在 30000：
        # 需要最后 count+1 个采样全部静止才收敛 -> 共 3+count+1 次采样
        t = cfg.thresholds.ptz
        readings = ([self._pos(0), self._pos(10000), self._pos(20000)]
                    + [self._pos(30000)] * (t.stop_count + 5))
        poll = PtzStoppedPoll(lambda: readings.pop(0),
                              interval=0.001, timeout=1)
        self.assertTrue(asyncio.run(poll.run()))
        self.assertEqual(len(poll.samples), 3 + t.stop_count + 1)

    def test_query_error_propagates(self):
        # 传输层重试耗尽后的接口异常直接上抛，由调用方处理
        def broken_query():
            raise TransportError("接口断连")

        poll = PtzStoppedPoll(broken_query, interval=0.001, timeout=0.5)
        with self.assertRaises(TransportError):
            asyncio.run(poll.run())


class FactoryTest(unittest.TestCase):
    """轮询工厂：按名创建 + 未知名报错。"""

    def test_create_ptz_stopped(self):
        poll = create_poll("ptz_stopped",
                           query=lambda: PtzPosition(0, 0, 0),
                           interval=0.001, timeout=0.5)
        self.assertIsInstance(poll, PtzStoppedPoll)

    def test_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            create_poll("nonexistent")


if __name__ == "__main__":
    unittest.main()
