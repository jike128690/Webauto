# -*- coding: utf-8 -*-
"""全局日志：loguru 统一配置，级别/文件等来自 config.yaml。

日志统一收敛在 logs/ 树下：
  logs/app.log           全局滚动日志（跨运行共用，rotation/retention 见 config）
  logs/runs/<run_id>.log 每次运行的独立完整日志（runner 经 WEB_AUTO_RUN_LOG 注入，
                         runner 与 pytest 子进程同写一份；直跑无注入只进 app.log）
"""

import sys
import os
from pathlib import Path

from loguru import logger

from config import cfg

_PROJECT_ROOT = Path(__file__).resolve().parents[1]

# runner 注入本次运行独立日志路径的环境变量（与 EVIDENCE_DIR_ENV 同模式）
RUN_LOG_ENV = "WEB_AUTO_RUN_LOG"

_FMT = ("<fg #B0BEC5>{time:YYYY-MM-DD HH:mm:ss.SSS}</> | "
        "<bold><level>{level: <8}</level></bold> | "
        "<cyan>{name}</cyan>:<yellow>{line}</yellow> - "
        "<level>{message}</level>")
_FMT_PLAIN = ("{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | "
              "{name}:{line} - {message}")

_RUN_SINK_ID: int | None = None


def run_log_dir() -> Path:
    """run 级日志目录：约定与 app.log 同树（logs/runs/）。"""
    if cfg.log.file:
        return (_PROJECT_ROOT / cfg.log.file).parent / "runs"
    return _PROJECT_ROOT / "logs" / "runs"


def enable_run_log(path: str | Path) -> None:
    """给当前进程追加一份 run 级日志文件（重复调用先移除上一份）。"""
    global _RUN_SINK_ID
    if _RUN_SINK_ID is not None:
        logger.remove(_RUN_SINK_ID)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    _RUN_SINK_ID = logger.add(
        path, level=cfg.log.level, format=_FMT_PLAIN, encoding="utf-8-sig"
    )


def _setup():
    logger.remove()
    logger.add(sys.stderr, level=cfg.log.level, format=_FMT, colorize=True)
    if cfg.log.file:
        logger.add(_PROJECT_ROOT / cfg.log.file, level=cfg.log.level,
                   format=_FMT_PLAIN, encoding="utf-8-sig",
                   rotation=cfg.log.rotation, retention=cfg.log.retention)
    run_log = os.environ.get(RUN_LOG_ENV)
    if run_log:
        enable_run_log(run_log)
    return logger


logger = _setup()
