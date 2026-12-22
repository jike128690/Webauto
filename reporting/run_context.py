# -*- coding: utf-8 -*-
"""运行上下文：run_id、证据目录与 Allure CLI 版本约定。"""

import os
from datetime import datetime
from pathlib import Path

ALLURE_VERSION = "3.34.1"
ALLURE_PACKAGE = f"allure@{ALLURE_VERSION}"

RUN_ID_ENV = "WEB_AUTO_RUN_ID"
EVIDENCE_DIR_ENV = "WEB_AUTO_EVIDENCE_DIR"

_fallback_run_id: str | None = None


def current_run_id() -> str:
    """当前运行 ID：由 runner 经环境变量注入；直跑时退化为启动时间戳。"""
    value = os.environ.get(RUN_ID_ENV)
    if value:
        return value
    global _fallback_run_id
    if _fallback_run_id is None:
        _fallback_run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    return _fallback_run_id


def evidence_dir(default_root: Path) -> Path:
    """证据目录：runner 运行时指向本次 run/evidence；直跑按 run_id 分目录。"""
    override = os.environ.get(EVIDENCE_DIR_ENV)
    if override:
        return Path(override)
    return Path(default_root) / current_run_id()
