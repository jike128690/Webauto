# -*- coding: utf-8 -*-
"""证据归档消费方：把缓存中的采样时间序列写入 EvidenceStore（reports/）。

与 core/vision/evidence.py 的分工：EvidenceStore 保持“落盘设施”角色不动，
本消费方负责“归什么、何时归”：
  - 断言失败/关键节点时把 snapshot() 整段历史（时间戳+序号）落盘；
  - 与页面截图、UI 动作打标并档，便于区分
    “控制未生效 / 接口状态异常 / 画面无变化”。

状态：骨架，未实现。
"""
