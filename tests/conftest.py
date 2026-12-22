"""根级 pytest 配置：为所有 suite 写 Allure 环境信息与执行器元数据。

只在带 --alluredir 运行时生效；值只写 ASCII（Allure/Java Properties
按 ISO-8859-1 读取，非 ASCII 会乱码）。
"""

import json
import platform
import socket
import subprocess
import sys
import time
from datetime import datetime
from importlib import metadata
from pathlib import Path

from config import cfg
from reporting import ALLURE_VERSION, current_run_id

PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SESSION_STARTED_AT = datetime.now()


def _version(dist_name: str) -> str:
    """读取已安装包版本，缺失时返回 unknown。"""
    try:
        return metadata.version(dist_name)
    except metadata.PackageNotFoundError:
        return "unknown"


def _git(*args: str) -> str:
    """读取 git 信息（失败不影响报告生成）。"""
    try:
        result = subprocess.run(
            ["git", "-C", str(PROJECT_ROOT), *args],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return result.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def _ascii(value: object) -> str:
    """把值收敛为单行 ASCII，避免 Java Properties 乱码。"""
    text = str(value).replace("\r", " ").replace("\n", " ")
    return text.encode("ascii", "replace").decode("ascii")


def _ptz_speed() -> str:
    """e2e 标定速度常量；仅用于环境信息展示。"""
    try:
        from cases.ptz_api_case import MOVE_SPEED

        return str(MOVE_SPEED)
    except Exception:
        return "unknown"


def _environment_lines(exitstatus: int) -> list[str]:
    """生成 environment.properties 内容（ASCII only）。"""
    t = cfg.thresholds.ptz
    run_id = current_run_id()
    items: list[tuple[str, object]] = [
        ("run.id", run_id),
        ("run.started_at", _SESSION_STARTED_AT.isoformat(timespec="seconds")),
        ("run.exitstatus", exitstatus),
        ("git.branch", _git("rev-parse", "--abbrev-ref", "HEAD")),
        ("git.commit", _git("rev-parse", "HEAD")),
        ("host", socket.gethostname()),
        ("platform", platform.platform()),
        ("python.version", sys.version.split()[0]),
        ("pytest.version", _version("pytest")),
        ("playwright.version", _version("playwright")),
        ("allure_pytest.version", _version("allure-pytest")),
        ("allure_cli.version", ALLURE_VERSION),
        ("site.url", cfg.site.url),
        ("device_api.base_url", cfg.device_api.base_url),
        (
            "browser",
            f"chrome({'headless' if cfg.site.headless else 'headed'})",
        ),
        ("ptz.speed", _ptz_speed()),
        ("ptz.min_delta_deg", t.min_delta_deg),
        ("ptz.zoom_min_delta_raw", t.zoom_min_delta_raw),
        ("ptz.stop_count", f"{t.stop_count} @ {t.poll_interval_ms}ms"),
    ]
    return [f"{key}={_ascii(value)}" for key, value in items]


def _write_executor(out_dir: Path) -> None:
    """写 executor.json，供报告显示本次运行标识。"""
    run_id = current_run_id()
    executor = {
        "name": "WebAutomation",
        "type": "local",
        "url": cfg.site.url,
        "buildName": run_id,
        "buildUrl": "",
        "buildOrder": int(time.time() * 1000),
        "reportName": "WebAutomation E2E",
    }
    (out_dir / "executor.json").write_text(
        json.dumps(executor, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def pytest_sessionfinish(session, exitstatus) -> None:
    """写 Allure 环境信息与 executor 元数据到结果目录。"""
    alluredir = session.config.getoption("--alluredir", default=None)
    if not alluredir:
        return
    out = Path(alluredir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.properties").write_text(
        "\n".join(_environment_lines(exitstatus)) + "\n",
        encoding="utf-8",
    )
    _write_executor(out)
