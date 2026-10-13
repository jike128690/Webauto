# -*- coding: utf-8 -*-
"""全局日志：loguru 统一配置，级别/文件等来自 config.yaml。"""

import sys
from pathlib import Path

from loguru import logger

from config import cfg

_PROJECT_ROOT = Path(__file__).resolve().parents[1]

_FMT = ("<fg #B0BEC5>{time:YYYY-MM-DD HH:mm:ss.SSS}</> | "
        "<bold><level>{level: <8}</level></bold> | "
        "<cyan>{name}</cyan>:<yellow>{line}</yellow> - "
        "<level>{message}</level>")
_FMT_PLAIN = ("{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | "
              "{name}:{line} - {message}")


def _setup():
    logger.remove()
    logger.add(sys.stderr, level=cfg.log.level, format=_FMT, colorize=True)
    if cfg.log.file:
        logger.add(_PROJECT_ROOT / cfg.log.file, level=cfg.log.level,
                   format=_FMT_PLAIN, encoding="utf-8-sig",
                   rotation=cfg.log.rotation, retention=cfg.log.retention)
    return logger


logger = _setup()