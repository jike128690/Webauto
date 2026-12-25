"""RTSP 截图测试 demo。

沿用 test_rtsp.py 的思路：找 ffmpeg.exe -> 拼参数 -> subprocess 调用 -> 校验产物真的落盘。
区别只有一点：这里把 ffprobe 换成 ffmpeg，用 -frames:v 1 拿到一帧后立刻退出，不阻塞。

用法:
    python rtsp_snapshot_demo.py                      # 默认截 rtsp://192.168.3.109:554/12
    python rtsp_snapshot_demo.py <url>                # 指定任意流地址(rtsp/http-flv/file 均可)
    python rtsp_snapshot_demo.py <url> -o a.jpg       # 指定输出文件名（默认 reports/snapshots/）
    python rtsp_snapshot_demo.py --test-pattern       # 离线自检: 用内置测试信号源出图
"""

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Windows 控制台默认 GBK，emoji 会触发 UnicodeEncodeError；统一改成 UTF-8 输出
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from reporting.outputs import snapshot_dir

FFMPEG_FALLBACKS = (
    r"D:\Apps\ffmpeg\bin\ffmpeg.exe",
    r"C:\ffmpeg\bin\ffmpeg.exe",
)

DEFAULT_RTSP_URL = "rtsp://192.168.3.109:554/12"


def find_ffmpeg():
    """优先走 PATH，其次常见安装目录（和 test_rtsp.py 找 ffprobe 的逻辑一致）。"""
    path = shutil.which("ffmpeg")
    if path:
        return path
    for candidate in FFMPEG_FALLBACKS:
        if os.path.isfile(candidate):
            return candidate
    return None


def jpeg_size(path):
    """不依赖第三方库，直接读 JPEG 头里的 SOF 段拿宽高；失败返回 None。"""
    try:
        with open(path, "rb") as file:
            data = file.read()
    except OSError:
        return None
    if data[:2] != b"\xff\xd8":
        return None
    index = 2
    while index + 9 < len(data):
        marker = data[index + 1]
        # 无长度字段的标记: SOI/EOI/RSTn/TEM
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            index += 2
            continue
        seg_len = int.from_bytes(data[index + 2:index + 4], "big")
        # SOF0~SOF15，排除 DHT/JPG/DAC
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = int.from_bytes(data[index + 5:index + 7], "big")
            width = int.from_bytes(data[index + 7:index + 9], "big")
            return width, height
        index += 2 + seg_len
    return None


def capture_snapshot(ffmpeg, stream_url, out_path, quality=2, width=None,
                     socket_timeout_us=5_000_000, process_timeout=20,
                     input_format=None):
    """从直播流抓一帧存成 JPEG。

    返回 (out_path, None) 表示成功；返回 (None, 错误原因) 表示失败。
    """
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]

    # RTSP 强制 TCP（和 test_rtsp.py 的 -rtsp_transport tcp 一致）。
    # 注意这台机器的 ffmpeg 是 2018 的老版本：-timeout 是"监听模式超时"(deprecated)，
    # 传正数会让它去监听端口而报 "Unable to open RTSP for listening"；
    # 真正限制 socket 读写超时的是 -stimeout（单位微秒）。
    if stream_url.lower().startswith("rtsp://"):
        command += ["-rtsp_transport", "tcp", "-stimeout", str(socket_timeout_us)]

    if input_format:
        command += ["-f", input_format]
    command += ["-i", stream_url]

    # 可选的缩放，内存敏感的场景可加，例如 -vf scale=640:-2
    if width:
        command += ["-vf", f"scale={width}:-2"]

    # -frames:v 1 是关键：只出 1 帧，存完就退出；-q:v 2 是 JPEG 质量(2 最好 31 最差)
    command += ["-frames:v", "1", "-q:v", str(quality), out_path]

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=process_timeout)
    except subprocess.TimeoutExpired:
        return None, f"ffmpeg 超时（{process_timeout}s），流不可达或网络太慢"
    except OSError as exc:
        return None, f"无法启动 ffmpeg: {exc}"

    if result.returncode != 0:
        detail = (result.stderr or "").strip().splitlines()
        return None, "ffmpeg 退出码 %d: %s" % (
            result.returncode, detail[-1] if detail else "(无 stderr)")

    # 和 test_rtsp.py 一样，不信 returncode，直接检查文件是否真的生成
    if not os.path.isfile(out_path):
        return None, "ffmpeg 返回成功但文件没有生成"

    return out_path, None


def report(out_path):
    """打印截图结果：绝对路径、大小、宽高。"""
    size_kb = os.path.getsize(out_path) / 1024
    print(f"✅ 截图成功: {os.path.abspath(out_path)}  ({size_kb:.1f} KB)")
    dimension = jpeg_size(out_path)
    if dimension:
        print(f"   分辨率: {dimension[0]}×{dimension[1]}")
    else:
        print("   分辨率: (JPEG 头解析失败)")


def main():
    parser = argparse.ArgumentParser(description="从 RTSP/HTTP 流抓取一张截图")
    parser.add_argument("url", nargs="?", default=DEFAULT_RTSP_URL, help="流地址")
    parser.add_argument("-o", "--out", default=None, help="输出 JPEG 路径")
    parser.add_argument("-q", "--quality", type=int, default=2, help="JPEG 质量 2~31，默认 2")
    parser.add_argument("-w", "--width", type=int, default=None, help="缩放宽，如 640")
    parser.add_argument("-t", "--timeout", type=int, default=20, help="进程超时秒数，默认 20")
    parser.add_argument("--test-pattern", action="store_true",
                        help="离线自检：用 ffmpeg 内置 testsrc2 信号源，不连网络")
    args = parser.parse_args()

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("❌ 未找到 ffmpeg，请安装 ffmpeg 或把 ffmpeg.exe 所在目录加入 PATH。")
        print("   已检查: PATH、" + "、".join(FFMPEG_FALLBACKS))
        return 1

    if args.out:
        out_path = Path(args.out)
    else:
        out_path = snapshot_dir() / f"snapshot_{datetime.now():%Y%m%d_%H%M%S}.jpg"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.test_pattern:
        stream_url = "testsrc2=size=1280x720:rate=25"
        input_format = "lavfi"
        print("离线自检: 用 ffmpeg 内置测试信号源出图（不连网络）")
    else:
        stream_url = args.url
        input_format = None
        print(f"正在从流抓图: {stream_url} ...")

    print(f"ffmpeg : {ffmpeg}")
    print(f"输出   : {out_path}")

    path, error = capture_snapshot(
        ffmpeg, stream_url, out_path,
        quality=args.quality, width=args.width,
        process_timeout=args.timeout, input_format=input_format,
    )

    if not path:
        print(f"❌ 截图失败: {error}")
        return 1

    report(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
