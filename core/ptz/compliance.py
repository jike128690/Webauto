# -*- coding: utf-8 -*-
"""云台偏移达标计算：按阈值判断是否执行了预期动作（供断言层复用）。"""

from dataclasses import dataclass

from .position import PtzDiff, PtzPosition


@dataclass(frozen=True)
class ComplianceResult:
    """偏移达标结果：moved=是否达到阈值，diff=实际差值，thresholds=所用阈值。"""

    moved: bool
    diff: PtzDiff
    magnitude_min_deg: float

    def summary(self) -> str:
        """一句话判定摘要（达标与否 + 各轴差值），供日志与断言消息复用。"""
        state = "达标" if self.moved else "未达标"
        return (f"云台偏移{state}: 综合 {self.diff.magnitude_deg:.2f}deg "
                f"(阈值 >= {self.magnitude_min_deg}deg), "
                f"pan {self.diff.pan:+.2f} / tilt {self.diff.tilt:+.2f} / "
                f"zoom {self.diff.zoom:+.2f}")


def check_offset(before: PtzPosition, after: PtzPosition, *,
                 magnitude_min_deg: float = 1.0) -> ComplianceResult:
    """对比调节前后位置：综合偏移量达到阈值视为执行了预期动作。

    TODO（方向校验）：结合设备 pan/tilt 正方向定义，增加按预期方向
    （如“左键 -> pan 减小”）的带符号判定，待真实数据标定后补充。
    """
    diff = before.diff(after)
    moved = diff.magnitude_deg >= magnitude_min_deg
    return ComplianceResult(moved=moved, diff=diff,
                            magnitude_min_deg=magnitude_min_deg)
