# -*- coding: utf-8 -*-
"""RTSP 拉流帧源：ffmpeg 常驻解码 + MJPEG 管道切帧。

设备接口/页面控件只能证明“参数值改了”，不能证明“画面真的变了”；
本帧源把 RTSP 实时画面解码成 BGR 帧，供 core.vision 计算画质指标、做前后对比。

为什么用常驻 ffmpeg 进程，而不是每帧起一次：
    单次 RTSP 握手 + 解码约 1~3 秒，撑不起稳态窗口 500ms 级采样；
    常驻进程只握手一次，按 -vf fps 连续出帧，capture() 从队列取最新一帧。

本机 ffmpeg 是 2018 老版本（N-92722），参数差异（详见 rtsp_snapshot_demo.py）：
    -rtsp_transport tcp        与 test_rtsp.py 一致，走 TCP 避免 UDP 丢包
    -stimeout <微秒>           socket I/O 超时；-timeout 是“监听模式超时”(废弃别名)
    -f image2pipe -vcodec mjpeg -   JPEG 写到 stdout，按 SOI(FFD8)/EOI(FFD9) 切帧

时间戳：capture() 内用 time.time()*1000 现场采集，与 browser 层 action_mark
同一时钟，便于 core.vision.frame_window 按时间窗对齐。
队列只保留最新几帧，长时间不取帧时丢弃旧帧，避免读到过期画面。
"""

import os
import queue
import shutil
import subprocess
import threading
import time
from collections import deque

import cv2
import numpy as np

from .base import Frame, FrameSource

FFMPEG_FALLBACKS = (
    r"D:\Apps\ffmpeg\bin\ffmpeg.exe",
    r"C:\ffmpeg\bin\ffmpeg.exe",
)

_SOI = b"\xff\xd8"  # JPEG 起始
_EOI = b"\xff\xd9"  # JPEG 结束


def find_ffmpeg() -> str | None:
    """优先走 PATH，其次常见安装目录（与 test_rtsp.py 找 ffprobe 的逻辑一致）。"""
    path = shutil.which("ffmpeg")
    if path:
        return path
    for candidate in FFMPEG_FALLBACKS:
        if os.path.isfile(candidate):
            return candidate
    return None


