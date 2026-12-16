"""PTZ 采样缓存：有界环形缓冲保存最近 N 条采样 + 断连感知。

单 Loop 架构的数据落点（生产者在循环线程，消费者在用例主线程）：
  - 生产：Poller._sample_once -> append / mark_stale（core SampleStore 协议）；
  - 状态：stale / stale_reason 供消费方感知断连（历史样本保留，供诊断）；
  - 维护：clear 供用例阶段隔离；
  - 消费侧读取：snapshot 窗口拷贝、latest 现值（带新鲜度校验）、
    is_fresh 快路径探测；StaleSampleError 为 latest 的失败类型。

并发铁律：生产在循环线程、读取在用例主线程，凡碰共享状态（缓冲/stale）
一律先拿 self._lock；后续新增方法也必须遵守。
"""

import threading
import time
from collections import deque

from config import cfg
from core.ptz import PtzPosition

from .ptz_sample import PtzSample


class StaleSampleError(Exception):
    """缓存没有可用现值：空缓存 / 采样中断(stale) / 最新样本超龄。"""


class PtzStore:
    """有界环形缓冲：最新数据与历史窗口的唯一持有者。"""

    def __init__(self, maxlen: int | None = None):
        """maxlen 缺省按收敛需求推导：2×(stop_count+1)。

        判停窗口需要最近 stop_count+1 条采样，×2 留余量（证据归档/个别
        陈旧样本）；显式传入时校验至少放得下判停窗口——放不下则收敛
        永远不成立，构造期直接拒绝，不留隐性 bug。
        """
        t = cfg.thresholds.ptz
        if maxlen is None:
            maxlen = 2 * (t.stop_count + 1)
        if maxlen < t.stop_count + 1:
            raise ValueError(
                f"maxlen={maxlen} 放不下判停窗口"
                f"（需 >= stop_count+1={t.stop_count + 1}），收敛永远不成立"
            )
        self._buffer: deque[PtzSample] = deque(maxlen=maxlen)
        self._lock = threading.Lock()
        self._seq = 0
        self._stale = False
        self._stale_reason = ""

    # ---- SampleStore 协议（Poller 循环线程调用）----
    def append(self, position: PtzPosition) -> None:
        """盖序号戳包成 PtzSample 入缓冲（满则挤掉最旧）；新样本即恢复，自愈 stale。"""
        with self._lock:
            self._seq += 1
            self._buffer.append(PtzSample(seq=self._seq, position=position))
            self._stale = False
            self._stale_reason = ""

    def mark_stale(self, reason: str) -> None:
        """采样失败：置 stale 并记原因；缓冲保留历史供诊断，不清理。"""
        with self._lock:
            self._stale = True
            self._stale_reason = reason

    # ---- 消费侧读取（用例主线程调用）----
    def snapshot(self) -> list[PtzSample]:
        """整段窗口的拷贝（锁内一次性拷出，避免迭代撕裂）。

        返回新 list，消费方随便改不影响缓冲；stale 时照样返回旧样本
        （历史供诊断），要不要用由消费方组合 is_fresh 自行决定。
        """
        with self._lock:
            return list(self._buffer)

    def latest(self, max_age_ms: float | None = None) -> PtzSample:
        """最新采样（现值）；空缓存/stale/超龄抛 StaleSampleError，
        不把旧数据当现值用。max_age_ms 不传时只查空/stale，不管多旧。
        """
        with self._lock:
            if self._stale:
                raise StaleSampleError(f"采样中断: {self._stale_reason}")
            if not self._buffer:
                raise StaleSampleError("缓存为空：尚无采样")
            newest = self._buffer[-1]
            if max_age_ms is not None:
                ts = newest.position.timestamp_ms
                if ts is None:
                    raise StaleSampleError("样本缺时间戳，无法校验新鲜度")
                age = time.time() * 1000 - ts
                if age > max_age_ms:
                    raise StaleSampleError(
                        f"最新采样已 {age:.0f}ms（> {max_age_ms:.0f}ms）"
                    )
        return newest

    def is_fresh(self, max_age_ms: float) -> bool:
        """是否有一口够新的样本（判停快路径专用）。

        空缓存/stale/超龄一律 False；实现为 latest 的“会不会抛”，
        不重复判定逻辑。
        """
        try:
            self.latest(max_age_ms)
        except StaleSampleError:
            return False
        return True

    # ---- 状态（只读）----
    @property
    def stale(self) -> bool:
        """最近一次采样是否失败（成功采样后自动复位）。"""
        with self._lock:
            return self._stale

    @property
    def stale_reason(self) -> str:
        """最近一次采样失败的原因（无失败为空串）。"""
        with self._lock:
            return self._stale_reason

    # ---- 维护 ----
    def clear(self) -> None:
        """清空历史与 stale（用例阶段隔离）；序号继续单调不复位。"""
        with self._lock:
            self._buffer.clear()
            self._stale = False
            self._stale_reason = ""
