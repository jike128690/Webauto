# -*- coding: utf-8 -*-
"""消费方层：从 devices/*/ 各数据缓存取数做各自判定；互不感知，也不直接驱动
采样节奏（只经 core/polling/sampling_request 登记需求）。与 assertions/ 同属业务判定层。"""

from .evidence_archive import archive_samples
from .stop_detector import StopDetector

__all__ = ["StopDetector", "archive_samples"]
