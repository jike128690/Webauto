# -*- coding: utf-8 -*-
"""浏览器交互层：Playwright 页面与控件封装（只管界面交互）。

分层：PageActions 原子操作 mixin -> BasePage 页面对象 / BaseComponent 组件对象；
login/preview/playback/setup 各视图子包，preview/preview_page.py
即云台面板视图（组合 ptz/speed/extend/tools 四个组件）。
组件方法内置 action_mark 动作打标（t_start/t_end），
供 core/vision 时间窗切分与采帧对齐使用。
"""