# -*- coding: utf-8 -*-
"""RtspStreamPoller 测试：字段解析/GOP 估算/store 语义/轮询失败语义/生命周期。

全部离线：probe/gop_fn 注入假探针（返回预置 ffprobe JSON），不碰真流、
不起 ffprobe 进程。probe 失败语义经 core.Poller 走 mark_stale（与
PreviewFrameStore 同款），固定周期节拍不因失败改变。
"""

import time

import pytest

from devices.rtsp import (
    RtspInfoStaleError,
    RtspInfoStore,
    RtspStreamInfo,
    RtspStreamPoller,
    build_stream_info,
    estimate_gop_from_types,
    parse_fps,
)

# 预置 ffprobe 探流结果（字段取自真实 25fps 主码流的典型值）
_RAW = {
    "stream": {
        "codec_name": "h264",
        "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
        "profile": "High",
        "level": 40,
        "width": 2560,
        "height": 1440,
        "pix_fmt": "yuvj420p",
        "bit_rate": "4194304",
        "r_frame_rate": "25/1",
        "avg_frame_rate": "25000/1001",
        "color_range": "pc",
        "color_space": "bt709",
    },
    "format": {"format_name": "rtsp", "bit_rate": "4404019"},
}


def _stub_probe() -> dict:
    return _RAW


# ---- 字段解析 ----


def test_parse_fps_variants():
    assert parse_fps("25/1") == 25.0
    assert parse_fps("25000/1001") == 24.98
    assert parse_fps("0/0") is None
    assert parse_fps("N/A") is None
    assert parse_fps(None) is None


def test_build_stream_info_converts_fields():
    info = build_stream_info(_RAW, timestamp_ms=1000.0, gop_frames=25.0)
    assert info.ok and info.reason == "流参数正常"
    assert info.codec == "h264" and info.profile == "High" and info.level == 40
    assert info.width == 2560 and info.height == 1440
    assert info.pix_fmt == "yuvj420p"
    assert info.bit_rate_kbps == 4096.0  # 4194304/1024
    assert info.r_frame_rate == 25.0 and info.avg_frame_rate == 24.98
    assert info.color_range == "pc" and info.color_space == "bt709"
    assert info.format_name == "rtsp"
    assert info.format_bit_rate_kbps == 4300.8  # 4404019/1024
    assert info.gop_frames == 25.0
    assert info.raw == _RAW  # 原始 JSON 全量随样本保存


def test_build_stream_info_missing_fields_become_none():
    raw = {"stream": {"codec_name": "h265", "width": 704, "height": 480}}
    info = build_stream_info(raw, timestamp_ms=1.0)
    assert info.bit_rate_kbps is None  # 码率缺失不误报 0
    assert info.profile is None and info.format_name is None


def test_stream_info_describe_renders_labels():
    info = build_stream_info(_RAW, timestamp_ms=1.0, gop_frames=25.0)
    text = info.describe()
    assert "编码格式" in text and "h264" in text
    assert "I帧间隔(GOP)" in text and "25.0" in text
    failed = RtspStreamInfo(timestamp_ms=1.0, ok=False, reason="探测失败")
    assert "探测失败" in failed.describe()


# ---- GOP 估算（纯函数） ----


def test_estimate_gop_from_types():
    assert estimate_gop_from_types(["I", "P", "P", "I", "P"]) == 3.0  # I@0,I@3
    assert estimate_gop_from_types(["I", "I", "I"]) == 1.0
    assert estimate_gop_from_types(["I"]) is None
    assert estimate_gop_from_types([]) is None


# ---- RtspInfoStore ----


def _info(age_ms: float = 0.0, ok: bool = True) -> RtspStreamInfo:
    return RtspStreamInfo(time.time() * 1000 - age_ms, ok,
                          "流参数正常" if ok else "探测失败")


def test_store_latest_and_stale_semantics():
    store = RtspInfoStore(keep_frames=3)
    with pytest.raises(RtspInfoStaleError, match="尚无"):
        store.latest()
    store.append(_info())
    assert store.latest().ok and store.is_fresh(1000)
    store.append(_info(ok=False))
    assert store.stale
    with pytest.raises(RtspInfoStaleError, match="探测失败"):
        store.latest()
    store.mark_stale("显式失败")
    with pytest.raises(RtspInfoStaleError, match="显式失败"):
        store.latest()


