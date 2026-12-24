# -*- coding: utf-8 -*-
"""轮询/采样框架（单 Loop）：按等级需求或固定周期驱动采样节奏。

分层结构（依赖单向：core 不感知设备与业务）：
  本包（core/polling/）  通用机制：
                         - sampling_level   采样等级（四档周期）
                         - sampling_policy  采样策略（需求合并、失败退避）
                         - sampling_request 需求登记/释放与生效等级派发
                         - poller           常驻单循环采样器（动态等级或固定周期）
  devices/ptz/           PTZ 域适配：ptz_poller 采样装配、ptz_store 数据缓存、
                         ptz_sample 采样数据
  consumers/             消费方：stop_detector 判停、evidence_archive 证据归档

设计要点：
  - poller.py::Poller：常驻唯一循环；查询支持同步函数（线程池）与异步函数，
    可选单次查询超时；失败标记 store stale，恢复后自愈；
    等级切换经 asyncio.Event 唤醒即时生效（IDLE 沉睡中申请 PRECISION 不必睡满旧周期），
    start() 幂等保证单 Loop；采样与判定解耦（采样只写 store，判定在 consumers 侧消费）。
    固定周期模式用 interval_ms（与动态等级互斥），适合独立周期的观测目标。
  - sampling_request.py::SamplingRequestManager：消费方登记需求（含用途说明），
    取已登记需求中周期最快者；无需求回落 IDLE 心跳（仅动态等级模式使用）。
  - 固定周期轮询的旧形态（BasePoll / create_poll / polls.ptz_poll）已在
    新链路（PtzPoller + StopDetector）切流完成后清理。

导入：本 __init__ 导出 SamplingLevel、Poller、SamplingRequestManager。
"""

from .poller import Poller
from .sampling_level import SamplingLevel
from .sampling_request import SamplingRequestManager

__all__ = ["SamplingLevel", "Poller", "SamplingRequestManager"]
