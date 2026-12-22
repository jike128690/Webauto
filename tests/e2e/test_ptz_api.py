"""云台接口判定 e2e 用例：UI 触发 -> 接口断言（复用 cases 链路函数，薄封装）。

执行顺序与 cases/ptz_api_case.py::main() 一致（先方向后变倍，按声明顺序串行）；
等停/取现值已切到新采样链路（detector/store 参数）：
  browser     PreviewPage.ptz.move_and_hold() / hold_zoom()  UI 触发（自动打标）
  devices/ptz PtzPoller 专线程常驻采样 -> PtzStore 环形缓存（session 级）
  consumers   StopDetector 等停（快/慢路径）；archive_samples 失败窗口归档
  core        PtzKinematics 原生读数 <-> 角度/倍数换算与判定（阈值取自 config）

判定哲学（镜像容忍）：过/不过只看幅度；方向反向不判错，经 MirrorTracker
成对归类镜像（左右镜像/上下镜像/云台镜像/变倍反向，仅标注不影响退出码）；
单边反向（不成对）判失败，由末尾汇总用例统一断言。

注意：云台是物理有状态设备，用例必须按序串行（pytest 默认即是）；
禁止 -n 并行（xdist 会打乱方向序列与云台状态）。
断言失败时证据先在本次 run 的 evidence/ 落盘，再由 conftest 统一附加到 Allure 报告。
"""

import allure
import pytest

from cases.ptz_api_case import (
    DIRECTIONS,
    ZOOM_DIRECTIONS,
    move_and_assert,
    zoom_and_assert,
)
from config.logger import logger

pytestmark = pytest.mark.e2e


@allure.epic("云台")
@allure.tag("real-device")
@allure.feature("云台接口判定")
@allure.story("方向转动")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("方向转动判定: {direction}")
@pytest.mark.parametrize("direction", DIRECTIONS)
def test_ptz_move(ptz_api, preview, stop_detector, ptz_sampler, mirror, direction):
    """单方向完整链路：等停 -> 记 before -> UI 长按转动 -> 等停 -> 幅度断言。"""
    with allure.step(f"[{direction}] 等停 -> UI 转动 -> 等停 -> 接口幅度断言"):
        move_and_assert(
            ptz_api,
            preview,
            direction,
            detector=stop_detector,
            store=ptz_sampler.store,
            mirror=mirror,
        )


@allure.epic("云台")
@allure.tag("real-device")
@allure.feature("云台接口判定")
@allure.story("变倍")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("变倍判定: {direction}")
@pytest.mark.parametrize("direction", ZOOM_DIRECTIONS)
def test_ptz_zoom(ptz_api, preview, stop_detector, ptz_sampler, mirror, direction):
    """单变倍方向完整链路：等停 -> 记 before -> UI 长按变倍 -> 等停 -> Z 增量断言。"""
    with allure.step(f"[{direction}] 等停 -> UI 变倍 -> 等停 -> Z 增量断言"):
        zoom_and_assert(
            ptz_api,
            preview,
            direction,
            detector=stop_detector,
            store=ptz_sampler.store,
            mirror=mirror,
        )


@allure.epic("云台")
@allure.tag("real-device")
@allure.feature("云台接口判定")
@allure.story("镜像检测")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("镜像归类汇总（仅标注，不影响退出码）")
def test_ptz_mirror_summary(mirror):
    """汇总全部方向观测：成对反向归类镜像（仅标注）；单边反向判失败。"""
    if not mirror.observed:
        pytest.skip("未收集到方向观测（用例被过滤或未执行）")
    for finding in mirror.findings():
        logger.info(f"镜像检测：{finding}")
        allure.attach(
            finding,
            name="镜像结论",
            attachment_type=allure.attachment_type.TEXT,
        )
    single = mirror.single_sided()
    assert not single, f"单边反向（不成对，无法归类镜像）: {single}"
