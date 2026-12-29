"""统一测试入口：pytest -> Allure 结果 -> HTML 报告 -> 可选打开报告。

产物布局（按时间戳隔离）：
  reports/allure/<run_id>/results/   --alluredir 原始结果
  reports/allure/<run_id>/html/      allure generate 静态报告
  reports/allure/<run_id>/evidence/  本次运行失败证据
  logs/runs/<run_id>.log             本次运行完整日志（runner 与 pytest 子进程同写）
  reports/allure/history.jsonl       跨运行趋势历史（由 allurerc.json 指定）
  reports/allure/last_run.txt        最近一次 run_id

用法：
  python script/run_tests.py                       # 默认跑 e2e
  python script/run_tests.py --suite unit          # 跑单元测试
  python script/run_tests.py --suite all           # 全量
  python script/run_tests.py --open                # 生成后打开报告（阻塞）
  python script/run_tests.py --no-generate         # 只跑测试保留结果
  python script/run_tests.py --keep 5              # 只保留最近 5 次 run
  python script/run_tests.py -- -k move -x         # 透传额外 pytest 参数
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config.logger import RUN_LOG_ENV, enable_run_log, logger, run_log_dir
from config.logger import LOG_LEVEL_ENV, set_level
from reporting.outputs import allure_root
from reporting.run_context import (
    ALLURE_PACKAGE,
    EVIDENCE_DIR_ENV,
    RUN_ID_ENV,
)

ALLURE_ROOT = allure_root()
ALLURERC = PROJECT_ROOT / "allurerc.json"
_RUN_DIR_RE = re.compile(r"^\d{8}_\d{6}_(e2e|unit|all)(_\d+)?$")

_SUITE_TARGETS = {
    "e2e": ["tests/e2e"],
    "unit": ["tests", "--ignore=tests/e2e"],
    "all": ["tests"],
}


def _make_run_id(suite: str) -> str:
    """生成时间戳 run_id；同一秒重复运行时追加序号避免覆盖。"""
    base = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{suite}"
    candidate = base
    index = 2
    while (ALLURE_ROOT / candidate).exists():
        candidate = f"{base}_{index}"
        index += 1
    return candidate


def _npx() -> str:
    """定位 npx（Windows 下 shutil.which 返回 .CMD 全路径）。"""
    return shutil.which("npx") or "npx"


def _prune_runs(keep: int) -> None:
    """只保留最近 keep 次 run 目录与 run 日志（不触碰 history/last_run 等文件）。"""
    if keep <= 0 or not ALLURE_ROOT.exists():
        return
    runs = sorted(
        (
            path
            for path in ALLURE_ROOT.iterdir()
            if path.is_dir() and _RUN_DIR_RE.match(path.name)
        ),
        key=lambda path: path.name,
    )
    for old in runs[:-keep]:
        shutil.rmtree(old, ignore_errors=True)
        logger.debug(f"清理旧 run: {old.name}")
    run_logs = sorted(run_log_dir().glob("*.log"), key=lambda path: path.name)
    for old in run_logs[:-keep]:
        old.unlink(missing_ok=True)
        logger.debug(f"清理旧 run 日志: {old.name}")


def _run_pytest(
    targets: list[str],
    results_dir: Path,
    env: dict[str, str],
    extra: list[str],
) -> int:
    """执行 pytest；无论成败都返回退出码供后续生成报告。"""
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        *targets,
        f"--alluredir={results_dir}",
        "--clean-alluredir",
        *extra,
    ]
    logger.info("执行 pytest: " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=PROJECT_ROOT, env=env, check=False)
    return proc.returncode


def _generate_report(results_dir: Path, html_dir: Path, env: dict[str, str]) -> int:
    """调用固定版本 Allure CLI 生成静态报告。"""
    if not results_dir.exists() or not any(results_dir.glob("*-result.json")):
        logger.warning("未找到 Allure 结果文件（收集错误或用例为空），跳过报告生成")
        return 0
    cmd = [
        _npx(),
        "--yes",
        ALLURE_PACKAGE,
        "generate",
        str(results_dir),
        "-o",
        str(html_dir),
        "--clean",
        "--config",
        str(ALLURERC),
    ]
    logger.info("生成 Allure 报告: " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=PROJECT_ROOT, env=env, check=False)
    if proc.returncode != 0:
        logger.error(f"Allure 报告生成失败，退出码 {proc.returncode}")
        return proc.returncode
    logger.success(f"Allure 报告已生成: {html_dir / 'index.html'}")
    return 0


def _open_report(html_dir: Path, env: dict[str, str]) -> int:
    """启动 Allure 报告服务并打开浏览器（阻塞，Ctrl+C 结束）。"""
    if not html_dir.exists():
        logger.warning(f"报告目录不存在，跳过打开: {html_dir}")
        return 1
    cmd = [_npx(), "--yes", ALLURE_PACKAGE, "open", str(html_dir)]
    logger.info("打开 Allure 报告（Ctrl+C 结束）: " + " ".join(cmd))
    return subprocess.run(cmd, cwd=PROJECT_ROOT, env=env, check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="pytest + Allure 统一运行入口")
    parser.add_argument(
        "--suite",
        choices=sorted(_SUITE_TARGETS),
        default="e2e",
        help="执行范围（默认 e2e）",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        help="生成报告后启动服务并打开浏览器（阻塞）",
    )
    parser.add_argument(
        "--no-generate",
        action="store_true",
        help="只执行 pytest 并保留结果，不生成 HTML 报告",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="调试模式：日志切 DEBUG（runner 与 pytest 子进程，采样逐拍数据入日志）",
    )
    parser.add_argument(
        "--keep",
        type=int,
        default=10,
        help="保留最近 N 次 run 目录（默认 10）",
    )
    args, extra = parser.parse_known_args()
    if extra and extra[0] == "--":
        extra = extra[1:]

    run_id = _make_run_id(args.suite)
    run_dir = ALLURE_ROOT / run_id
    results_dir = run_dir / "results"
    html_dir = run_dir / "html"
    evidence_path = run_dir / "evidence"
    for directory in (results_dir, html_dir, evidence_path):
        directory.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env[RUN_ID_ENV] = run_id
    env[EVIDENCE_DIR_ENV] = str(evidence_path)
    run_log_path = run_log_dir() / f"{run_id}.log"
    env[RUN_LOG_ENV] = str(run_log_path)  # pytest 子进程按此追加 run 级日志
    enable_run_log(run_log_path)  # runner 进程自身的日志同写一份
    if args.debug:
        env[LOG_LEVEL_ENV] = "DEBUG"  # pytest 子进程切 DEBUG
        set_level("DEBUG")  # runner 自身切 DEBUG
    env.setdefault("PYTHONIOENCODING", "utf-8")

    logger.info(f"run_id={run_id}，suite={args.suite}，产物目录={run_dir}")
    pytest_rc = _run_pytest(_SUITE_TARGETS[args.suite], results_dir, env, extra)
    logger.info(f"pytest 退出码: {pytest_rc}")

    report_rc = 0
    if not args.no_generate:
        report_rc = _generate_report(results_dir, html_dir, env)
    else:
        logger.info(f"按 --no-generate 跳过报告生成，结果保留在: {results_dir}")

    try:
        (ALLURE_ROOT / "last_run.txt").write_text(run_id + "\n", encoding="utf-8")
        _prune_runs(args.keep)
    except Exception as e:
        logger.warning(f"更新 last_run / 清理旧 run 失败（不影响结果）: {e}")

    open_rc = 0
    if args.open and not args.no_generate:
        open_rc = _open_report(html_dir, env)

    return pytest_rc or report_rc or open_rc


if __name__ == "__main__":
    raise SystemExit(main())
