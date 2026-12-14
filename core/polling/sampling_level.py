# -*- coding: utf-8 -*-
"""采样等级定义：等级成员值即采样周期（毫秒），周期越小采样越快。

四级场景（周期单调递减；多需求合并取周期最小者，见 sampling_policy.fastest_level）：
  等级         周期      使用场景
  IDLE        2000ms   没有测试任务：心跳级保持缓存新鲜
  NORMAL      1000ms   测试准备阶段：建立基线/缓存窗口
  ACTIVE      500ms    云台运动期间：跟踪运动状态
  PRECISION   200ms    判停及精度验证：密集采样收敛

本模块为权威定义，config.yaml sampling_levels 段可覆盖数值（接入 from_config
前两处需同步维护——与 ptz_kinematics 的“core 默认 + config 覆盖”同模式）。
"""

from enum import Enum


class SamplingLevel(Enum):
    """采样等级档位：成员值 = 采样周期（毫秒），周期越小采样越快。"""

    IDLE = 2000       # 没有测试任务：心跳级保持缓存新鲜与断连感知
    NORMAL = 1000     # 测试准备阶段：建立基线/缓存窗口
    ACTIVE = 500      # 云台运动期间：跟踪运动状态
    PRECISION = 200   # 判停及精度验证：密集采样收敛

    @property
    def interval_ms(self) -> int:
        """本等级的采样周期（毫秒）= 成员值。"""
        return self.value
