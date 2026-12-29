# -*- coding: utf-8 -*-
"""全局日志：loguru 统一配置，两种模式（开发阶段约定）。

模式：
  normal（默认）  INFO——运行摘要（启停/判定结论/断言结果），即 config.yaml 的 log.level；
  debug           DEBUG——normal 全部 + 采样链路逐拍数据（PTZ 位置/预览帧指标/RTSP 帧）。

开法（三选一，环境变量优先于 config.yaml）：
  script/run_tests.py --debug                  # runner 自身 + pytest 子进程全切 DEBUG
  $env:WEB_AUTO_LOG_LEVEL='DEBUG'; pytest ...  # 直跑进程切 DEBUG
  config.yaml log.level: DEBUG                 # 改默认（提交前记得改回）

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
# 级别覆盖环境变量（runner --debug / 直跑调试），优先于 config.yaml 的 log.level
LOG_LEVEL_ENV = "WEB_AUTO_LOG_LEVEL"

_FMT = ("<fg #B0BEC5>{time:YYYY-MM-DD HH:mm:ss.SSS}</> | "
        "<bold><level>{level: <8}</level></bold> | "
        "<cyan>{name}</cyan>:<yellow>{line}</yellow> - "
        "<level>{message}</level>")
_FMT_PLAIN = ("{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | "
              "{name}:{line} - {message}")

_RUN_SINK_ID: int | None = None
_RUN_SINK_PATH: Path | None = None


def effective_level() -> str:
    """当前生效级别：环境变量优先（大写归一），否则 config.yaml 的 log.level。"""
    return (os.environ.get(LOG_LEVEL_ENV) or cfg.log.level).upper()


def set_level(level: str) -> None:
    """运行时切换级别（重建全部 sink，含 run 日志；runner --debug 用）。"""
    os.environ[LOG_LEVEL_ENV] = level.upper()
    _rebuild()


def run_log_dir() -> Path:
    """run 级日志目录：约定与 app.log 同树（logs/runs/）。"""
    if cfg.log.file:
        return (_PROJECT_ROOT / cfg.log.file).parent / "runs"
    return _PROJECT_ROOT / "logs" / "runs"


def enable_run_log(path: str | Path) -> None:
    """记录 run 级日志路径并挂 sink（重复调用替换上一份）。"""
    global _RUN_SINK_PATH
    _RUN_SINK_PATH = Path(path)
    _attach_run_sink()


def _attach_run_sink() -> None:
    """（内部）挂/换 run 日志 sink。"""
    global _RUN_SINK_ID
    if _RUN_SINK_PATH is None:
        return
    if _RUN_SINK_ID is not None:
        try:
            logger.remove(_RUN_SINK_ID)
        except ValueError:
            pass  # 已随整体 remove 清掉（_rebuild 全量重建）
    _RUN_SINK_PATH.parent.mkdir(parents=True, exist_ok=True)
    _RUN_SINK_ID = logger.add(
        _RUN_SINK_PATH, level=effective_level(), format=_FMT_PLAIN, encoding="utf-8-sig"
    )


def _rebuild():
    """按当前生效级别重建全部 sink（stderr / app.log / run 日志）。"""
    global _RUN_SINK_ID, _RUN_SINK_PATH
    logger.remove()
    _RUN_SINK_ID = None  # 全量移除后旧 sink id 失效
    if _RUN_SINK_PATH is None:
        run_log = os.environ.get(RUN_LOG_ENV)  # 子进程：runner 经环境变量注入
        if run_log:
            _RUN_SINK_PATH = Path(run_log)
    level = effective_level()
    logger.add(sys.stderr, level=level, format=_FMT, colorize=True)
    if cfg.log.file:
        logger.add(_PROJECT_ROOT / cfg.log.file, level=level,
                   format=_FMT_PLAIN, encoding="utf-8-sig",
                   rotation=cfg.log.rotation, retention=cfg.log.retention)
    _attach_run_sink()


_rebuild()
