# -*- coding: utf-8 -*-
"""全局配置：OmegaConf 加载 config.yaml，命令行可覆盖。"""

from pathlib import Path

from omegaconf import OmegaConf

cfg = OmegaConf.merge(
    OmegaConf.load(Path(__file__).resolve().parent / "config.yaml"),
    OmegaConf.from_cli(),
)