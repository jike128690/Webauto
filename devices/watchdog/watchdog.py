"""预览看门狗：20s 窗口判定页面出图，连续 2 个无图窗口停止测试会话。

判定节奏（全参数可配）：
    - 页面通道由常驻 poller 填充 store（500ms 一拍）；
    - RTSP 通道直接消费 devices/rtsp 的 RtspInfoStore（流元数据探测样本，
      15s 一拍，由 session 级 RtspStreamPoller 供数）；
    - 判定层（本模块）每 window_ms 醒一次，对窗口内样本判
      "有效帧数 >= min_valid_in_window"；
    - 连续 consecutive_windows 个无图窗口 -> 留证 -> 触发停止；
    - warmup_windows 个窗口跳过判定（会话刚启动/页面尚未首帧的抗抖动）。

RTSP 通道不参与停止决策（只记诊断）：页面无图 + RTSP 流正常 = 页面/浏览器层
问题；页面无图且 RTSP 流异常 = 设备未出流或流服务异常。
"""

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from config.logger import logger
from core.vision.evidence import EvidenceStore

from .stop_controller import StopController


@dataclass(frozen=True)
class WatchdogVerdict:
    """一个判定窗口的结论（跨线程读：BRT 写一次性 frozen 对象，主线程只读）。"""

    window_start_ms: float
    window_end_ms: float
    page_ok: bool
    page_valid: int
    page_total: int
    rtsp_ok: bool | None  # None = RTSP 通道不可用（启动失败/未配置）
    rtsp_valid: int
    rtsp_total: int
    missed_windows: int  # 截至本窗口的连续无图计数

    def diagnose(self) -> str:
        """交叉诊断文本（停止时随证据归档）。"""
        page_desc = "页面有图" if self.page_ok else "页面无图"
        if self.rtsp_ok is None:
            rtsp_desc = "RTSP 通道不可用"
        else:
            rtsp_desc = ("RTSP 流正常" if self.rtsp_ok
                         else "RTSP 流异常（探测失败/超时）")
        if self.page_ok:
            conclusion = "预览正常"
        elif self.rtsp_ok is None:
            conclusion = "页面无图（RTSP 通道不可用，无法交叉定位）"
        elif self.rtsp_ok:
            conclusion = "页面无图但 RTSP 流正常 -> 页面/浏览器层问题（WebRTC 断流）"
        else:
            conclusion = "页面无图且 RTSP 流异常 -> 设备未出流或流服务异常，设备侧问题"
        return (
            f"{page_desc}（{self.page_valid}/{self.page_total} 有效帧），"
            f"{rtsp_desc}（{self.rtsp_valid}/{self.rtsp_total} 有效帧）"
            f"；连续无图窗口 {self.missed_windows}。结论: {conclusion}"
        )


