# -*- coding: utf-8 -*-
"""云台位置查询接口客户端。

TODO（设备 API 确认，见 web.md 落地建议）：
  - 路径：  POSITION_PATH 为占位，待确认真实接口路径；
  - 鉴权：  设备登录后的 Cookie/Token（可复用 browser 层登录态），待确认；
  - 字段：  响应中水平/俯仰/变倍字段名与单位（度/归一化），待确认；
确认后把 _parse_position 补齐即可接入 core.ptz / assertions。
"""

from core.ptz.position import PtzPosition

from .base_client import BaseClient


class PtzClient(BaseClient):
    """云台位置查询：调位置接口并解析为 PtzPosition（带采样时间戳）。"""

    POSITION_PATH = "/api/ptz/position"  # 占位：待确认真实路径

    def get_position(self) -> PtzPosition:
        """查询云台当前位置（水平/俯仰/变倍 + 采样时间戳）。"""
        # TODO: 打通设备 API 后，用 self.get_json(self.POSITION_PATH) 取数
        #       并经 _parse_position 解析为 PtzPosition。
        raise NotImplementedError(
            "云台位置接口待确认（路径/鉴权/字段），"
            "见 client/ptz_client.py 顶部 TODO")

    def _parse_position(self, payload: dict) -> PtzPosition:
        """把接口响应解析为 PtzPosition（字段映射待设备 API 确认）。"""
        # TODO: 按真实响应结构映射，如：
        # return PtzPosition(pan=payload["pan"], tilt=payload["tilt"],
        #                    zoom=payload["zoom"], timestamp_ms=...)
        raise NotImplementedError("响应字段映射待确认")
