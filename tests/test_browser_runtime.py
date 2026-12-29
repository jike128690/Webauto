# -*- coding: utf-8 -*-
"""BrowserRuntime（BRT）单测：跨线程执行/异常透传/超时/自死锁拦截/任务收尾。"""

import asyncio
import threading
import time

import pytest

from browser.runtime import AsyncObjectProxy, BrowserRuntime


@pytest.fixture()
def runtime():
    brt = BrowserRuntime(name="test-brt")
    brt.start()
    yield brt
    if brt.is_running:
        brt.stop()


def test_run_returns_value_from_loop_thread(runtime):
    async def add(a, b):
        return a + b

    assert runtime.run(add(1, 2)) == 3


def test_run_propagates_exception_with_type(runtime):
    async def boom():
        raise ValueError("rt-err")

    with pytest.raises(ValueError, match="rt-err"):
        runtime.run(boom())


def test_run_timeout_raises_and_cancels_future(runtime):
    async def slow():
        await asyncio.sleep(30)
        return "never"

    with pytest.raises(TimeoutError):
        runtime.run(slow(), timeout_s=0.2)


def test_run_rejects_calls_from_brt_thread(runtime):
    async def call_run_inside_brt():
        async def noop():
            return 1
        return runtime.run(noop())

    with pytest.raises(RuntimeError, match="自投递死锁"):
        runtime.run(call_run_inside_brt())


def test_run_after_stop_raises(runtime):
    runtime.stop()

    async def noop():
        return 1

    with pytest.raises(RuntimeError):
        runtime.run(noop())


def test_one_shot_lifecycle_cannot_restart(runtime):
    runtime.stop()
    with pytest.raises(RuntimeError, match="一次性生命周期"):
        runtime.start()


def test_spawn_task_is_cancelled_on_stop():
    brt = BrowserRuntime(name="test-brt-spawn")
    brt.start()
    cancelled = threading.Event()

    async def forever():
        try:
            while True:
                await asyncio.sleep(0.05)
        except asyncio.CancelledError:
            cancelled.set()
            raise

    task = brt.spawn(forever())
    assert not task.done()
    brt.stop()
    assert cancelled.is_set(), "stop 应取消并等待常驻任务退出"


def test_spawn_task_runs_in_brt_loop(runtime):
    seen = {}

    async def record():
        seen["loop"] = asyncio.get_running_loop()

    async def wait_task():
        await record()

    task = runtime.spawn(record())

    async def _wait():
        await task

    runtime.run(_wait())
    assert seen["loop"] is runtime._loop


def test_proxy_runs_coroutine_methods_via_runtime(runtime):
    class FakeElement:
        __module__ = "playwright._impl"   # 模拟 playwright 对象以进入递归包装

        async def inner_text(self):
            return "hello"

    class FakePage:
        __module__ = "playwright._impl"

        def locator(self, selector):
            seen["selector"] = selector
            return FakeElement()

    seen = {}
    proxy = AsyncObjectProxy(FakePage(), runtime)

    text = proxy.locator("#rtc_media_player").inner_text()
    assert text == "hello"
    assert seen["selector"] == "#rtc_media_player"


def test_proxy_passes_plain_values_and_wraps_pw_objects(runtime):
    class FakePwPage:
        __module__ = "playwright.async_api"

        @property
        def url(self):
            return "https://example/preview"

        def keyboard(self):
            return FakeKeyboard()

        async def title(self):
            return "title"

    class FakeKeyboard:
        __module__ = "playwright.async_api"

        async def press(self, key):
            seen["key"] = key
            return None

    seen = {}
    proxy = AsyncObjectProxy(FakePwPage(), runtime)

    assert proxy.url == "https://example/preview"          # 纯值原样
    assert proxy.title() == "title"                        # 协程方法经 run
    keyboard = proxy.keyboard()                            # pw 对象递归包装
    assert isinstance(keyboard, AsyncObjectProxy)
    keyboard.press("Enter")
    assert seen["key"] == "Enter"


def test_stop_is_idempotent_when_not_started():
    brt = BrowserRuntime()
    brt.stop()  # 未启动：空操作，不抛
    assert not brt.is_running