class RtspFrameSource(FrameSource):
    """RTSP 帧源：ffmpeg 常驻进程按固定帧率输出 JPEG，按 JPEG 边界切帧。"""

    def __init__(self, url: str, *, fps: float = 4.0,
                 ffmpeg_path: str | None = None,
                 socket_timeout_us: int = 5_000_000,
                 start_timeout_s: float = 10.0,
                 capture_timeout_s: float = 8.0,
                 queue_size: int = 6):
        """fps=输出帧率（设备 25fps 时可降采样）；超时单位见参数名。"""
        if fps <= 0:
            raise ValueError(f"fps 必须为正数，当前: {fps}")
        self.url = url
        self.fps = fps
        self.ffmpeg_path = ffmpeg_path
        self.socket_timeout_us = socket_timeout_us
        self.start_timeout_s = start_timeout_s
        self.capture_timeout_s = capture_timeout_s
        self.queue_size = max(1, queue_size)

        self._proc: subprocess.Popen | None = None
        self._queue: queue.Queue[Frame] = queue.Queue(maxsize=self.queue_size)
        self._stop = threading.Event()
        self._first_frame = threading.Event()
        self._stderr_lines: deque[str] = deque(maxlen=20)
        self._threads: list[threading.Thread] = []

    # ---- 生命周期 ----
    def start(self) -> None:
        """启动 ffmpeg 并等到第一帧；失败抛 RuntimeError（附 ffmpeg stderr 末尾）。"""
        if self._proc is not None:
            return
        ffmpeg = self.ffmpeg_path or find_ffmpeg()
        if not ffmpeg:
            raise RuntimeError(
                "未找到 ffmpeg，请安装 ffmpeg 或把 ffmpeg.exe 所在目录加入 PATH")

        command = [
            ffmpeg, "-hide_banner", "-loglevel", "error",
            "-rtsp_transport", "tcp",
            "-stimeout", str(self.socket_timeout_us),
            "-i", self.url,
            "-vf", f"fps={self.fps}",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "2",
            "-",
        ]
        self._stop.clear()
        self._first_frame.clear()
        self._stderr_lines.clear()
        self._queue = queue.Queue(maxsize=self.queue_size)
        self._proc = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)

        self._threads = [
            threading.Thread(target=self._read_stdout, daemon=True,
                             name="rtsp-stdout"),
            threading.Thread(target=self._read_stderr, daemon=True,
                             name="rtsp-stderr"),
        ]
        for thread in self._threads:
            thread.start()

        deadline = time.monotonic() + self.start_timeout_s
        while time.monotonic() < deadline:
            if self._first_frame.is_set():
                return
            if self._proc.poll() is not None:  # ffmpeg 已退出（鉴权失败/地址不通等）
                break
            time.sleep(0.05)

        detail = " | ".join(list(self._stderr_lines)[-3:]) or "ffmpeg 无输出"
        self.stop()
        raise RuntimeError(f"RTSP 拉流启动失败: {detail}")

    def stop(self) -> None:
        """停止 ffmpeg 并回收线程与管道。"""
        proc = self._proc
        if proc is None:
            return
        self._stop.set()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)
        for thread in self._threads:
            thread.join(timeout=2)
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
        self._proc = None
        self._threads = []

    def capture(self) -> Frame:
        """取一帧（阻塞到有帧）；时间戳在取帧现场采集。"""
        proc = self._proc
        if proc is None:
            raise RuntimeError("帧源未启动，请先调用 start()")
        if proc.poll() is not None:
            detail = " | ".join(list(self._stderr_lines)[-3:]) or "无 stderr"
            raise RuntimeError(f"ffmpeg 已退出: {detail}")

        try:
            frame = self._queue.get(timeout=self.capture_timeout_s)
        except queue.Empty:
            raise RuntimeError(
                f"{self.capture_timeout_s}s 内没有新帧，流可能中断") from None
        # 丢弃积压的旧帧，只取最新画面（窗口统计要的是“当前”而非“历史”）
        while True:
            try:
                frame = self._queue.get_nowait()
            except queue.Empty:
                break
        return Frame(timestamp_ms=time.time() * 1000, image=frame.image,
                     source="rtsp")

    # ---- 后台读取 ----
    def _read_stdout(self) -> None:
        """按 JPEG SOI/EOI 边界从 MJPEG 管道切帧并解码入队。"""
        proc = self._proc
        if proc is None or proc.stdout is None:
            return
        buffer = bytearray()
        while not self._stop.is_set():
            chunk = proc.stdout.read(8192)
            if not chunk:
                break
            buffer.extend(chunk)
            while True:
                start = buffer.find(_SOI)
                if start < 0:  # 还没到新帧头，保留已有数据
                    break
                if start:
                    del buffer[:start]
                end = buffer.find(_EOI, 2)
                if end < 0:  # 帧数据还没收全
                    break
                jpeg = bytes(buffer[:end + 2])
                del buffer[:end + 2]
                image = cv2.imdecode(np.frombuffer(jpeg, np.uint8),
                                     cv2.IMREAD_COLOR)
                if image is None:
                    continue
                frame = Frame(timestamp_ms=time.time() * 1000, image=image,
                              source="rtsp")
                self._put_latest(frame)
                self._first_frame.set()

    def _read_stderr(self) -> None:
        """持续排空 ffmpeg stderr（否则管道写满会卡住 ffmpeg），只留末尾若干行。"""
        proc = self._proc
        if proc is None or proc.stderr is None:
            return
        for line in iter(proc.stderr.readline, b""):
            text = line.decode("utf-8", "replace").strip()
            if text:
                self._stderr_lines.append(text)

    def _put_latest(self, frame: Frame) -> None:
        """入队；队列满时丢最旧一帧（低延迟优先于完整历史）。"""
        try:
            self._queue.put_nowait(frame)
        except queue.Full:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                pass
            try:
                self._queue.put_nowait(frame)
            except queue.Full:
                pass
