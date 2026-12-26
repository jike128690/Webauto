# -*- coding: utf-8 -*-
"""录像设置面板组件：录像管理/磁盘管理/定时抓拍（定位 + 交互）。

对应侧栏“录像设置”各二级面板；经 SetupPage.open_panel("record", xxx) 打开。
"""

from ..base_component import BaseComponent
from ..form_ops import FormOpsMixin


class RecordPanel(BaseComponent, FormOpsMixin):
    """录像设置：录像管理 / 磁盘管理 / 定时抓拍。"""

    # ================= 录像管理（#PlanVideo_id）=================
    PLAN_BOX_SEL = "#PlanVideo_id"
    PLAN_QUALITY_SEL = "#photoQualit_id"        # 录像画质
    PLAN_RECORD_MODE_SEL = "#RecordModeType"    # 录像模式
    PLAN_TF_MODE_SEL = "#TF_mode_select"        # 存储模式
    PLAN_PRERECORD_ENABLE_SEL = "#PWDToVideo_primary"   # 预录像开关
    PLAN_PRERECORD_KEY_SEL = "#PWDToVideo_key"           # 预录像密码
    PLAN_WAY_SAVE_SEL = "#videoway_save"        # 保存
    PLAN_WEEK_CHECKALL_SEL = "#plandiv_checkall"   # 星期全选
    PLAN_WEEK_ONE_SEL = "#plandiv_one"             # 周一
    PLAN_WEEK_TWO_SEL = "#plandiv_two"             # 周二
    PLAN_WEEK_THREE_SEL = "#plandiv_three"
    PLAN_WEEK_FOUR_SEL = "#plandiv_four"
    PLAN_WEEK_FIVE_SEL = "#plandiv_five"
    PLAN_WEEK_SIX_SEL = "#plandiv_six"
    PLAN_WEEK_SEVEN_SEL = "#plandiv_seven"
    PLAN_OK_BTN_SEL = "#plandiv_ok"                # 计划弹窗 OK
    PLAN_CANCEL_BTN_SEL = "#plandiv_cancel"        # 计划弹窗 Cancel
    SNAP_TF_PERCENT_SEL = "#snap_TF_percent_val"    # 抓图 TF 卡剩余
    VIDEO_TF_PERCENT_SEL = "#video_TF_percent_val"  # 录像 TF 卡剩余
    SNAP_TF_SAVE_SEL = "#snap_TF_save"             # TF 卡配额保存

    # ================= 磁盘管理（#DiskMagement_id）=================
    DISK_BOX_SEL = "#DiskMagement_id"
    DISK_FORMAT_SEL = "#Format_disk"       # 格式化磁盘
    DISK_UNLOAD_SEL = "#Unload_disk"      # 卸载磁盘
    NAS_ENABLE_SEL = "#NAS_primary"       # NAS 开关
    NAS_TYPE_SEL = "#NAStype_id"           # NAS 类型
    NAS_ADDR_SEL = "#ServerAddress"       # 服务器地址
    NAS_DIR_SEL = "#fileDirectry"         # 文件目录
    NAS_USER_SEL = "#sd_UsrName"
    NAS_PWD_SEL = "#sd_Password"
    NAS_SAVE_SEL = "#nas_save"
    QUOTA_GAS_SEL = "#gas_quota"          # 气体配额
    QUOTA_VIDEO_SEL = "#quota_video"      # 视频配额
    QUOTA_SAVE_SEL = "#gas_quota_save"    # 配额保存

    # ================= 定时抓拍（#TimePhoto_id）=================
    TIMEPHOTO_BOX_SEL = "#TimePhoto_id"
    TIMEPHOTO_ENABLE_SEL = "#startPhoto_primary"      # 定时抓拍开关
    TIMEPHOTO_QUALITY_SEL = "#TimephotoQualit_id"     # 抓拍画质
    TIMEPHOTO_INTERVAL_SEL = "#photoInterval_id"      # 抓拍间隔
    TIMEPHOTO_SAVE_MODE_SEL = "#photoSave_id"         # 保存方式
    TIMEPHOTO_SAVE_SEL = "#phototime_save"            # 保存

    # ---- 录像管理 ----
    def set_record_plan(self, quality: str, record_mode: str,
                       tf_mode: str, prerecord: bool = False,
                       prerecord_key: str = "") -> None:
        """设置录像计划参数并保存。"""
        with self.action_mark(f"rec.set_record_plan:{record_mode}"):
            self.select_fields({self.PLAN_QUALITY_SEL: quality,
                                self.PLAN_RECORD_MODE_SEL: record_mode,
                                self.PLAN_TF_MODE_SEL: tf_mode})
            self.toggle_fields({self.PLAN_PRERECORD_ENABLE_SEL: prerecord})
            if prerecord and prerecord_key:
                self.fill(self.PLAN_PRERECORD_KEY_SEL, prerecord_key)
            self.click(self.PLAN_WAY_SAVE_SEL)

    def select_weekdays(self, days: list[str] | None = None) -> None:
        """勾选录像计划的星期（days 如 ["1","2"]，None=全选）后点 OK。"""
        week_sel = {
            "1": self.PLAN_WEEK_ONE_SEL, "2": self.PLAN_WEEK_TWO_SEL,
            "3": self.PLAN_WEEK_THREE_SEL, "4": self.PLAN_WEEK_FOUR_SEL,
            "5": self.PLAN_WEEK_FIVE_SEL, "6": self.PLAN_WEEK_SIX_SEL,
            "7": self.PLAN_WEEK_SEVEN_SEL,
        }
        with self.action_mark(f"rec.select_weekdays:{days}"):
            if days is None:
                self.click(self.PLAN_WEEK_CHECKALL_SEL)
            else:
                for day in days:
                    self.check(week_sel[day])
            self.click(self.PLAN_OK_BTN_SEL)

    def set_tf_quota(self, snap_percent: str, video_percent: str) -> None:
        """设置 TF 卡 抓图/录像 占比并保存。"""
        with self.action_mark(f"rec.set_tf_quota:{snap_percent}/{video_percent}"):
            self.fill_fields({self.SNAP_TF_PERCENT_SEL: snap_percent,
                              self.VIDEO_TF_PERCENT_SEL: video_percent})
            self.click(self.SNAP_TF_SAVE_SEL)

    # ---- 磁盘管理 ----
    def format_disk(self) -> None:
        """格式化磁盘。"""
        with self.action_mark("rec.format_disk"):
            self.click(self.DISK_FORMAT_SEL)

    def unload_disk(self) -> None:
        """卸载磁盘。"""
        with self.action_mark("rec.unload_disk"):
            self.click(self.DISK_UNLOAD_SEL)

    def set_nas(self, on: bool, addr: str, directory: str,
                user: str = "", pwd: str = "") -> None:
        """设置 NAS 存储并保存。"""
        with self.action_mark(f"rec.set_nas:{addr}"):
            self.toggle_fields({self.NAS_ENABLE_SEL: on})
            self.fill_fields({self.NAS_ADDR_SEL: addr, self.NAS_DIR_SEL: directory,
                              self.NAS_USER_SEL: user, self.NAS_PWD_SEL: pwd})
            self.click(self.NAS_SAVE_SEL)

    def set_quota(self, gas: str, video: str) -> None:
        """设置磁盘配额并保存。"""
        with self.action_mark(f"rec.set_quota:{gas}/{video}"):
            self.fill_fields({self.QUOTA_GAS_SEL: gas, self.QUOTA_VIDEO_SEL: video})
            self.click(self.QUOTA_SAVE_SEL)

    # ---- 定时抓拍 ----
    def set_time_photo(self, on: bool, quality: str, interval: str,
                       save_mode: str) -> None:
        """设置定时抓拍并保存。"""
        with self.action_mark(f"rec.set_time_photo:{on},{interval}"):
            self.toggle_fields({self.TIMEPHOTO_ENABLE_SEL: on})
            self.select_fields({self.TIMEPHOTO_QUALITY_SEL: quality,
                                self.TIMEPHOTO_INTERVAL_SEL: interval,
                                self.TIMEPHOTO_SAVE_MODE_SEL: save_mode})
            self.click(self.TIMEPHOTO_SAVE_SEL)
