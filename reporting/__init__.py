# -*- coding: utf-8 -*-
"""报告适配层：证据收集、步骤封装与运行上下文。"""

from .artifacts import Artifact, clear_artifacts, record_artifact, take_artifacts
from .run_context import (
    ALLURE_PACKAGE,
    ALLURE_VERSION,
    EVIDENCE_DIR_ENV,
    RUN_ID_ENV,
    current_run_id,
    evidence_dir,
)
from .steps import step

__all__ = [
    "ALLURE_PACKAGE",
    "ALLURE_VERSION",
    "EVIDENCE_DIR_ENV",
    "RUN_ID_ENV",
    "Artifact",
    "clear_artifacts",
    "current_run_id",
    "evidence_dir",
    "record_artifact",
    "step",
    "take_artifacts",
]
