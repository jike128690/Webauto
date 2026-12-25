# -*- coding: utf-8 -*-
"""报告适配层：产物路径出口、证据收集、步骤封装与运行上下文。"""

from .artifacts import Artifact, clear_artifacts, record_artifact, take_artifacts
from .outputs import (
    allure_root,
    case_evidence_root,
    debug_dir,
    snapshot_dir,
    tool_dir,
)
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
    "allure_root",
    "case_evidence_root",
    "clear_artifacts",
    "current_run_id",
    "debug_dir",
    "evidence_dir",
    "record_artifact",
    "snapshot_dir",
    "step",
    "take_artifacts",
    "tool_dir",
]
