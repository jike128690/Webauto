"""产物统一出口：所有非日志落盘产物的路径唯一从这里出。

目录约定（全部收敛在 reports/ 下，生产方不再自行拼路径）：
  reports/allure/<run_id>/...   统一测试入口运行产物（script/run_tests.py）
  reports/<case>/<run_id>/      用例证据（cases/*，经 evidence_dir 包装落到 run 子目录）
  reports/debug/                页面对象调试截图/HTML（browser/base_page.py）
  reports/snapshots/            RTSP 快照等手工单文件产物
  reports/<tool>/<ts>/          工具型 demo 证据目录（script/*_demo.py、crawl_site）

日志不在本模块：logs/ 树由 config/logger.py 唯一出口。
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORTS_ROOT = PROJECT_ROOT / "reports"


def allure_root() -> Path:
    """统一测试入口（run_tests.py）的运行产物根。"""
    return REPORTS_ROOT / "allure"


def case_evidence_root(name: str) -> Path:
    """用例证据根：reports/<name>/，由 evidence_dir() 按运行上下文落到 run 子目录。"""
    return REPORTS_ROOT / name


def debug_dir() -> Path:
    """页面对象调试产物（截图/HTML）。"""
    return REPORTS_ROOT / "debug"


def snapshot_dir() -> Path:
    """手工工具单文件产物（RTSP 快照等）。"""
    return REPORTS_ROOT / "snapshots"


def tool_dir(name: str) -> Path:
    """工具型脚本证据根：reports/<name>/。"""
    return REPORTS_ROOT / name
