# -*- coding: utf-8 -*-
"""接口客户端基类：超时/重试/解析与异常包装。

只抛 TransportError（接口/网络异常）；业务状态一律作为数据返回，
由 core 计算与断言层判定，不在客户端抛业务异常。
"""

import json
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class TransportError(Exception):
    """接口/网络异常：连接失败、超时、非 2xx HTTP、响应解析失败。"""


class BaseClient:
    """外部接口客户端基类：子类实现业务接口并复用统一的请求封装。"""

    def __init__(self, base_url: str, *, timeout_ms: int = 5000,
                 retries: int = 1, verify_ssl: bool = False):
        """初始化客户端（base_url 不带末尾斜杠；重试含首次共 retries+1 次）。"""
        self.base_url = base_url.rstrip("/")
        self.timeout_ms = timeout_ms
        self.retries = max(0, retries)
        self.verify_ssl = verify_ssl

    def _request(self, method: str, path: str, *,
                 params: dict[str, Any] | None = None,
                 body: dict[str, Any] | None = None,
                 headers: dict[str, str] | None = None) -> Any:
        """发送请求并解析 JSON 响应；接口/网络异常统一包装为 TransportError。"""
        url = self.base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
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
                return json.loads(payload) if payload else None
            except (urllib.error.URLError, TimeoutError, OSError,
                    ValueError) as e:
                last_err = e
                if attempt < self.retries:
                    time.sleep(0.2 * (attempt + 1))  # 简单线性退避
        raise TransportError(f"{method} {url} 失败: {last_err}") from last_err

    def get_json(self, path: str, **kwargs) -> Any:
        """GET 并解析 JSON。"""
        return self._request("GET", path, **kwargs)

    def post_json(self, path: str, **kwargs) -> Any:
        """POST 并解析 JSON。"""
        return self._request("POST", path, **kwargs)
