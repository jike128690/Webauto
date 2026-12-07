# -*- coding: utf-8 -*-
"""画质指标验证 demo：RTSP 抓帧 -> ROI 指标 -> 合成变化自检 -> 证据留存。

真实用例流程（本脚本用合成变形演示指标链路，不真的改相机设置）：
    1) 改设置前：抓 baseline 窗口若干帧，聚合指标（中位数）
    2) 通过页面/接口改设置，等画面稳定（自动曝光/白平衡补偿需要时间）
    3) 抓 steady 窗口若干帧，聚合指标
    4) metrics_delta -> detect_changes -> 期望方向核对 -> 失败留证

用法（项目根目录）：
    .venv\\Scripts\\python.exe script\\image_quality_demo.py
    .venv\\Scripts\\python.exe script\\image_quality_demo.py --url rtsp://192.168.3.109:554/12 --frames 6 --fps 4
"""

import argparse
import os
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from core.vision.evidence import EvidenceStore
from core.vision.frame_window import FrameSample
from core.vision.image_quality import (QualityThresholds, aggregate,
                                       detect_changes, measure, metrics_delta)
from core.vision.roi_metrics import Roi
from media.rtsp_source import RtspFrameSource

DEFAULT_URL = "rtsp://192.168.3.109:554/12"


def load_roi() -> Roi | None:
    """从 config.yaml 的 roi 段取具名 ROI；取不到就退回整幅画面。"""
    # 本脚本用 --url/--frames 这类参数，而 config 用 OmegaConf.from_cli() 读 sys.argv；
    # 先清掉本脚本参数，避免被当成配置覆盖项解析。
    sys.argv = [sys.argv[0]]
    try:
        from config import cfg
        data = dict(cfg.roi.center)
        return Roi(**{k: float(v) for k, v in data.items()})
    except (ImportError, AttributeError, KeyError, TypeError, ValueError):
        return None


def capture_frames(source: RtspFrameSource, count: int) -> list:
    """连续抓 count 帧（帧源常驻，每帧阻塞到新画面）。"""
    frames = []
    for index in range(count):
        frame = source.capture()
        height, width = frame.image.shape[:2]
        print(f"  采集 {index + 1}/{count}: {width}×{height} @ {frame.timestamp_ms:.0f}")
        frames.append(frame)
    return frames


# ---- 合成变形：模拟相机里的各类画质参数调整（用于验证指标链路灵敏度） ----
def _brightness_up(image: np.ndarray) -> np.ndarray:
    """亮度 +12（模拟调大亮度）。"""
    return cv2.convertScaleAbs(image, alpha=1.0, beta=12)


def _contrast_up(image: np.ndarray) -> np.ndarray:
    """对比度 ×1.2（模拟调大对比度）。"""
    return cv2.convertScaleAbs(image, alpha=1.2, beta=0)


def _saturation_up(image: np.ndarray) -> np.ndarray:
    """饱和度 ×1.25（模拟调大饱和度）。"""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def _hue_shift(image: np.ndarray) -> np.ndarray:
    """色相 +10°（模拟调色度；OpenCV H 0~179，1 单位 = 2°）。"""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hsv[..., 0] = ((hsv[..., 0].astype(np.int32) + 5) % 180).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def _sharpness_up(image: np.ndarray) -> np.ndarray:
    """USM 锐化（模拟调大锐度）。"""
    blurred = cv2.GaussianBlur(image, (0, 0), 1.2)
    return cv2.addWeighted(image, 1.6, blurred, -0.6, 0)


# (说明, 变形函数, 期望被检出的指标键)
VARIANTS = [
    ("亮度 +12（模拟调大亮度）", _brightness_up, "brightness"),
    ("对比度 ×1.2（模拟调大对比度）", _contrast_up, "contrast"),
    ("饱和度 ×1.25（模拟调大饱和度）", _saturation_up, "saturation"),
    ("色相 +10°（模拟调色度）", _hue_shift, "hue_deg"),
    ("USM 锐化（模拟调大锐度）", _sharpness_up, "sharpness_pct"),
]


def run_synthetic_selfcheck(base_image: np.ndarray, roi: Roi | None,
                            base_metrics, thresholds: QualityThresholds | None = None) -> int:
    """在真实抓到的帧上合成变化，验证“指标 + 阈值”能否检出对应方向的变化。"""
    limits = thresholds or QualityThresholds()
    failures = 0
    for label, transform, expected in VARIANTS:
        after_metrics = measure(transform(base_image), roi=roi)
        delta = metrics_delta(base_metrics, after_metrics)
        flags = detect_changes(delta, limits)
        passed = flags[expected]
        others = [name for name, hit in flags.items() if hit and name != expected]
        print(f"  [{'✅' if passed else '❌'}] {label}")
        print(f"       期望 {expected}: Δ={getattr(delta, expected):+.2f}"
              f" / 阈值 {getattr(limits, expected)}")
        if others:
            print(f"       顺带触发: {', '.join(others)}（合成副作用，真实用例以主指标为准）")
        if not passed:
            failures += 1
    print(f"  自检结果: {'全部检出 ✅' if failures == 0 else f'{failures} 项未检出 ❌'}")
    return failures


