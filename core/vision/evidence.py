# -*- coding: utf-8 -*-
"""证据留存：关键帧、ROI 标注图、指标曲线与结构化数据归档。"""

import json
from pathlib import Path

import cv2
import numpy as np

from .frame_window import FrameSample
from .roi_metrics import Roi


class EvidenceStore:
    """把一次用例运行的关键证据写入报告目录（reports/<run_name>/）。

    断言失败时用例层应先调 save_* 留证再抛出断言，
    便于区分“控制未生效 / 接口状态异常 / 画面无变化”。
    """

    def __init__(self, run_dir: str | Path):
        """初始化并确保运行目录存在。"""
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str, suffix: str) -> Path:
        """规整化产物文件路径（自动创建父目录）。"""
        path = self.run_dir / f"{name}{suffix}"
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def save_frame(self, frame: FrameSample, name: str = "frame") -> Path:
        """保存关键帧图像（文件名含时间戳，便于排序）。"""
        if frame.image is None:
            raise ValueError("frame.image 为空，无法保存")
        path = self._path(f"{name}_{frame.timestamp_ms:.0f}", ".png")
        cv2.imwrite(str(path), frame.image)
        return path

    def save_roi_annotated(self, image: np.ndarray, roi: Roi,
                           name: str = "roi_annotated") -> Path:
        """保存带 ROI 框标注的图像证据。"""
        h, w = image.shape[:2]
        px, py, pw, ph = roi.to_pixels(w, h)
        annotated = image.copy()
        cv2.rectangle(annotated, (px, py), (px + pw, py + ph), (0, 255, 0), 2)
        path = self._path(name, ".png")
        cv2.imwrite(str(path), annotated)
        return path

    def save_metric_curve(self, name: str, series: dict[str, list[float]],
                          *, xlabel: str = "sample",
                          ylabel: str = "value") -> Path:
        """保存指标变化曲线（需 matplotlib，未安装时给出明确提示）。"""
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError as e:
            raise RuntimeError(
                "绘制指标曲线需要 matplotlib: uv add matplotlib") from e
        fig, ax = plt.subplots(figsize=(8, 4))
        for label, values in series.items():
            ax.plot(values, label=label)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.legend()
        fig.tight_layout()
        path = self._path(name, ".png")
        fig.savefig(path)
        fig.close()
        return path

    def save_json(self, name: str, data) -> Path:
        """保存结构化指标/时间窗数据，便于事后分析。"""
        path = self._path(name, ".json")
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                        encoding="utf-8")
        return path
