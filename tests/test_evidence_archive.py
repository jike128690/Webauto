"""consumers/evidence_archive 单元测试：窗口整段落盘与 stale 随档（不连设备）。

不依赖设备与浏览器，可直接运行：
  python -m unittest discover -s tests
"""

import json
import tempfile
import time
import unittest
from pathlib import Path

from consumers import archive_samples
from core.ptz import PtzPosition
from core.vision.evidence import EvidenceStore
from devices.ptz import PtzStore


def pos(pan: float = 1000.0, ts: float | None = None) -> PtzPosition:
    """构造一条接口读数（缺省带当前时间戳）。"""
    return PtzPosition(pan=pan, tilt=0, zoom=213,
                       timestamp_ms=ts if ts is not None else time.time() * 1000)


class ArchiveSamplesTest(unittest.TestCase):
    """archive_samples：整段窗口 + 元数据 + stale 随档。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.evidence = EvidenceStore(Path(self.tmp.name))
        self.store = PtzStore()

    def tearDown(self):
        self.tmp.cleanup()

    def test_archives_window_with_metadata(self):
        for i in range(3):
            self.store.append(pos(pan=1000.0 + i))
        path = archive_samples(self.evidence, self.store, "fail_left",
                                reason="位移未达标")
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["reason"], "位移未达标")
        self.assertFalse(data["stale"])
        self.assertEqual(len(data["samples"]), 3)
        # 序号单调、describe 可读、原始读数齐全
        self.assertEqual([s["seq"] for s in data["samples"]], [1, 2, 3])
        self.assertIn("pan=", data["samples"][0]["describe"])
        self.assertEqual(data["samples"][0]["raw"]["zoom"], 213)

    def test_stale_state_archived_with_history(self):
        self.store.append(pos())
        self.store.mark_stale("接口断连")
        path = archive_samples(self.evidence, self.store, "fail_stale")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(data["stale"])
        self.assertEqual(data["stale_reason"], "接口断连")
        # 历史样本保留在档（断连前的最后观测是关键证据）
        self.assertEqual(len(data["samples"]), 1)

    def test_empty_window_still_archives(self):
        # 空窗口也是证据：“从未采到样”与“采样后断连”是两种故障
        path = archive_samples(self.evidence, self.store, "empty")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["samples"], [])
        self.assertFalse(data["stale"])


if __name__ == "__main__":
    unittest.main()
