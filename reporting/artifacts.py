# -*- coding: utf-8 -*-
"""证据收集器：用例只登记产物路径，Allure 附加统一由 conftest 执行。"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Artifact:
    """待附加到测试报告的单个证据文件。"""

    path: Path
    name: str
    mime: str


_artifacts: list[Artifact] = []


def record_artifact(
    path: str | Path,
    name: str | None = None,
    mime: str = "application/octet-stream",
) -> None:
    """登记一个已落盘的证据文件（未在 pytest 生命周期内时只累积、不附加）。"""
    p = Path(path)
    _artifacts.append(Artifact(path=p, name=name or p.name, mime=mime))


def take_artifacts() -> list[Artifact]:
    """取出并清空当前登记的证据（由 conftest 在用例失败时调用）。"""
    items = list(_artifacts)
    _artifacts.clear()
    return items


def clear_artifacts() -> None:
    """清空当前登记的证据（每个用例开始时重置，避免跨用例串证据）。"""
    _artifacts.clear()
