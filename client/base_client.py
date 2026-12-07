# -*- coding: utf-8 -*-
"""接口客户端基类：超时/重试/解析与异常包装。

只抛 TransportError（接口/网络异常）；业务状态一律作为数据返回，
由 core 计算与断言层判定，不在客户端抛业务异常。

鉴权参数（CGI 接口的 user/pwd）经 default_params 并入每个请求；
URL 中的敏感参数在异常消息里自动打码，不泄露到日志。
"""

import json
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from config import cfg

# URL 敏感参数打码（pwd/password/token/secret 的明文不进异常与日志）
_SECRET_RE = re.compile(r"(pwd|password|token|secret)=([^&]*)", re.IGNORECASE)


class TransportError(Exception):
    """接口/网络异常：连接失败、超时、非 2xx HTTP、响应解析失败。"""


class BaseClient:
    """外部接口客户端基类：子类实现业务接口并复用统一的请求封装。"""

    def __init__(self, base_url: str, *, timeout_ms: int = 5000,
                 retries: int = 1, verify_ssl: bool = False,
                 default_params: dict[str, str] | None = None):
        """初始化客户端（base_url 不带末尾斜杠；重试含首次共 retries+1 次）。

        default_params：并入每个请求的固定查询参数（如 CGI 接口的 user/pwd）。
        """
        self.base_url = base_url.rstrip("/")
        self.timeout_ms = timeout_ms
        self.retries = max(0, retries)
        self.verify_ssl = verify_ssl
        self.default_params = dict(default_params or {})

    # ---- 构建入口 ----
    @classmethod
    def from_config(cls) -> "BaseClient":
        """按 config.yaml 的 device_api 段构建客户端（含 user/pwd 鉴权参数）。"""
        d = cfg.device_api
        return cls(d.base_url, timeout_ms=d.timeout_ms, retries=d.retries,
                   default_params={"user": d.auth.user, "pwd": d.auth.pwd})

    # ---- 底层请求 ----
    def _fetch(self, method: str, path: str, *,
               params: dict[str, Any] | None = None,
               body: dict[str, Any] | None = None,
               headers: dict[str, str] | None = None) -> str:
        """发送请求并返回响应文本；接口/网络异常统一包装为 TransportError。"""
        url = self.base_url + path
        all_params = {**self.default_params, **(params or {})}
        if all_params:
            url += "?" + urllib.parse.urlencode(all_params)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        hdrs = {"Content-Type": "application/json"}
        hdrs.update(headers or {})
        # 内网设备多为自签名证书：默认不校验（与站点 ignore_https_errors 一致）
        ctx = None if self.verify_ssl else ssl._create_unverified_context()
        last_err: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                req = urllib.request.Request(url, data=data, headers=hdrs,
                                             method=method)
                with urllib.request.urlopen(
                        req, timeout=self.timeout_ms / 1000, context=ctx) as resp:
                    payload = resp.read()
                return payload.decode("utf-8", errors="replace")
            except (urllib.error.URLError, TimeoutError, OSError,
                    ValueError) as e:
                last_err = e
                if attempt < self.retries:
                    time.sleep(0.2 * (attempt + 1))  # 简单线性退避
        raise TransportError(
            f"{method} {self._mask_secrets(url)} 失败: {last_err}") from last_err

    @staticmethod
    def _mask_secrets(text: str) -> str:
        """把 pwd=xxx 等敏感参数打码后再进异常消息/日志。"""
        return _SECRET_RE.sub(r"\1=***", text)

    # ---- 便捷方法 ----
    def get_text(self, path: str, *,
                 params: dict[str, Any] | None = None) -> str:
        """GET 并返回原始文本（非 JSON 接口，如 CGI 的 P=,T=,Z= 响应）。"""
        return self._fetch("GET", path, params=params)

    def get_json(self, path: str, **kwargs) -> Any:
        """GET 并解析 JSON。"""
        return self._parse_json("GET", path, **kwargs)

    def post_json(self, path: str, **kwargs) -> Any:
        """POST 并解析 JSON。"""
        return self._parse_json("POST", path, **kwargs)

    def _parse_json(self, method: str, path: str, **kwargs) -> Any:
        """请求并把响应文本解析为 JSON（失败包装为 TransportError）。"""
        text = self._fetch(method, path, **kwargs)
        if not text:
            return None
        try:
            return json.loads(text)
        except ValueError as e:
            raise TransportError(
                f"{method} {self.base_url + path} 响应非合法 JSON: {e}") from e