def test_store_latest_respects_max_age():
    store = RtspInfoStore()
    store.append(_info(age_ms=50_000))
    assert not store.is_fresh(1000)
    with pytest.raises(RtspInfoStaleError, match="最新流参数样本已"):
        store.latest(max_age_ms=1000)
    with pytest.raises(ValueError):
        store.latest(max_age_ms=-1)
    with pytest.raises(ValueError):
        store.is_fresh(-1)


def test_store_keeps_configured_history():
    store = RtspInfoStore(keep_frames=2)
    for _ in range(3):
        store.append(_info())
    assert len(store.snapshot()) == 2


# ---- RtspStreamPoller（真专线程，probe 注入） ----


def test_poller_samples_stream_info_and_gop():
    """probe 成功 -> store 出样本；gop_fn 完成后样本携带 GOP。"""
    with RtspStreamPoller("rtsp://stub", probe=_stub_probe,
                          gop_fn=lambda: 25.0, interval_ms=15,
                          query_timeout_ms=5000, keep_frames=3,
                          gop_frames=300) as poller:
        assert poller.is_running
        deadline = time.monotonic() + 1.0
        while not poller.store.snapshot() and time.monotonic() < deadline:
            time.sleep(0.02)
        latest = poller.store.latest(max_age_ms=5000)
        assert latest.ok and latest.codec == "h264"

        deadline = time.monotonic() + 1.0  # 假 gop_fn 立即完成
        while poller.gop_frames is None and time.monotonic() < deadline:
            time.sleep(0.02)
        assert poller.gop_frames == 25.0

        deadline = time.monotonic() + 1.0  # 后续样本自动携带 GOP
        while poller.store.latest(max_age_ms=5000).gop_frames is None \
                and time.monotonic() < deadline:
            time.sleep(0.02)
        assert poller.store.latest(max_age_ms=5000).gop_frames == 25.0


def test_poller_marks_stale_on_probe_failure_and_recovers():
    """probe 抛错 -> store stale 带原因；恢复后样本重新有效；再失败再次 stale。

    用调用计数门控观测每个确定状态（拍间隔 200ms >> 检查耗时，无竞态）。
    """
    import threading

    calls = []
    gate = threading.Lock()

    def flaky() -> dict:
        with gate:
            calls.append(1)
            index = len(calls)
        if index == 1:
            raise RuntimeError("流不可达")
        if index == 2:
            return _RAW
        raise RuntimeError("又断了")

    def wait_calls(n: int) -> None:
        deadline = time.monotonic() + 1.0
        while len(calls) < n and time.monotonic() < deadline:
            time.sleep(0.01)
        assert len(calls) >= n, f"第 {n} 拍未在预期时间内执行"

    with RtspStreamPoller("rtsp://stub", probe=flaky, gop_fn=lambda: None,
                          interval_ms=200, query_timeout_ms=5000,
                          keep_frames=3, gop_frames=0) as poller:
        wait_calls(1)  # 第 1 拍失败 -> stale 带原因
        assert poller.store.stale
        with pytest.raises(RtspInfoStaleError, match="流不可达"):
            poller.store.latest()

        wait_calls(2)  # 第 2 拍成功 -> 自愈（stale 清零，样本有效）
        assert not poller.store.stale
        assert poller.store.latest(max_age_ms=5000).codec == "h264"

        wait_calls(3)  # 第 3 拍失败 -> 再次 stale
        assert poller.store.stale


def test_poller_lifecycle_rules():
    """start 幂等、stop 幂等、一次性生命周期、上下文管理器。"""
    poller = RtspStreamPoller("rtsp://stub", probe=_stub_probe,
                              gop_frames=0, interval_ms=15,
                              query_timeout_ms=5000, keep_frames=2)
    poller.start()
    assert poller.is_running
    poller.start()  # 运行中幂等
    poller.stop()
    poller.stop()  # 已停止幂等
    assert not poller.is_running
    with pytest.raises(RuntimeError):
        poller.start()  # 一次性：重启请新建实例

    with RtspStreamPoller("rtsp://stub", probe=_stub_probe, gop_frames=0,
                          interval_ms=15, query_timeout_ms=5000,
                          keep_frames=2) as poller2:
        assert poller2.is_running
    assert not poller2.is_running


def test_poller_rejects_invalid_params():
    with pytest.raises(ValueError):
        RtspStreamPoller("rtsp://stub", interval_ms=0)
    with pytest.raises(ValueError):
        RtspStreamPoller("rtsp://stub", keep_frames=0)
    with pytest.raises(ValueError):
        RtspStreamPoller("rtsp://stub", gop_frames=-1)
