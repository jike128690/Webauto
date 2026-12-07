# -*- coding: utf-8 -*-
"""球机云台接口客户端：位置查询（纯文本响应，字段别名自动识别）。

接口（CGI，user/pwd 拼在 URL 上做唯一鉴权）：
  GET {base_url}/cgi-bin/ptz_abs_cgi?action=get&user=admin&pwd=admin

实测响应（纯文本）：
  XCoord=2471\r\nYCoord=197\r\nCZoom=0\r\n
兼容格式（字段别名，键大小写不敏感）：
  P=123.4,T=56.7,Z=3.2
映射：水平 XCoord/P -> pan，俯仰 YCoord/T -> tilt，变倍 CZoom/Z -> zoom。

原生读数单位 0.01°（1° = 100）：
  pan  0~36000 对应 0~360°（水平一周，环绕）；
  tilt 0~33000 对应 330° 周期（俯仰环绕），上仰区间 0~9000 对应 0~90°；
换算与方向判定见 core/ptz/kinematics.py（原始读数直接给 core，不在 client 里换算）。
鉴权参数经 BaseClient.default_params 并入每个请求，异常/日志自动打码；
解析出的 PtzPosition 供 core.ptz 差值/收敛计算与 assertions 判定消费。
"""

import re
import time

from core.ptz.position import PtzPosition

from .base_client import BaseClient, TransportError

# 响应字段别名 -> 标准字段（键统一小写匹配）
_FIELD_ALIASES = {
    "p": "pan", "xcoord": "pan",
    "t": "tilt", "ycoord": "tilt",
    "z": "zoom", "czoom": "zoom",
}

# 键值对：XCoord=2471 / P=12.3 / CZoom=+3（容忍空白/正负号/小数/未知字段）
_PAIR_RE = re.compile(
    r"\b(?P<key>[A-Za-z_]\w*)\s*=\s*(?P<val>[+-]?\d+(?:\.\d+)?)")


class PtzClient(BaseClient):
    """云台位置查询：调位置接口并解析为 PtzPosition（带采样时间戳）。"""

    POSITION_PATH = "/cgi-bin/ptz_abs_cgi"

    def get_position(self) -> PtzPosition:
        """查询云台当前位置（水平/俯仰/变倍 + 采样时间戳，接口原生单位）。"""
        text = self.get_text(self.POSITION_PATH, params={"action": "get"})
        return self._parse_position(text)

    def _parse_position(self, text: str) -> PtzPosition:
        """把纯文本位置响应解析为 PtzPosition（字段别名自动识别）。

        容忍未知字段与空白；缺任一标准字段视为接口异常（TransportError），
        消息带响应原文与已识别字段，便于区分“接口没通”与“格式变了”。
        """
        fields: dict[str, float] = {}
        for m in _PAIR_RE.finditer(text):
            alias = m.group("key").lower()
            if alias in _FIELD_ALIASES:
                fields[_FIELD_ALIASES[alias]] = float(m.group("val"))
        missing = [k for k in ("pan", "tilt", "zoom") if k not in fields]
        if missing:
            raise TransportError(
                f"位置响应缺字段 {missing}，已识别 {sorted(fields)}，"
                f"实际响应: {text!r}")
        return PtzPosition(pan=fields["pan"], tilt=fields["tilt"],
                           zoom=fields["zoom"],
                           timestamp_ms=time.time() * 1000)
