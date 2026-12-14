# -*- coding: utf-8 -*-
"""采样策略：把“当前生效的采样需求”折算成“此刻这一拍怎么走”。

动态采样的核心：采样频率不是常驻固定值（避免空闲期持续打设备），而是需求的函数：
  - 无需求 -> IDLE 心跳（2000ms，保持缓存新鲜与断连感知）；
  - 单个需求 -> 按该需求登记的等级节奏采样；
  - 多需求并发 -> 合并取最快节奏（fastest_level）；
  - 需求满足/到期 -> 自动回落到更低等级。

采样等级定义在 sampling_level.py（成员值即采样周期毫秒，四级单调递减：
IDLE 2000 > NORMAL 1000 > ACTIVE 500 > PRECISION 200），
config.yaml sampling_levels 段可覆盖数值。

节奏决策（next_interval_ms）：正常按等级周期；采样失败后退避到
ERROR_BACKOFF_MS——重试已在传输层做过（BaseClient.retries），退避避免按
原节拍猛打串行 CGI；退避独立于 IDLE 语义（“没需求”与“坏了”是两回事）。

历史说明：早期设想的“策略器引擎”（输入需求视图 -> 输出下一拍决策）已收缩——
四种固定节拍 + 退避用两个纯函数即可表达，不再单独成层。
"""

from .sampling_level import SamplingLevel


def fastest_level(*levels: SamplingLevel | None) -> SamplingLevel | None:
    """多需求合并规则：取采样周期最快（interval_ms 最小）的等级；全空返回 None。

    四级周期单调递减（IDLE 2000 > NORMAL 1000 > ACTIVE 500 > PRECISION 200），
    数值越小采样越快；供 sampling_request 聚合多个消费方登记的等级时复用。
    """
    valid = [level for level in levels if level is not None]
    if not valid:
        return None
    return min(valid, key=lambda level: level.interval_ms)


#: 采样失败后的退避周期（毫秒）：不快于最慢等级 IDLE 的心跳，防按原节拍猛打
ERROR_BACKOFF_MS = 2000


def next_interval_ms(level: SamplingLevel, *, healthy: bool) -> int:
    """下一拍采样周期（毫秒）：正常=等级周期；采样失败后退避。

    fixed-delay 语义下由 Poller 在每次采样后调用；退避期间等级本身不变
    （需求仍在），采样恢复成功后自动回到等级节奏。
    """
    return level.interval_ms if healthy else ERROR_BACKOFF_MS