class PreviewWatchdog:
    """常驻看门狗协程：run_forever 经 BrowserRuntime.spawn 启动。"""

    def __init__(
        self,
        page_store,
        rtsp_store: Any | None,
        *,
        stop: StopController,
        close_page: Callable[[], Awaitable[None]] | None = None,
        window_ms: float = 20000,
        min_valid_in_window: int = 3,
        consecutive_windows: int = 2,
        warmup_windows: int = 1,
        rtsp_min_valid: int = 1,
        evidence_root: Path | None = None,
    ):
        """close_page=无图停止时关闭页面上下文的协程工厂（打断当前用例，
        如 async BrowserContext.close）；evidence_root=证据目录根（None 不落盘）。"""
        self.page_store = page_store
        self.rtsp_store = rtsp_store
        self._stop = stop
        self._close_page = close_page
        self._window_ms = window_ms
        self._min_valid = min_valid_in_window
        self._consecutive = consecutive_windows
        self._rtsp_min_valid = rtsp_min_valid
        self._evidence_root = evidence_root
        self._missed = 0
        self._warmups_left = warmup_windows
        #: 最近一次窗口判定结论（主线程经 WatchdogService 读取）
        self.latest_verdict: WatchdogVerdict | None = None

    async def run_forever(self) -> None:
        """常驻循环：每窗口睡醒 -> 判定 -> 计数；触发停止后自然返回。"""
        while True:
            await asyncio.sleep(self._window_ms / 1000)
            verdict = self._judge_window(time.time() * 1000)
            self.latest_verdict = verdict
            logger.debug(f"watchdog 窗口判定: {verdict.diagnose()}")
            if self._warmups_left > 0:
                self._warmups_left -= 1
                continue
            if verdict.page_ok:
                self._missed = 0
                continue
            self._missed += 1
            if self._missed >= self._consecutive:
                await self._trigger_stop(verdict)
                return

    # ---- 判定 ----
    def _judge_window(self, now_ms: float) -> WatchdogVerdict:
        """窗口判定：窗口内样本有效计数 >= min_valid 即有图。

        页面通道按帧计数（500ms 一拍，阈值 3 帧容忍高丢拍率）；RTSP 通道按
        探测次数计数（15s 一拍、20s 窗口期望 1~2 拍，阈值 rtsp_min_valid=1
        即窗口内至少一次探测成功）。stale 样本自然为 ok=False。
        """
        start_ms = now_ms - self._window_ms
        page_valid, page_total = self._count_ok(self.page_store, start_ms, now_ms)
        if self.rtsp_store is not None:
            rtsp_valid, rtsp_total = self._count_ok(self.rtsp_store, start_ms, now_ms)
            rtsp_ok = rtsp_valid >= self._rtsp_min_valid
        else:
            rtsp_valid, rtsp_total, rtsp_ok = 0, 0, None
        page_ok = page_valid >= self._min_valid
        return WatchdogVerdict(
            window_start_ms=start_ms,
            window_end_ms=now_ms,
            page_ok=page_ok,
            page_valid=page_valid,
            page_total=page_total,
            rtsp_ok=rtsp_ok,
            rtsp_valid=rtsp_valid,
            rtsp_total=rtsp_total,
            missed_windows=self._missed,
        )

    @staticmethod
    def _count_ok(store, start_ms: float, end_ms: float) -> tuple[int, int]:
        """窗口内样本数与有效样本数（快照拷贝，锁外统计）。"""
        samples = [s for s in store.snapshot() if start_ms <= s.timestamp_ms <= end_ms]
        return sum(1 for s in samples if s.ok), len(samples)

    # ---- 停止 ----
    async def _trigger_stop(self, verdict: WatchdogVerdict) -> None:
        """停止流程：留证 -> 置停止标志 -> 关页面（打断当前用例的下一步操作）。"""
        reason = (
            f"预览无图: {verdict.diagnose()} "
            f"（窗口 [{verdict.window_start_ms:.0f}, "
            f"{verdict.window_end_ms:.0f}]ms）"
        )
        logger.error(f"watchdog 触发停止: {reason}")
        self._save_evidence(verdict)
        self._stop.trigger(reason)
        if self._close_page is not None:
            try:
                await self._close_page()
            except Exception as exc:  # 关页面失败不吞停止语义
                logger.warning(f"watchdog 关闭页面失败（不影响停止）: {exc}")

    def _save_evidence(self, verdict: WatchdogVerdict) -> None:
        """窗口证据归档：样本序列 JSON + 最后有效帧 PNG + 诊断文本。"""
        if self._evidence_root is None:
            return
        try:
            store = EvidenceStore(self._evidence_root / time.strftime("%Y%m%d_%H%M%S"))
            last_valid = None
            for sample in reversed(list(self.page_store.snapshot())):
                if sample.ok:
                    last_valid = sample
                    break
            summary = {
                "verdict": {
                    "window_start_ms": verdict.window_start_ms,
                    "window_end_ms": verdict.window_end_ms,
                    "page_ok": verdict.page_ok,
                    "page_valid": verdict.page_valid,
                    "page_total": verdict.page_total,
                    "rtsp_ok": verdict.rtsp_ok,
                    "rtsp_valid": verdict.rtsp_valid,
                    "rtsp_total": verdict.rtsp_total,
                    "missed_windows": verdict.missed_windows,
                },
                "diagnose": verdict.diagnose(),
                "page_samples": [
                    {
                        "timestamp_ms": s.timestamp_ms,
                        "ok": s.ok,
                        "reason": s.reason,
                        "metrics": s.metrics,
                    }
                    for s in self.page_store.snapshot()
                ],
            }
            if self.rtsp_store is not None:
                summary["rtsp_samples"] = [
                    {
                        "timestamp_ms": s.timestamp_ms,
                        "ok": s.ok,
                        "reason": s.reason,
                        "metrics": s.metrics,
                    }
                    for s in self.rtsp_store.snapshot()
                ]
            store.save_json("watchdog_verdict", summary)
            if last_valid is not None and last_valid.frame is not None:
                store.save_frame(last_valid.frame, "last_valid_frame")
        except Exception as exc:
            logger.warning(f"watchdog 证据归档失败（不影响停止）: {exc}")
