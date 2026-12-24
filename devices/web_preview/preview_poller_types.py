"""网页预览采样结果模型。"""

from dataclasses import dataclass, field
from typing import Any

from media.base import Frame


@dataclass(frozen=True)
class PreviewFrameHealth:
    """一次网页截图的可诊断健康结果。"""

    timestamp_ms: float
    ok: bool
    reason: str
    frame: Frame | None = None
    metrics: dict[str, Any] = field(default_factory=dict)