def save_evidence(frames, per_frame, baseline, roi: Roi | None,
                  roi_label: str) -> Path | None:
    """证据留存：关键帧 + ROI 标注 + 指标 JSON。

    reports/ 是平台约定目录；若当前进程对 reports/ 无写权限（例如受限沙箱下
    已存在的子目录未继承写权限），自动退到工作区里新建的 evidence/，不影响指标。
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for base in (ROOT / "reports" / "image_quality_demo",
                 ROOT / "evidence" / "image_quality_demo"):
        run_dir = base / timestamp
        try:
            store = EvidenceStore(run_dir)
            middle = frames[len(frames) // 2]
            store.save_frame(FrameSample(timestamp_ms=middle.timestamp_ms,
                                         image=middle.image), "baseline_frame")
            if roi is not None:
                store.save_roi_annotated(middle.image, roi, "baseline_roi")
            store.save_json("baseline_metrics", {
                "roi": roi_label,
                "aggregate": asdict(baseline),
                "per_frame": [asdict(item) for item in per_frame],
            })
            return run_dir
        except OSError as exc:
            print(f"  （{base} 不可写，换下一个位置：{exc.__class__.__name__}）")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="RTSP 抓帧 + 画质指标验证 demo")
    parser.add_argument("--url", default=os.environ.get("RTSP_URL", DEFAULT_URL),
                        help="RTSP 流地址")
    parser.add_argument("--fps", type=float, default=4.0, help="重采样帧率")
    parser.add_argument("--frames", type=int, default=6, help="抓取帧数（模拟一个时间窗）")
    args = parser.parse_args()

    print(f"RTSP: {args.url}  (fps={args.fps:g}, 抓 {args.frames} 帧)")
    source = RtspFrameSource(args.url, fps=args.fps)
    try:
        source.start()
    except RuntimeError as exc:
        print(f"❌ 拉流失败: {exc}")
        return 1
    try:
        frames = capture_frames(source, args.frames)
    except RuntimeError as exc:
        print(f"❌ 抓帧失败: {exc}")
        return 1
    finally:
        source.stop()

    roi = load_roi()
    roi_label = "ROI=center(0.30,0.30,0.40,0.40)" if roi else "整幅画面"
    middle = frames[len(frames) // 2]
    per_frame = [measure(frame.image, roi=roi) for frame in frames]
    baseline = aggregate(per_frame)

    print(f"\n基线指标（{len(frames)} 帧中位数，{roi_label}）:")
    print(f"  亮度均值 {baseline.brightness:6.1f} | 亮度中位 {baseline.brightness_median:6.1f}")
    print(f"  对比度   {baseline.contrast:6.1f} | 饱和度   {baseline.saturation:6.1f}")
    print(f"  色相     {baseline.hue_deg:6.1f}° | 锐度(Laplacian方差) {baseline.sharpness:8.1f}")
    print(f"  色彩丰富度 {baseline.colorfulness:6.2f}")
    brightness_series = [item.brightness for item in per_frame]
    print(f"  逐帧亮度范围 {min(brightness_series):.1f} ~ {max(brightness_series):.1f}"
          f"（波动 {max(brightness_series) - min(brightness_series):.1f}）")

    # 证据留存：关键帧 + ROI 标注 + 指标 JSON（reports/ 不可写时自动换目录）
    evidence_dir = save_evidence(frames, per_frame, baseline, roi, roi_label)
    if evidence_dir is not None:
        print(f"\n证据已保存: {evidence_dir}")
    else:
        print("\n证据未保存（目录不可写），指标结果不受影响")

    print("\n合成变化自检（验证指标链路灵敏度，不触碰相机设置）:")
    failures = run_synthetic_selfcheck(middle.image, roi, baseline)

    print("\n真实用例接入方式（把合成变形换成改设备设置即可）:")
    print("  1) baseline: 改设置前抓 2s 窗口 -> aggregate -> before")
    print("  2) 用 browser/ 或 client/ 改设备设置，等 1~2s 画面稳定（自动曝光补偿需要时间）")
    print("  3) steady: 改完再抓 2s 窗口 -> aggregate -> after")
    print("  4) delta = metrics_delta(before, after)；detect_changes 过阈值，")
    print("     再按期望方向核对符号（调大亮度 -> Δbrightness>0、调大锐度 -> Δsharpness_pct>0）")
    print("  5) 自动曝光/自动白平衡会吃掉亮度、色度变化：验证这些项前先关自动模式")
    return 0 if failures == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
