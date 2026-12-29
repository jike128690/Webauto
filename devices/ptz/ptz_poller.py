"""PTZ 采样装配（bootstrap）：专线程事件循环驱动 core Poller，接通 PtzClient -> PtzStore。

架构位置（devices/ptz 域适配层的“总装”件，新链路的电源开关）：

  用例主线程（同步世界）
      with PtzPoller() as ptz:                       # start/stop 生命周期
          StopDetector(ptz.store, ptz.manager).assert_stopped()
  专线程（独立 asyncio 事件循环）
      Poller 每拍经 asyncio.to_thread(query) 查询设备写入 ptz_store；
      节奏由 SamplingRequestManager 驱动（消费方经 manager 登记需求，
      Poller 经 asyncio.Event 唤醒即时切换等级）。

停止路径（run_until_complete(_serve())，刻意不用 run_forever + loop.stop）：
  stop() 只经 call_soon_threadsafe 置位停止事件；专线程的 _serve 协程
  自行收尾（停采样 -> 等任务退出）后返回，run_until_complete 随之自然
  结束并关闭循环。曾在协程内直接 loop.stop() 导致 run_forever 丢弃
  排队中的完成回调（run_coroutine_threadsafe 的 future 永不 resolve，
  stop() 假超时），故弃用该路径。

与骨架初版说明的差异：样本封装（seq 盖戳/包 PtzSample）已移入
ptz_store.append 实现，本模块只剩装配职责（query 注入 + 专线程 + 生命周期）。

一次性生命周期：core Poller 的唤醒事件绑定首个事件循环，stop 后不可再
start（重启请新建实例；测试 fixture 每次新建天然满足）。
"""

import asyncio
import threading

from client.ptz_client import PtzClient
from config.logger import logger
from core.polling import Poller, SamplingLevel, SamplingRequestManager

from .ptz_store import PtzStore


class PtzPoller:
    """PTZ 采样服务：专线程常驻采样，向主线程暴露 store 与需求管理。"""

    #: 启动/停止握手超时（秒）
    _HANDSHAKE_TIMEOUT_S = 5.0

    def __init__(
        self,
        query=None,
        store: PtzStore | None = None,
        *,
        level: SamplingLevel = SamplingLevel.IDLE,
    ):
        """query 缺省为 PtzClient.from_config().get_position（测试注入假查询即可离线跑）。"""
        if query is None:
            query = PtzClient.from_config().get_position
        self.store = store if store is not None else PtzStore()
        self._poller = Poller(self._with_debug_log(query), self.store, level=level)
        #: 需求管理入口：消费方（StopDetector 等）经此登记采样节奏
        self.manager = SamplingRequestManager(self._poller)
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ready = threading.Event()  # 主线程 <- 专线程：启动就绪
        self._stop_requested = asyncio.Event()  # 循环内等待停止请求
        self._stopped_once = False

    # ---- 生命周期 ----
    @property
    def is_running(self) -> bool:
        """专线程与采样循环是否在运行。"""
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        """启动专线程事件循环与采样循环（运行中幂等；stop 后不可重启）。"""
        if self._stopped_once:
            raise RuntimeError("PtzPoller 为一次性生命周期，重启请新建实例")
        if self.is_running:
            return
        self._ready.clear()
        self._thread = threading.Thread(
            target=self._run_loop, name="ptz-poller", daemon=True
        )
        self._thread.start()
        if not self._ready.wait(timeout=self._HANDSHAKE_TIMEOUT_S):
            raise RuntimeError("PTZ 采样循环启动超时")
        logger.info("PTZ 采样循环已启动（专线程）")

    def stop(self) -> None:
        """请求停止并等专线程收尾（幂等；超时抛 TimeoutError）。

        只投递停止事件；收尾（停采样循环、等任务退出、关事件循环）由
        专线程的 _serve 协程完成——run_until_complete 的自然结束保证
        已排队的完成回调都跑完，主线程只等线程 join。
        """
        if not self.is_running:
            return
        self._loop.call_soon_threadsafe(self._stop_requested.set)
        # 注意：Thread.join() 返回 None（不像 Event.wait 返回布尔），
        # 是否超时必须用 is_alive() 判断
        self._thread.join(timeout=self._HANDSHAKE_TIMEOUT_S)
        if self._thread.is_alive():
            raise TimeoutError("PTZ 采样循环停止超时")
        self._stopped_once = True
        logger.info("PTZ 采样循环已停止")

    def __enter__(self) -> "PtzPoller":
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()

    # ---- 内部 ----
    @staticmethod
    def _with_debug_log(query):
        """query 包装：调试模式逐拍日志（DEBUG 级别，normal 模式零输出）。"""
        if asyncio.iscoroutinefunction(query):
            async def wrapped(*args, **kwargs):
                position = await query(*args, **kwargs)
                logger.debug(f"PTZ 采样: {position}")
                return position
        else:
            def wrapped(*args, **kwargs):
                position = query(*args, **kwargs)
                logger.debug(f"PTZ 采样: {position}")
                return position
        return wrapped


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
        """循环线程主协程：启动采样 -> 常驻等待停止请求 -> 有序收尾。

        Poller.start 要求在运行中的事件循环里调用（见 poller.py），
        本协程内直接满足；_ready 置位后主线程的 start() 才返回，
        关闭“就绪但采样循环未启动”的竞态窗口。
        """
        self._poller.start()
        self._ready.set()
        await self._stop_requested.wait()
        self._poller.stop()
        await self._poller.wait_stopped()
