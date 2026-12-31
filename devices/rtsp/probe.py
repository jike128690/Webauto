# -*- coding: utf-8 -*-
"""ffprobe 探流执行层：命令拼装与进程调用（解析逻辑在 stream_info.py）。

参数与参考资料 test_rtsp.py 完全一致（本机老版本 ffmpeg N-92722 已验证）：
    -print_format json -show_streams -show_format -select_streams v:0
    -timeout 8000000（8s socket 超时）+ RTSP 走 TCP
"""

import json
import os
import shutil
import subprocess

FFPROBE_FALLBACKS = (
    r"D:\Apps\ffmpeg\bin\ffprobe.exe",
    r"C:\ffmpeg\bin\ffprobe.exe",
)


def find_ffprobe() -> str | None:
    """优先走 PATH，其次常见安装目录（与 ffmpeg 同目录）。"""
    path = shutil.which("ffprobe")
    if path:
        return path
    for candidate in FFPROBE_FALLBACKS:
        if os.path.isfile(candidate):
            return candidate
    return None


def probe_stream(
    url: str, *, ffprobe_path: str | None = None, subprocess_timeout_s: float = 25.0
) -> dict:
    """执行 ffprobe 返回原始 JSON dict（{"stream": ..., "format": ...}）。

    失败（超时/地址不可达/鉴权失败/JSON 解析失败）抛 RuntimeError，附诊断。
    """
    ffprobe = ffprobe_path or find_ffprobe()
    if not ffprobe:
        raise RuntimeError(
            "未找到 ffprobe，请安装 ffmpeg 或把 ffprobe.exe 所在目录加入 PATH"
        )
    args = ["-print_format", "json", "-show_streams", "-show_format",
            "-select_streams", "v:0", "-timeout", "8000000"]
    if url.lower().startswith("rtsp://"):
        args.insert(0, "-rtsp_transport")
        args.insert(1, "tcp")
    command = [ffprobe, "-v", "error", *args, url]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True,
            timeout=subprocess_timeout_s, check=False)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"ffprobe 探流超时（>{subprocess_timeout_s:g}s，地址不可达或网络延迟过高）"
        ) from exc
    except OSError as exc:
        raise RuntimeError(f"ffprobe 执行失败: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or "").strip().splitlines()
        raise RuntimeError(
            "ffprobe 获取流信息失败（检查地址/网络/鉴权）"
            + (f": {detail[-1]}" if detail else "")
        )
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("ffprobe 输出无法解析为 JSON") from exc
    streams = data.get("streams") or []
    if not streams:
        raise RuntimeError("ffprobe 未找到视频流")
    return {"stream": streams[0], "format": data.get("format") or {}}


def estimate_gop_from_types(types: list[str]) -> float | None:
    """按帧类型序列估算 GOP（I 帧平均间隔）；I 帧不足 2 个返回 None。"""
    positions = [i for i, t in enumerate(types) if t.startswith("I")]
    if len(positions) < 2:
        return None
    gaps = [b - a for a, b in zip(positions, positions[1:])]
    return round(sum(gaps) / len(gaps), 1)


def estimate_gop(
    url: str, *, ffprobe_path: str | None = None,
    frame_count: int = 300, subprocess_timeout_s: float = 40.0
) -> float | None:
    """读取前 frame_count 帧的帧类型序列，估算 GOP（对应配置页"I帧间隔"）。"""
    ffprobe = ffprobe_path or find_ffprobe()
    if not ffprobe:
        raise RuntimeError("未找到 ffprobe")
    args = ["-select_streams", "v:0", "-show_entries", "frame=pict_type",
            "-of", "csv=p=0", "-read_intervals", f"%+#{frame_count}"]
    if url.lower().startswith("rtsp://"):
        args = ["-rtsp_transport", "tcp"] + args
    command = [ffprobe, "-v", "error", *args, url]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True,
            timeout=subprocess_timeout_s, check=False)
    except (subprocess.TimeoutExpired, OSError):
        return None
    if result.returncode != 0 or not result.stdout:
        return None
    types = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    return estimate_gop_from_types(types)
