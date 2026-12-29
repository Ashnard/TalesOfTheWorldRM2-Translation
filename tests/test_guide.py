import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fit
import text


class GuideTest(unittest.TestCase):
    def test_repoint_updates_visible_rows(self):
        data = bytearray(64)
        struct.pack_into("<I", data, 0, 1)
        struct.pack_into("<4I", data, 48, 1, 0, 64, 66)
        data.extend(b"T\0" + "文".encode("euc_jp") + b"\0")
        original = bytes(data)
        self.assertEqual(text.guide(original, "", lambda key, raw, **kw: raw), original)
        body = b"First\nSecond\nLast"
        result = text.guide(original, "", lambda key, raw, **kw: body)
        count, _, _, start = struct.unpack_from("<4I", result, 48)
        self.assertEqual(count, 3)
        self.assertEqual(result[start:start + len(body)], body)

    def test_narrow_continuation(self):
        entry = {"id": "guide.015b", "box": "guide_body"}
        body = "Certain items appear under\nKey Items in your inventory. You\ncannot sell or discard them."
        wrapped = fit.guide_layout(entry, body)
        self.assertEqual(wrapped.split(), body.split())
        for line in wrapped.splitlines():
            self.assertLessEqual(fit.width(line[25:]), 60)
        self.assertEqual(fit.guide_layout(entry, "One\nTwo"), "One\nTwo")
        with self.assertRaisesRegex(ValueError, "12 rows"):
            fit.guide_layout(entry, "\n".join(["a" * 20] * 13))
