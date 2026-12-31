# -*- coding: utf-8 -*-
"""看门狗总装：页面通道 poller + 看门狗协程 + 停止控制，一行起停。

起停顺序（与 conftest 夹具的 teardown 对齐）：
    start: 页面通道 poller -> 看门狗常驻协程
    stop:  看门狗协程取消 -> 页面 poller 停止
           （浏览器/事件循环的关闭由持有方负责，见 conftest）

RTSP 交叉诊断数据不再自建帧轮询：直接消费 devices/rtsp 的 RtspInfoStore
（RtspStreamPoller session 级常驻供数，rtsp_store=None 表示通道未接入）。
"""

from pathlib import Path
from typing import Any

from config.logger import logger

from devices.rtsp import RtspInfoStore
from devices.web_preview import PreviewFrameStore

from .frame_pollers import PreviewFramePoller
from .stop_controller import StopController
from .watchdog import PreviewWatchdog, WatchdogVerdict


class WatchdogService:
    """预览看门狗会话总装（持有 BRT 句柄与 async page/context）。"""

    def __init__(
        self,
        runtime,
        async_page,
        context: Any,
        *,
        rtsp_store: RtspInfoStore | None = None,
        page_interval_ms: float = 500,
        window_ms: float = 20000,
        min_valid_in_window: int = 3,
        consecutive_windows: int = 2,
        warmup_windows: int = 1,
        rtsp_min_valid: int = 1,
        evidence_root: Path | None = None,
    ):
        """context=async BrowserContext（无图停止时经 close_page 打断当前用例）；
        rtsp_store=RTSP 流信息缓存（RtspStreamPoller 供数；None 通道不可用）。"""
        self.stop_controller = StopController()
        self._runtime = runtime
        self._context = context
        self.rtsp_store = rtsp_store

        def keep(interval_ms: float) -> int:
            """store 容量 = 1.5 个窗口样本数 + 余量（窗口判定要窗口内全样本）。"""
            return int(window_ms / interval_ms * 1.5) + 2

        page_store = PreviewFrameStore(keep_frames=keep(page_interval_ms))
        self.page_store = page_store
        self._page_poller = PreviewFramePoller(
            runtime, async_page, store=page_store,
            interval_ms=page_interval_ms)

        self._watchdog = PreviewWatchdog(
            page_store, rtsp_store,
            stop=self.stop_controller,
            close_page=context.close,
            window_ms=window_ms,
            min_valid_in_window=min_valid_in_window,
            consecutive_windows=consecutive_windows,
            warmup_windows=warmup_windows,
            rtsp_min_valid=rtsp_min_valid,
            evidence_root=evidence_root,
        )
        self._watchdog_task = None

    # ---- 状态（主线程读取）----
    @property
    def rtsp_available(self) -> bool:
        """RTSP 流信息通道是否有成功样本（store 未接入或全失败时为 False）。"""
        if self.rtsp_store is None:
            return False
        return any(s.ok for s in self.rtsp_store.snapshot())

    @property
    def latest_verdict(self) -> WatchdogVerdict | None:
        """最近一次窗口判定结论（尚无判定时为 None）。"""
        return self._watchdog.latest_verdict

    # ---- 生命周期 ----
    def start(self) -> None:
        """启动全部组件（RTSP 流信息由 session 级 RtspStreamPoller 独立供数）。"""
        self._page_poller.start()
        self._watchdog_task = self._runtime.spawn(
            self._watchdog.run_forever())
        logger.info(
            "预览看门狗已启动（页面通道就绪，RTSP 流信息通道{}）".format(
                "已接入" if self.rtsp_store is not None else "未接入"))

    def stop(self) -> None:
        """按依赖逆序收尾（幂等；单项失败继续关下一项）。"""
        if self._watchdog_task is not None:
            try:
                self._runtime.run(
                    self._runtime.cancel_task(self._watchdog_task),
                    timeout_s=10)
            except Exception as exc:
                logger.warning(f"看门狗协程停止异常: {exc}")
            self._watchdog_task = None
        try:
            self._page_poller.stop()
        except Exception as exc:
            logger.warning(f"采样通道停止异常: {exc}")
