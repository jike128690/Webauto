# -*- coding: utf-8 -*-
"""RTSP 流信息轮询装配（bootstrap）：专线程事件循环驱动 core Poller。

与 devices.ptz.PtzPoller 同构（devices/rtsp 域的"总装"件）：

  用例主线程（同步世界）
      with RtspStreamPoller() as rtsp:        # start/stop 生命周期
          rtsp.store.latest(max_age_ms=...)   # 读流参数样本
  专线程（独立 asyncio 事件循环）
      Poller 固定周期经 asyncio.to_thread(probe) 执行 ffprobe 探流，
      写入 RtspInfoStore；探测失败 mark_stale，成功自愈，节拍不变。

与 PtzPoller 的差异（刻意）：
  - 固定周期模式（流参数低频变化，不参与 SamplingLevel 等级切换）；
  - query 附带后台 GOP 估算：estimate_gop 需读 300 帧（约 40s），不进
    周期拍——start() 后由独立守护线程估算一次，完成后写入 self.gop_frames，
    后续样本自动携带；估算前/失败的样本 gop_frames 为 None。

同步 probe 无法被 Poller 强杀（只能取消等待）：ffprobe 自身 -timeout 8s
保证进程退出，与 PtzPoller 对同步 HTTP 的边界同款。
"""

import asyncio
import threading
import time

from config import cfg
from config.logger import logger
from core.polling import Poller

from .info_store import RtspInfoStore
from .probe import estimate_gop, probe_stream
from .stream_info import build_stream_info, RtspStreamInfo


class RtspStreamPoller:
    """RTSP 流信息轮询服务：专线程周期探流，向主线程暴露 store 与最新 GOP。"""

    #: 启动/停止握手超时（秒）
    _HANDSHAKE_TIMEOUT_S = 5.0

    def __init__(
        self,
        url: str | None = None,
        *,
        probe=None,
        gop_fn=None,
        store: RtspInfoStore | None = None,
        keep_frames: int | None = None,
        interval_ms: float | None = None,
        query_timeout_ms: float | None = None,
        gop_frames: int | None = None,
        ffprobe_path: str | None = None,
    ):
        """参数缺省读 config rtsp 段；probe/gop_fn 供测试注入假探针离线跑。"""
        url = url or cfg.rtsp.url
        interval_ms = (
            cfg.rtsp.info.interval_ms if interval_ms is None else interval_ms
        )
        query_timeout_ms = (
            cfg.rtsp.info.query_timeout_ms
            if query_timeout_ms is None
            else query_timeout_ms
        )
        keep_frames = (
            cfg.rtsp.info.keep_frames if keep_frames is None else keep_frames
        )
        gop_frames = cfg.rtsp.info.gop_frames if gop_frames is None else gop_frames
        if interval_ms <= 0:
            raise ValueError("interval_ms 必须为正数")
        if query_timeout_ms is not None and query_timeout_ms <= 0:
            raise ValueError("query_timeout_ms 必须为正数")
        if keep_frames < 1:
            raise ValueError("keep_frames 必须为正数")
        if gop_frames < 0:
            raise ValueError("gop_frames 不能为负数")
        self.url = url
        self.store = store if store is not None else RtspInfoStore(keep_frames)
        self.interval_ms = interval_ms
        self._probe = probe or (
            lambda: probe_stream(url, ffprobe_path=ffprobe_path)
        )
        self._gop_fn = gop_fn or (
            lambda: estimate_gop(
                url, ffprobe_path=ffprobe_path, frame_count=gop_frames)
        )
        self.gop_frames: float | None = None  # 后台估算结果（None=未完成/未启用）
        self._gop_enabled = gop_frames > 0
        self._poller = Poller(self._query, self.store,
                              interval_ms=interval_ms,
                              query_timeout_ms=query_timeout_ms)
        self._thread: threading.Thread | None = None
        self._gop_thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ready = threading.Event()  # 主线程 <- 专线程：启动就绪
        self._stop_requested = asyncio.Event()  # 循环内等待停止请求
        self._stopped_once = False

    # ---- 生命周期（与 PtzPoller 同款） ----
    @property
    def is_running(self) -> bool:
        """专线程与探流循环是否在运行。"""
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        """启动专线程事件循环与探流循环（运行中幂等；stop 后不可重启）。

        start 只起线程，不握手设备——首次探流在首拍执行，失败按 stale 呈现，
        不阻塞用例启动。
        """
        if self._stopped_once:
            raise RuntimeError("RtspStreamPoller 为一次性生命周期，重启请新建实例")
        if self.is_running:
            return
        self._ready.clear()
        self._thread = threading.Thread(
            target=self._run_loop, name="rtsp-stream-poller", daemon=True
        )
        self._thread.start()
        if self._gop_enabled:
            self._gop_thread = threading.Thread(
                target=self._gop_worker, name="rtsp-gop-probe", daemon=True
            )
            self._gop_thread.start()
        if not self._ready.wait(timeout=self._HANDSHAKE_TIMEOUT_S):
            raise RuntimeError("RTSP 流信息轮询循环启动超时")
        logger.info(f"RTSP 流信息轮询已启动（专线程，{self.interval_ms:g}ms/拍）: {self.url}")

    def stop(self) -> None:
        """请求停止并等专线程收尾（幂等；超时抛 TimeoutError）。"""
        if not self.is_running:
            return
        self._loop.call_soon_threadsafe(self._stop_requested.set)
        # Thread.join() 返回 None，是否超时必须用 is_alive() 判断
        self._thread.join(timeout=self._HANDSHAKE_TIMEOUT_S)
        if self._thread.is_alive():
            raise TimeoutError("RTSP 流信息轮询循环停止超时")
        self._stopped_once = True
        logger.info("RTSP 流信息轮询已停止")

    def __enter__(self) -> "RtspStreamPoller":
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()

    # ---- 内部 ----
    def _query(self) -> RtspStreamInfo:
        """探流一拍（Poller 的 query 角色）：probe -> 结构化样本（携最新 GOP）。"""
        raw = self._probe()
        info = build_stream_info(raw, time.time() * 1000, self.gop_frames)
        logger.debug(f"RTSP 流参数: {info.codec} {info.width}x{info.height} "
                     f"{info.bit_rate_kbps}Kbps {info.r_frame_rate}fps")
        return info

    def _gop_worker(self) -> None:
        """后台 GOP 估算（一次）：成功写 self.gop_frames，失败仅告警不打扰轮询。"""
        try:
            gop = self._gop_fn()
        except Exception as e:  # noqa: BLE001 - 估算失败不影响主链路
            logger.warning(f"RTSP GOP 估算失败（样本 gop_frames 将为 None）: {e}")
            return
        if gop is None:
            logger.warning("RTSP GOP 估算未得到结果（I 帧不足或探测失败）")
            return
        self.gop_frames = gop
        logger.info(f"RTSP GOP 估算完成: 平均每 {gop} 帧一个 I 帧")

    def _run_loop(self) -> None:
        """专线程主体：独立事件循环内跑 _serve，协程返回即自然收尾。"""
        self._loop = asyncio.new_event_loop()
        try:
            asyncio.set_event_loop(self._loop)
            self._loop.run_until_complete(self._serve())
        finally:
            self._loop.close()
            self._loop = None

    async def _serve(self) -> None:
        """循环线程主协程：启动探流 -> 常驻等待停止请求 -> 有序收尾。"""
        self._poller.start()
        self._ready.set()
        await self._stop_requested.wait()
        self._poller.stop()
        await self._poller.wait_stopped()
