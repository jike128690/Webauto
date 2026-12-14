# -*- coding: utf-8 -*-
"""PTZ 采样数据：一条采样的数据模型（读数 + 采样元信息）。

与 core/ptz/position.py::PtzPosition 的关系：
  - PtzPosition 保持“一次接口读数”的纯数据语义（frozen dataclass，core 层不动）；
  - 本模型叠加采样元信息：序号（单调递增）、采样时间戳、来源标记，
    供新鲜度判断、乱序检测与证据归档区分样本先后。

状态：骨架，未实现（实现时组合 PtzPosition 而非继承，保持 core 数据模型纯净）。
"""
