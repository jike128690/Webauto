# -*- coding: utf-8 -*-
"""PTZ 采样器：域适配——执行 PtzClient.get_position，产出样本写入 ptz_store。

从 polls/ptz_poll.py::PtzStoppedPoll 演进（采样与判定拆分）：
  - 采样职责（query 调用 + 样本产出）留在这里，节奏交给 core/polling/poller 驱动；
  - 判停职责（is_converged 消费）剥离到 consumers/stop_detector.py；
  - samples 累积移入 ptz_store（采样器自身不持有历史）；
  - 异步形态保留：阻塞的 urllib 查询经 asyncio.to_thread 放线程池。

预留职责：
  - query 构造注入（可 mock，测试不连设备，沿用 tests/test_polling.py 的套路）；
  - 样本封装（ptz_sample）与写入存储；
  - 传输异常上抛，由通用循环决定标记 stale 或终止。

状态：骨架，未实现（实现后 polls/ptz_poll.py 退役）。
"""
