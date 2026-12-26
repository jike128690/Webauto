# -*- coding: utf-8 -*-
"""浏览器交互层：Playwright 页面与控件封装（只管界面交互）。

分层：PageActions 原子操作 mixin -> BasePage 页面对象 / BaseComponent 组件对象；
FormOpsMixin 在原子操作之上叠加批量表单语义（fill/select/toggle/slider）。
login/preview/playback/picture/setup 各视图子包：
  preview  PreviewPage 组合 ptz/speed/extend/tools/channel/preset_func/thermal/side
  playback PlaybackPage 组合 timeline（时间轴）
  picture PicturePage 组合 list（图片列表）
  setup    SetupPage 侧栏导航 + network/advanced/platform/others/channel/
           alarm/record/system/misc 九组设置面板
组件方法内置 action_mark 动作打标（t_start/t_end），
供 core/vision 时间窗切分与采帧对齐使用。
"""
