"""云台镜像检测：把各方向的“反向”观测成对归类为镜像结论。

与 compliance.py 配套（幅度主判定 + 方向辅助）：方向与预期相反不是故障
——球机可能镜像安装（如倒装）；跨用例收集观测后按轴成对分类：
  - left/right（pan 轴）整对反向 -> 云台左右镜像
  - up/down（tilt 轴）整对反向 -> 云台上下镜像
  - 上下左右全都反向 -> 云台镜像（整机镜像安装）
  - zoom_in/zoom_out 任一反向 -> 变倍反向（仅标注，不成对要求）
镜像结论只标注、不影响判定结果；**单边反向**（对侧已测且未反向——
不成对、无法归类镜像）由用例层判失败。
"""


class MirrorTracker:
    """方向观测收集器：各用例判定通过后 record，跑完成对分类。"""

    #: pan/tilt 轴的方向对（变倍轴不参与成对镜像，仅标注）
    _SIBLING = {
        "left": "right",
        "right": "left",
        "up": "down",
        "down": "up",
    }

    def __init__(self) -> None:
        self._reversed: dict[str, bool] = {}

    @property
    def observed(self) -> dict[str, bool]:
        """已记录的方向观测快照（方向 -> 是否反向）。"""
        return dict(self._reversed)

    def record(self, direction: str, reversed: bool) -> None:
        """记录一个方向的观测（用例判定通过后由用例层调用）。"""
        self._reversed[direction] = reversed

    def findings(self) -> list[str]:
        """镜像结论列表（汇总日志/Allure 用，含未成对与单边说明）。"""
        if not self._reversed:
            return ["未收集到方向观测"]
        pan_rev = self._pair_reversed("left", "right")
        tilt_rev = self._pair_reversed("up", "down")
        out: list[str] = []
        if pan_rev and tilt_rev:
            out.append("云台镜像（左右、上下方向均与预期相反）")
        elif pan_rev:
            out.append("云台左右镜像（pan 轴方向与预期相反）")
        elif tilt_rev:
            out.append("云台上下镜像（tilt 轴方向与预期相反）")
        if any(self._reversed.get(d, False) for d in ("zoom_in", "zoom_out")):
            out.append("变倍反向（zoom 轴方向与预期相反）")
        single = self.single_sided()
        if single:
            out.append(f"单边反向（不成对，判失败）：{', '.join(single)}")
        unpaired = [
            d
            for d, rev in self._reversed.items()
            if rev and d in self._SIBLING and self._SIBLING[d] not in self._reversed
        ]
        if unpaired:
            out.append(f"疑似镜像（对侧未测）：{', '.join(unpaired)}")
        if not out:
            out.append("无镜像（方向全部符合预期）")
        return out

    def single_sided(self) -> list[str]:
        """单边反向的方向列表：自身反向且对侧已测但未反向（不成对）。

        对侧未测（半程运行/中断/对侧幅度未达标）不定罪，仍属“疑似”。
        """
        return [
            direction
            for direction, sibling in self._SIBLING.items()
            if self._reversed.get(direction, False)
            and sibling in self._reversed
            and not self._reversed[sibling]
        ]

    def _pair_reversed(self, a: str, b: str) -> bool:
        """成对反向：两侧都已观测且都反向。"""
        return (
            a in self._reversed
            and b in self._reversed
            and self._reversed[a]
            and self._reversed[b]
        )
