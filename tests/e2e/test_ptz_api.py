"""云台接口判定 e2e 用例：UI 触发 -> 接口断言（复用 cases 链路函数，薄封装）。

执行顺序与 cases/ptz_api_case.py::main() 一致（先方向后变倍，按声明顺序串行）；
等停/取现值已切到新采样链路（detector/store 参数）：
  browser     PreviewPage.ptz.move_and_hold() / hold_zoom()  UI 触发（自动打标）
  devices/ptz PtzPoller 专线程常驻采样 -> PtzStore 环形缓存（session 级）
  consumers   StopDetector 等停（快/慢路径）；archive_samples 失败窗口归档
  core        PtzKinematics 原生读数 <-> 角度/倍数换算与判定（阈值取自 config）

注意：云台是物理有状态设备，用例必须按序串行（pytest 默认即是）；
禁止 -n 并行（xdist 会打乱方向序列与云台状态）。
断言失败时证据双写：reports/ptz_api_case/ 落盘 + Allure 报告附加。
"""

import allure
import pytest

from cases.ptz_api_case import (
    DIRECTIONS,
    ZOOM_DIRECTIONS,
    move_and_assert,
    zoom_and_assert,
)

pytestmark = pytest.mark.e2e


@allure.feature("云台接口判定")
@allure.story("方向转动")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("方向转动判定: {direction}")
@pytest.mark.parametrize("direction", DIRECTIONS)
def test_ptz_move(ptz_api, preview, stop_detector, ptz_sampler, direction):
    """单方向完整链路：等停 -> 记 before -> UI 长按转动 -> 等停 -> 方向断言。"""
    with allure.step(f"[{direction}] 等停 -> UI 转动 -> 等停 -> 接口方向断言"):
        move_and_assert(ptz_api, preview, direction,
                        detector=stop_detector, store=ptz_sampler.store)


@allure.feature("云台接口判定")
@allure.story("变倍")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("变倍判定: {direction}")
@pytest.mark.parametrize("direction", ZOOM_DIRECTIONS)
def test_ptz_zoom(ptz_api, preview, stop_detector, ptz_sampler, direction):
    """单变倍方向完整链路：等停 -> 记 before -> UI 长按变倍 -> 等停 -> Z 增量断言。"""
    with allure.step(f"[{direction}] 等停 -> UI 变倍 -> 等停 -> Z 增量断言"):
        zoom_and_assert(ptz_api, preview, direction,
                        detector=stop_detector, store=ptz_sampler.store)
