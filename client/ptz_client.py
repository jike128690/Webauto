"""球机云台接口客户端：位置查询/设置（纯文本响应，字段别名自动识别）。

查询接口（CGI，user/pwd 拼在 URL 上做唯一鉴权）：
  GET {base_url}/cgi-bin/ptz_abs_cgi?action=get&user=admin&pwd=admin

实测响应（纯文本）：
  XCoord=2471\r\nYCoord=197\r\nCZoom=0\r\n
兼容格式（字段别名，键大小写不敏感）：
  P=123.4,T=56.7,Z=3.2
映射：水平 XCoord/P -> pan，俯仰 YCoord/T -> tilt，变倍 CZoom/Z -> zoom。

设置接口（同一路径，action=set；参数为同一标尺的原生读数，实测响应恒为 "OK"）：
  GET {base_url}/cgi-bin/ptz_abs_cgi?action=set&XCoord=0&YCoord=0&CZoom=0

原生读数单位 0.01°（1° = 100）：
  pan  0~36000 对应 0~360°（水平一周，环绕）；
  tilt 0~36000 对应垂直整圆 360°（0°=水平、上仰为正；下俯下限为下俯 30°=33000），
     上仰区间 0~9000 对应 0~+90°；
  zoom 0~16384 对应实际倍数 1~25（放大=读数增大，缩小=读数减小）。
换算与方向判定见 core/ptz/kinematics.py（原始读数直接给 core，不在 client 里换算）。
鉴权参数经 BaseClient.default_params 并入每个请求，异常/日志自动打码；
解析出的 PtzPosition 供 core.ptz 差值/收敛/变倍判定与 assertions 消费；
set_position 下发绝对位置指令（幂等，重试安全），供用例前置定位/回环验证。
"""

import re
import time

from core.ptz.position import PtzPosition

from .base_client import BaseClient, TransportError

# 响应字段别名 -> 标准字段（键统一小写匹配）
_FIELD_ALIASES = {
    "p": "pan",
    "xcoord": "pan",
    "t": "tilt",
    "ycoord": "tilt",
    "z": "zoom",
    "czoom": "zoom",
}

# 键值对：XCoord=2471 / P=12.3 / CZoom=+3（容忍空白/正负号/小数/未知字段）
_PAIR_RE = re.compile(r"\b(?P<key>[A-Za-z_]\w*)\s*=\s*(?P<val>[+-]?\d+(?:\.\d+)?)")


class PtzClient(BaseClient):
    """云台位置接口：查询（解析为 PtzPosition）与设置（绝对位置 + 变倍）。"""

    POSITION_PATH = "/cgi-bin/ptz_abs_cgi"

    def get_position(self) -> PtzPosition:
        """查询云台当前位置（水平/俯仰/变倍 + 采样时间戳，接口原生单位）。

        变倍 Z 为原生读数：0~16384 对应实际倍数 1~25（0=1x）。
        """
        text = self.get_text(self.POSITION_PATH, params={"action": "get"})
        return self._parse_position(text)

    def set_position(self, pos: PtzPosition) -> None:
        """设置云台绝对位置与变倍（原生读数；timestamp_ms 忽略）。

        参数与 get 同一标尺（XCoord/YCoord/CZoom，四舍五入取整）；
        绝对目标指令幂等，超时重试安全。设备响应应为 "OK"（容忍空白/大小写），
        其他响应视为接口异常（TransportError 附原文，便于区分
        “接口没通”与“设备拒绝/格式变了”）。
        注意：指令下发后云台异步移动到位，验证最终位置前先等停
        （devices.ptz.PtzPoller + consumers.StopDetector）。
        """
        text = self.get_text(
            self.POSITION_PATH,
            params={
                "action": "set",
                "XCoord": int(round(pos.pan)),
                "YCoord": int(round(pos.tilt)),
                "CZoom": int(round(pos.zoom)),
            },
        )
        if text.strip().upper() != "OK":
            raise TransportError(
                f"设置位置响应非 OK: {text!r}（目标 XCoord={pos.pan:.0f} "
                f"YCoord={pos.tilt:.0f} CZoom={pos.zoom:.0f}）"
            )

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
                f"位置响应缺字段 {missing}，已识别 {sorted(fields)}，实际响应: {text!r}"
            )
        return PtzPosition(
            pan=fields["pan"],
            tilt=fields["tilt"],
            zoom=fields["zoom"],
            timestamp_ms=time.time() * 1000,
        )
