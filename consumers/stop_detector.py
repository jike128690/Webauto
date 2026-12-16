"""判停消费方：等缓存窗口收敛——对 devices/ptz/ptz_store 快照跑 core.ptz.is_converged。

从 polls/ptz_poll.py 的判定部分 + assertions/ptz.py::assert_ptz_stopped 演进：
  - 判定内核不变：仍是 is_converged（core/ptz/motion.py 纯函数，两版共用）；
  - 快路径：缓存窗口已收敛且新鲜则立即返回，消掉“重新采满 4 点”的
    固定 ~1.5 秒下限；新鲜度预算自适应 = 2×当前生效等级周期
    （IDLE 下 4000ms，PRECISION 下 400ms）；
  - 慢路径：登记 PRECISION 采样需求催生产，小步重查直到收敛；
    sampling_at 上下文管理器保证异常路径也释放需求，节奏自动回落；
  - 断言语义保留：超时转 AssertionError（附最近采样诊断）；
    断连经 store.stale 感知并还原为“采样中断”诊断——新链路 Poller
    吞掉传输异常转 stale，这里必须区分“没停”与“没采到”。

消费方铁律：不碰设备——数据只读 store，节奏只经 SamplingRequestManager。
"""

import time

from config import cfg
from config.logger import logger
from core.polling import SamplingLevel, SamplingRequestManager
from core.ptz import PtzKinematics, is_converged
from devices.ptz import PtzSample, PtzStore


def _kinematics_from_config() -> PtzKinematics:
    """按 config 的 ptz_kinematics 段构建换算关系（与 assertions/polls 同源映射）。"""
    k = cfg.ptz_kinematics
    return PtzKinematics(raw_per_deg=k.raw_per_deg,
                         pan_wrap_deg=k.pan_wrap_deg,
                         tilt_wrap_deg=k.tilt_wrap_deg,
                         tilt_up_limit_deg=k.tilt_up_limit_deg,
                         tilt_down_limit_deg=k.tilt_down_limit_deg,
                         zoom_raw_max=k.zoom_raw_max,
                         zoom_factor_min=k.zoom_factor_min,
                         zoom_factor_max=k.zoom_factor_max)


class StopDetector:
    """判停消费方：等云台停止（窗口收敛 + 新鲜即返回）。"""

    #: 慢路径重查间隔（秒）：采样节奏才是瓶颈，重查只做兜底
    _RECHECK_S = 0.02

    def __init__(self, store: PtzStore, manager: SamplingRequestManager, *,
                 timeout_s: float | None = None,
                 kinematics: PtzKinematics | None = None):
        """store=数据缓存；manager=采样需求登记；timeout_s 缺省读 config。"""
        t = cfg.thresholds.ptz
        self.store = store
        self.manager = manager
        self.timeout_s = (timeout_s if timeout_s is not None
                          else t.poll_timeout_ms / 1000)
        self.kinematics = (kinematics if kinematics is not None
                           else _kinematics_from_config())
        # 收敛参数快照：构造时读一次 config，与 store/旧链路同源
        self.eps_deg = t.stop_eps_deg
        self.count = t.stop_count
        self.eps_raw = t.zoom_stop_eps_raw

    # ---- 对外 ----
    def wait_stopped(self, timeout_s: float | None = None) -> list[PtzSample]:
        """等待云台停止：窗口收敛且新鲜即返回窗口；超时抛 TimeoutError。"""
        timeout = timeout_s if timeout_s is not None else self.timeout_s
        deadline = time.monotonic() + timeout

        # 快路径：货架上的窗口已收敛且新鲜 -> 免重采立即返回
        window = self.store.snapshot()
        if (self._converged(window)
                and self.store.is_fresh(self._freshness_budget_ms())):
            return window

        # 慢路径：登记 PRECISION 催生产，小步重查直到收敛（出 with 自动释放）
        with self.manager.sampling_at(SamplingLevel.PRECISION, purpose="判停"):
            while time.monotonic() < deadline:
                time.sleep(self._RECHECK_S)
                window = self.store.snapshot()
                if (self._converged(window)
                        and self.store.is_fresh(self._freshness_budget_ms())):
                    return window
            raise TimeoutError(
                f"云台 {timeout:g}s 内未停止（{self._diagnose()}）")

    def assert_stopped(self, timeout_s: float | None = None) -> None:
        """断言云台已停止：超时转 AssertionError（附诊断），与旧链路同契约。"""
        try:
            window = self.wait_stopped(timeout_s)
        except TimeoutError as e:
            raise AssertionError(f"云台未停止: {e}") from e
        logger.info(f"云台已停止（{len(window)} 次采样收敛）")

    # ---- 内部 ----
    def _converged(self, window: list[PtzSample]) -> bool:
        """窗口是否收敛：最近 count+1 条的 pan/tilt/Z 增量全部在阈值内。"""
        return is_converged([s.position for s in window],
                            eps_deg=self.eps_deg, count=self.count,
                            eps_raw=self.eps_raw, kinematics=self.kinematics)

    def _freshness_budget_ms(self) -> float:
        """新鲜度预算（自适应）：2×当前生效等级的采样周期。"""
        return 2 * self.manager.effective_level.interval_ms

    def _diagnose(self) -> str:
        """超时诊断：区分“采样中断”与“仍在运动”两种失败。"""
        if self.store.stale:
            return f"采样中断: {self.store.stale_reason}"
        window = self.store.snapshot()
        if window:
            return f"最近采样: {self.kinematics.describe(window[-1].position)}"
        return "缓存为空：尚无采样"
