"""看门狗总装：双通道 poller + 看门狗协程 + 停止控制，一行起停。

起停顺序（与 conftest 夹具的 teardown 对齐）：
    start: RTSP 帧源（阻塞等首帧，失败降级为仅页面通道）
           -> 双通道 poller -> 看门狗常驻协程
    stop:  看门狗协程取消 -> poller 逐个停止 -> RTSP 帧源停止
           （浏览器/事件循环的关闭由持有方负责，见 conftest）
"""

from pathlib import Path
from typing import Any

from config.logger import logger
from devices.web_preview import PreviewFrameStore
from media.rtsp_source import RtspFrameSource

from .frame_pollers import PreviewFramePoller, RtspFramePoller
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
        rtsp_url: str | None,
        page_interval_ms: float = 1000,
        rtsp_interval_ms: float = 2000,
        window_ms: float = 20000,
        min_valid_in_window: int = 3,
        consecutive_windows: int = 2,
        warmup_windows: int = 1,
        evidence_root: Path | None = None,
    ):
        """context=async BrowserContext（无图停止时经 close_page 打断当前用例）。"""
        self.stop_controller = StopController()
        self._runtime = runtime
        self._context = context

        def keep(interval_ms: float) -> int:
            """store 容量 = 1.5 个窗口样本数 + 余量（窗口判定要窗口内全样本）。"""
            return int(window_ms / interval_ms * 1.5) + 2

        page_store = PreviewFrameStore(keep_frames=keep(page_interval_ms))
        self.page_store = page_store
        self._page_poller = PreviewFramePoller(
            runtime, async_page, store=page_store, interval_ms=page_interval_ms
        )

        self._rtsp_source = RtspFrameSource(rtsp_url) if rtsp_url else None
        self._rtsp_available = False
        rtsp_store: PreviewFrameStore | None = None
        self._rtsp_poller: RtspFramePoller | None = None
        if self._rtsp_source is not None:
            rtsp_store = PreviewFrameStore(keep_frames=keep(rtsp_interval_ms))
            self._rtsp_poller = RtspFramePoller(
                runtime,
                self._rtsp_source,
                store=rtsp_store,
                interval_ms=rtsp_interval_ms,
            )

        self._watchdog = PreviewWatchdog(
            page_store,
            rtsp_store,
            stop=self.stop_controller,
            close_page=context.close,
            window_ms=window_ms,
            min_valid_in_window=min_valid_in_window,
            consecutive_windows=consecutive_windows,
            warmup_windows=warmup_windows,
            evidence_root=evidence_root,
        )
        self._watchdog_task = None

    # ---- 状态（主线程读取）----
    @property
    def rtsp_available(self) -> bool:
        """RTSP 通道是否启动成功（False 时诊断表显示"通道不可用"）。"""
        return self._rtsp_available

    @property
    def latest_verdict(self) -> WatchdogVerdict | None:
        """最近一次窗口判定结论（尚无判定时为 None）。"""
        return self._watchdog.latest_verdict

    # ---- 生命周期 ----
    def start(self) -> None:
        """启动全部组件；RTSP 启动失败降级为仅页面通道（诊断可定位但不阻塞）。"""
        if self._rtsp_source is not None:
            try:
                self._rtsp_source.start()
                self._rtsp_available = True
            except Exception as exc:
                logger.warning(f"RTSP 帧源启动失败，降级为仅页面通道: {exc}")
                self._rtsp_source = None
                self._rtsp_poller = None
                self._watchdog.rtsp_store = None
        self._page_poller.start()
        if self._rtsp_poller is not None:
            self._rtsp_poller.start()
        self._watchdog_task = self._runtime.spawn(self._watchdog.run_forever())
        logger.info(
            "预览看门狗已启动（页面通道就绪，RTSP 通道{}）".format(
                "就绪" if self._rtsp_available else "不可用"
            )
        )

    def stop(self) -> None:
        """按依赖逆序收尾（幂等；单项失败继续关下一项）。"""
        if self._watchdog_task is not None:
            try:
                self._runtime.run(
                    self._runtime.cancel_task(self._watchdog_task), timeout_s=10
                )
            except Exception as exc:
                logger.warning(f"看门狗协程停止异常: {exc}")
            self._watchdog_task = None
        for poller in (self._page_poller, self._rtsp_poller):
            if poller is None:
                continue
            try:
                poller.stop()
            except Exception as exc:
                logger.warning(f"采样通道停止异常: {exc}")
        if self._rtsp_source is not None:
            try:
                self._rtsp_source.stop()
            except Exception as exc:
                logger.warning(f"RTSP 帧源停止异常: {exc}")
