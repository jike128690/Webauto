"""双通道常驻帧轮询：页面预览 + RTSP 流（宿主均为 BrowserRuntime loop）。

与 devices.ptz.PtzPoller 对称的装配层，差别在 query 形态与宿主：
    - PreviewFramePoller.query：loop 内 await 元素截图（Page 绑定 loop）；
    - RtspFramePoller.query：阻塞管道读帧丢 to_thread（capture 自带超时）；
    - 均为 core.Poller 固定周期模式（不参与 SamplingLevel 等级切换），
      store 走 PreviewFrameStore（append/mark_stale 天然满足 SampleStore 协议）。

页面通道采样 500ms 一拍；RTSP 通道 2s 一拍；20s 判定窗口由 PreviewWatchdog 消费。
"""

import asyncio
import time

import cv2
import numpy as np

from config.logger import logger
from core.polling import Poller
from devices.web_preview import PreviewFrameStore
from devices.web_preview.frame_health import FrameHealthAnalyzer
from devices.web_preview.preview_poller_types import PreviewFrameHealth
from media.base import Frame

#: 预览视频元素（与 browser/preview/preview_page.py::MEDIA_PLAYER 同值；
#: 分层上 devices 不 import browser，故各自字面量维护）
MEDIA_PLAYER = "#rtc_media_player"


class PreviewFramePoller:
    """页面预览常驻采样：core Poller 固定周期，截图 query 直连 BRT loop。"""

    def __init__(
        self,
        runtime,
        async_page,
        *,
        selector: str = MEDIA_PLAYER,
        analyzer: FrameHealthAnalyzer | None = None,
        store: PreviewFrameStore | None = None,
        interval_ms: float = 500,
        query_timeout_ms: float = 35000,
    ):
        """async_page=BRT loop 内的 playwright async Page（非同步代理）。"""
        self.store = store if store is not None else PreviewFrameStore(keep_frames=100)
        self._runtime = runtime
        self._page = async_page
        self._selector = selector
        self._analyzer = analyzer if analyzer is not None else FrameHealthAnalyzer()
        self._poller = Poller(
            self._query,
            self.store,
            interval_ms=interval_ms,
            query_timeout_ms=query_timeout_ms,
        )

    async def _query(self) -> PreviewFrameHealth:
        """采一拍：元素截图（loop 内）+ 判定（CPU 活就地做，微秒级）。"""
        png = await self._page.locator(self._selector).screenshot()
        image = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise RuntimeError("页面截图解码失败")
        result = self._analyzer.analyze(Frame(time.time() * 1000, image, "brt_preview"))
        logger.debug(f"预览帧: ok={result.ok} {result.reason} {result.metrics}")
        return result

    def start(self) -> None:
        """启动常驻采样（Poller.start 需在 loop 内调用，经桥投递）。"""

        async def _start() -> None:
            self._poller.start()

        self._runtime.run(_start())

    def stop(self) -> None:
        """停止采样并等当前拍结束（Poller 一次性生命周期，重启请新建）。"""

        async def _stop() -> None:
            self._poller.stop()
            await self._poller.wait_stopped()

        self._runtime.run(_stop(), timeout_s=20)


class RtspFramePoller:
    """RTSP 流常驻采样：阻塞 capture 丢线程池，超时按采样失败标 stale。"""

    def __init__(
        self,
        runtime,
        source,
        *,
        analyzer: FrameHealthAnalyzer | None = None,
        store: PreviewFrameStore | None = None,
        interval_ms: float = 2000,
        query_timeout_ms: float = 12000,
    ):
        """source=FrameSource 协议对象（如 media.rtsp_source.RtspFrameSource）。"""
        self.store = store if store is not None else PreviewFrameStore(keep_frames=30)
        self._runtime = runtime
        self._source = source
        self._analyzer = analyzer if analyzer is not None else FrameHealthAnalyzer()
        self._poller = Poller(
            self._query,
            self.store,
            interval_ms=interval_ms,
            query_timeout_ms=query_timeout_ms,
        )

    async def _query(self) -> PreviewFrameHealth:
        """采一拍：capture 阻塞读帧（线程池）+ 判定。"""
        frame = await asyncio.to_thread(self._source.capture)
        result = self._analyzer.analyze(frame)
        logger.debug(f"RTSP 帧: ok={result.ok} {result.reason} {result.metrics}")
        return result

    def start(self) -> None:
        """启动常驻采样（FrameSource 自身的 start 由持有方先行调用）。"""

        async def _start() -> None:
            self._poller.start()

        self._runtime.run(_start())

    def stop(self) -> None:
        """停止采样并等当前拍结束。"""

        async def _stop() -> None:
            self._poller.stop()
            await self._poller.wait_stopped()

        self._runtime.run(_stop(), timeout_s=20)
