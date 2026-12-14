# -*- coding: utf-8 -*-
"""轮询/采样框架：既有“固定周期轮询”实现与动态采样（单 Loop）并存（结合点）。

分层结构（依赖单向：core 不感知设备与业务）：
  本包（core/polling/）  通用机制：sampling_level 采样等级、poller 采样循环、
                         sampling_policy 采样策略、sampling_request 需求管理；
                         base/factory 为既有实现
  devices/ptz/           PTZ 域适配：ptz_poller 采样器、ptz_store 数据缓存、ptz_sample 采样数据
  consumers/             消费方：stop_detector 判停、evidence_archive 证据归档

新（动态采样，单 Loop 已实现）与旧（在用，勿删）的关系：
  - poller.py::Poller：常驻唯一循环；等级切换经 asyncio.Event 唤醒即时生效
    （IDLE 沉睡中申请 PRECISION 不必睡满旧周期），start() 幂等保证单 Loop。
  - base.py::BasePoll：固定 interval 主动轮询，check() 把采样与判定耦在一起。
    动态形态中：驱动 -> poller.py（判定移出）、判定 -> consumers/stop_detector.py；
    切流前 BasePoll 仍是既有链路的在用实现（polls/、tests/ 依赖）。
  - factory.py::create_poll：按名创建轮询器（静态绑定）。动态形态中由
    sampling_request.py 的“需求登记/聚合”取代；切流前保留。
  - manager.py（原占位“批量任务管理”）：预留职责已由本包动态采样结构吸收，已删除。
  - polls/ptz_poll.py::PtzStoppedPoll（采样+判定耦合）：按新结构拆分演进——
    采样 -> devices/ptz/ptz_poller.py、判定 -> consumers/stop_detector.py、
    样本累积 -> devices/ptz/ptz_store.py。

导入兼容：本 __init__ 导出 BasePoll / create_poll（既有实现，import 路径不变）、
SamplingLevel（采样等级）与 Poller / SamplingRequestManager（单 Loop 与需求管理）。
"""

from .base import BasePoll
from .factory import create_poll
from .poller import Poller
from .sampling_level import SamplingLevel
from .sampling_request import SamplingRequestManager

__all__ = ["BasePoll", "SamplingLevel", "Poller", "SamplingRequestManager",
           "create_poll"]
