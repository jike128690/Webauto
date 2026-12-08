# -*- coding: utf-8 -*-
"""云台核心逻辑：坐标/倍数换算、带方向位移判定、停止/收敛判定。"""

from .compliance import (MotionCheckResult, ZoomCheckResult, check_motion,
                         check_zoom, is_zoomed_in)
from .kinematics import PAN, TILT, ZOOM, PtzKinematics
from .motion import is_converged, wait_until_stopped
from .position import PtzPosition

__all__ = ["PtzPosition", "PtzKinematics", "PAN", "TILT", "ZOOM",
           "MotionCheckResult", "ZoomCheckResult",
           "check_motion", "check_zoom", "is_zoomed_in",
           "is_converged", "wait_until_stopped"]
