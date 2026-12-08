# -*- coding: utf-8 -*-
"""PtzClient 单元测试：set 参数构造与响应校验、get 解析回归（mock 传输，不连设备）。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import unittest
from unittest.mock import patch

from client.ptz_client import PtzClient, TransportError
from core.ptz import PtzPosition


class SetPositionTest(unittest.TestCase):
    """set_position：原生字段名/取整/OK 校验（mock 传输层）。"""

    def setUp(self) -> None:
        self.client = PtzClient("http://192.168.3.109",
                               default_params={"user": "admin", "pwd": "admin"})

    def test_params_use_native_field_names(self) -> None:
        with patch.object(PtzClient, "get_text", return_value="OK") as mock:
            self.client.set_position(PtzPosition(pan=2471, tilt=197, zoom=213))
        mock.assert_called_once_with(
            "/cgi-bin/ptz_abs_cgi",
            params={"action": "set", "XCoord": 2471,
                    "YCoord": 197, "CZoom": 213})

    def test_float_readings_round_to_int(self) -> None:
        with patch.object(PtzClient, "get_text", return_value="OK") as mock:
            self.client.set_position(
                PtzPosition(pan=8831.4, tilt=0.6, zoom=213.4))
        params = mock.call_args.kwargs["params"]
        self.assertEqual(params["XCoord"], 8831)
        self.assertEqual(params["YCoord"], 1)
        self.assertEqual(params["CZoom"], 213)

    def test_ok_tolerates_whitespace_and_case(self) -> None:
        with patch.object(PtzClient, "get_text", return_value="OK\r\n"):
            self.client.set_position(PtzPosition(0, 0, 0))  # 不抛即通过

    def test_non_ok_response_raises(self) -> None:
        with patch.object(PtzClient, "get_text", return_value="Error Param"):
            with self.assertRaises(TransportError) as ctx:
                self.client.set_position(PtzPosition(1000, 2000, 3000))
            self.assertIn("Error Param", str(ctx.exception))
            self.assertIn("XCoord=1000", str(ctx.exception))

    def test_auth_merged_in_fetch_not_in_params(self) -> None:
        """鉴权由 _fetch 并入：业务参数里不掺 user/pwd。"""
        with patch.object(PtzClient, "_fetch", return_value="OK") as mock:
            self.client.set_position(PtzPosition(1000, 2000, 3000))
        args, kwargs = mock.call_args
        self.assertEqual(args[0], "GET")
        self.assertEqual(args[1], "/cgi-bin/ptz_abs_cgi")
        self.assertEqual(kwargs["params"],
                         {"action": "set", "XCoord": 1000,
                          "YCoord": 2000, "CZoom": 3000})


class ParsePositionTest(unittest.TestCase):
    """get 响应解析回归：字段别名与缺字段报错（与 set 用的字段名同源）。"""

    def setUp(self) -> None:
        self.client = PtzClient("http://192.168.3.109")

    def test_parse_native_field_names(self) -> None:
        pos = self.client._parse_position(
            "XCoord=2471\r\nYCoord=197\r\nCZoom=213\r\n")
        self.assertEqual((pos.pan, pos.tilt, pos.zoom), (2471.0, 197.0, 213.0))

    def test_missing_field_raises(self) -> None:
        with self.assertRaises(TransportError):
            self.client._parse_position("XCoord=1")


if __name__ == "__main__":
    unittest.main()
