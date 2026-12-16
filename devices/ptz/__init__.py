"""PTZ 域适配：球机位置接口（client/ptz_client.py）的采样装配、缓存与采样数据模型。"""

from .ptz_poller import PtzPoller
from .ptz_sample import PtzSample
from .ptz_store import PtzStore, StaleSampleError

__all__ = ["PtzPoller", "PtzSample", "PtzStore", "StaleSampleError"]
