# -*- coding: utf-8 -*-
"""全局配置：OmegaConf 加载 config.yaml，命令行可覆盖。

命令行覆盖约定：key=value 且不以 "-" 开头（如 runtime.mode=sync）。
不直接用 OmegaConf.from_cli()：它会把 pytest 参数/测试路径解析成 null 键
（如 "-k watchdog" -> {"-k": None, "watchdog": None}），曾静默把
cfg.watchdog 整段覆盖成 null 导致 AttributeError。
"""

import sys
from pathlib import Path

from omegaconf import OmegaConf


def _cli_overrides():
    """仅提取 key=value 且非选项前缀的参数作为配置覆盖。"""
    return OmegaConf.from_dotlist([
        arg for arg in sys.argv[1:] if "=" in arg and not arg.startswith("-")
    ])


cfg = OmegaConf.merge(
    OmegaConf.load(Path(__file__).resolve().parent / "config.yaml"),
    _cli_overrides(),
)
