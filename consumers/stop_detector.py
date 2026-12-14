# -*- coding: utf-8 -*-
"""判停消费方：等缓存窗口收敛——对 devices/ptz/ptz_store 快照跑 core.ptz.is_converged。

从 polls/ptz_poll.py 的判定部分 + assertions/ptz.py::assert_ptz_stopped 演进：
  - 判定内核不变：仍是 is_converged（core/ptz/motion.py 纯函数，两版共用）；
  - 需求驱动：进入判停时登记采样需求（含节奏与超时），收敛即注销——
    若缓存窗口已收敛且新鲜则立即返回，消掉“重新采满 4 点”的固定 1.5 秒下限；
  - 断言语义保留：超时转 AssertionError（附最近采样诊断），
    TransportError 穿透由调用方决策，与现有 assert_ptz_stopped 一致。

状态：骨架，未实现。
"""
