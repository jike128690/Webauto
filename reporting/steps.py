# -*- coding: utf-8 -*-
"""Allure 步骤适配：业务用例不直接 import allure，无上下文时退化为空操作。"""

from contextlib import nullcontext


def step(title: str):
    """返回 Allure step 上下文管理器；allure 不可用时退化为 nullcontext。"""
    try:
        import allure
    except Exception:
        return nullcontext()
    return allure.step(title)
