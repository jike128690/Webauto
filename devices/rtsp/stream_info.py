# -*- coding: utf-8 -*-
"""RTSP 流信息样本：ffprobe 探流结果 -> 可诊断/可断言的结构化字段。

字段集与参考资料 test_rtsp.py 的 FIELD_LABELS 对齐（编码/Profile/Level/
分辨率/像素格式/码率/帧率/色彩 + 容器封装与总码率）；完整原始 JSON 随样本
保存（raw），归档时不丢任何数据。换算规则沿用 test_rtsp.py：
帧率 "25/1" -> 25.0，码率 bit/s -> Kbps（整除 1024）。
"""

import json
from dataclasses import dataclass, field


# 常用字段的中英文对照（describe 渲染顺序即此顺序）
FIELD_LABELS = {
    "codec_name": "编码格式",
    "codec_long_name": "编码全称",
    "profile": "编码等级(Profile)",
    "level": "Level",
    "width": "宽度",
    "height": "高度",
    "pix_fmt": "像素格式",
    "bit_rate": "码率(bit/s)",
    "r_frame_rate": "实时帧率",
    "avg_frame_rate": "平均帧率",
    "color_range": "色彩范围",
    "color_space": "色彩空间",
    "format_name": "封装格式",
    "format_bit_rate": "容器总码率",
    "gop_frames": "I帧间隔(GOP)",
}

# FIELD_LABELS 键 -> RtspStreamInfo 属性名（describe 渲染用）
_FIELD_ATTRS = {
    "codec_name": "codec",
    "codec_long_name": "codec_long_name",
    "profile": "profile",
    "level": "level",
    "width": "width",
    "height": "height",
    "pix_fmt": "pix_fmt",
    "bit_rate": "bit_rate_kbps",
    "r_frame_rate": "r_frame_rate",
    "avg_frame_rate": "avg_frame_rate",
    "color_range": "color_range",
    "color_space": "color_space",
    "format_name": "format_name",
    "format_bit_rate": "format_bit_rate_kbps",
    "gop_frames": "gop_frames",
}


def parse_fps(value) -> float | None:
    """ffprobe 帧率形如 "25/1"，异常值返回 None。"""
    try:
        num, den = value.split("/")
        return round(float(num) / float(den), 2) if float(den) else None
    except (AttributeError, ValueError, ZeroDivisionError):
        return None


def _bit_rate_kbps(value) -> float | None:
    """bit/s -> Kbps；缺失/N/A 返回 None。"""
    try:
        return round(int(value) / 1024, 1)
    except (TypeError, ValueError):
        return None


def _clean(value):
    """ffprobe 的 "N/A" 统一归 None。"""
    return None if value in (None, "N/A", "") else value


@dataclass(frozen=True)
class RtspStreamInfo:
    """一次流探测样本（跨线程只读；ok=False 表示本次探测失败）。"""

    timestamp_ms: float
    ok: bool
    reason: str
    codec: str | None = None
    codec_long_name: str | None = None
    profile: str | None = None
    level: int | None = None
    width: int | None = None
    height: int | None = None
    pix_fmt: str | None = None
    bit_rate_kbps: float | None = None
    r_frame_rate: float | None = None
    avg_frame_rate: float | None = None
    color_range: str | None = None
    color_space: str | None = None
    format_name: str | None = None
    format_bit_rate_kbps: float | None = None
    gop_frames: float | None = None  # 后台 GOP 估算完成前为 None
    raw: dict = field(default_factory=dict, repr=False, compare=False)

    def describe(self) -> str:
        """按 FIELD_LABELS 渲染人类可读参数表（Allure 证据/日志用）。"""
        if not self.ok:
            return f"RTSP 流参数探测失败: {self.reason}"
        lines = []
        for key, label in FIELD_LABELS.items():
            value = getattr(self, _FIELD_ATTRS[key])
            if value is None:
                continue
            if key in ("r_frame_rate", "avg_frame_rate", "gop_frames"):
                value = f"{value} fps" if key != "gop_frames" else f"平均每 {value} 帧一个 I 帧"
            elif key in ("bit_rate", "format_bit_rate"):
                value = f"{value:g} Kbps"
            lines.append(f"  {label:<14}: {value}")
        return "RTSP 流参数:\n" + "\n".join(lines)


def build_stream_info(
    raw: dict, timestamp_ms: float, gop_frames: float | None = None
) -> RtspStreamInfo:
    """ffprobe 原始 JSON（stream+format）-> RtspStreamInfo；raw 全量随样本保存。"""
    s = raw.get("stream") or {}
    fmt = raw.get("format") or {}
    return RtspStreamInfo(
        timestamp_ms=timestamp_ms,
        ok=True,
        reason="流参数正常",
        codec=_clean(s.get("codec_name")),
        codec_long_name=_clean(s.get("codec_long_name")),
        profile=_clean(s.get("profile")),
        level=_clean(s.get("level")),
        width=_clean(s.get("width")),
        height=_clean(s.get("height")),
        pix_fmt=_clean(s.get("pix_fmt")),
        bit_rate_kbps=_bit_rate_kbps(s.get("bit_rate")),
        r_frame_rate=parse_fps(s.get("r_frame_rate")),
        avg_frame_rate=parse_fps(s.get("avg_frame_rate")),
        color_range=_clean(s.get("color_range")),
        color_space=_clean(s.get("color_space")),
        format_name=_clean(fmt.get("format_name")),
        format_bit_rate_kbps=_bit_rate_kbps(fmt.get("bit_rate")),
        gop_frames=gop_frames,
        raw=raw,
    )


def raw_json_text(info: RtspStreamInfo) -> str:
    """样本原始 JSON 的落盘文本（归档用，ensure_ascii=False 缩进 2）。"""
    return json.dumps(info.raw, ensure_ascii=False, indent=2)
