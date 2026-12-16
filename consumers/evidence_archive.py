"""证据归档消费方：把缓存中的采样时间序列写入 EvidenceStore（reports/）。

与 core/vision/evidence.py 的分工：EvidenceStore 保持“落盘设施”角色不动，
本消费方负责“归什么、何时归”：
  - 断言失败/关键节点时把 snapshot() 整段历史（序号+时间戳+可读角度）落盘；
  - stale 状态随档：区分“控制未生效（有样本在动）/ 接口状态异常（断连）”；
  - 与页面截图、UI 动作打标并档，便于三面对照。

消费方铁律：不碰设备——数据只读 store。
"""

from pathlib import Path

from config import cfg
from config.logger import logger
from core.ptz import PtzKinematics
from core.vision.evidence import EvidenceStore
from devices.ptz import PtzStore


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


def archive_samples(evidence_store: EvidenceStore, store: PtzStore,
                    name: str, *, reason: str = "",
                    kinematics: PtzKinematics | None = None) -> Path:
    """把 store 当前窗口整段落盘（JSON），返回文件路径。

    reason=归档原因（如断言失败摘要）；
    每条样本带 seq/时间戳/可读角度 describe/原始读数，stale 状态随档；
    窗口为空也归档——“从未采到样”本身就是证据。
    """
    k = kinematics if kinematics is not None else _kinematics_from_config()
    samples = store.snapshot()
    path = evidence_store.save_json(name, {
        "reason": reason,
        "stale": store.stale,
        "stale_reason": store.stale_reason,
        "samples": [
            {
                "seq": s.seq,
                "timestamp_ms": s.position.timestamp_ms,
                "describe": k.describe(s.position),
                "raw": {"pan": s.position.pan,
                        "tilt": s.position.tilt,
                        "zoom": s.position.zoom},
            }
            for s in samples
        ],
    })
    logger.info(f"采样证据已归档: {path}（{len(samples)} 条，"
               f"stale={store.stale}）")
    return path
