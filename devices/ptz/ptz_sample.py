"""PTZ 采样数据：一条进入缓存的采样（接口读数 + 采样元信息）。

与 core/ptz/position.py::PtzPosition 的关系——组合而非继承，core 数据模型保持纯净：
  - PtzPosition 保持“一次接口读数”的纯数据语义（frozen，core 层不动）；
  - PtzSample 叠加采样元信息：序号（单调递增，PtzStore.append 盖戳）、来源标记，
    供新鲜度判断、乱序检测与证据归档区分样本先后；
  - 采样时间戳沿用 position.timestamp_ms（client 读取时已打，与新鲜度校验同一时钟），
    不另存一份，避免双时间戳不同步。
"""

from dataclasses import dataclass

from core.ptz import PtzPosition


@dataclass(frozen=True)
class PtzSample:
    """一条缓存采样：append 后即定型，任何环节只读、不再变化。"""

    seq: int  # 单调递增序号（PtzStore.append 盖戳；跨 clear 不复位）
    position: PtzPosition  # 接口读数（pan/tilt/zoom 原生值 + timestamp_ms）
    source: str = "ptz_abs_cgi"  # 来源标记（当前单一接口，预留多数据源区分）
