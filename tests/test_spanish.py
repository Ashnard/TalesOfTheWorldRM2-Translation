import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import batches
import build
import fit
import spanish
import text


class FontTest(unittest.TestCase):
    def test_catalog(self):
        reserved = set(spanish.SLOTS + spanish.RETIRED)
        for key, row in text.load().items():
            self.assertFalse(reserved.intersection(row["jp"] + row["en"]), key)

    def test_round_trip(self):
        line = "¿Qué pasó? ¡Ánimo, señor!\nPingüino %s $M ♪ " + spanish.LETTERS
        self.assertEqual(spanish.decode(spanish.encode(line)), line)
        self.assertEqual(spanish.encode("n\u0303"), spanish.encode("ñ"))
        self.assertEqual(fit.width("n\u0303"), fit.width("ñ"))
        self.assertEqual(fit.width(spanish.LETTERS), 207)
        self.assertEqual(spanish.encode(spanish.LETTERS),
                         b"".join(bytes([0xa7, x]) for x in range(0xa1, 0xb1)))
        for ch in spanish.LETTERS:
            self.assertTrue(batches.encodable(ch))
        for ch in spanish.SLOTS + spanish.RETIRED + "ç":
            with self.assertRaises(ValueError):
                spanish.encode(ch)

    def test_elf(self):
        elf = build.patch(text.sources()[0][1], es=True)
        for va, size in ((0x41E5F8, 20), (0x41E654, 12)):
            start = va + 0xc0
            self.assertEqual(elf[start:start + size + 1], b" " * size + b"\0")
        start = fit.WIDTHS_AT + 0xc0
        rows = list(struct.iter_unpack("<HBB", elf[start:start + 4 * fit.WIDTHS]))
        self.assertEqual(rows, sorted(rows))
        self.assertEqual({c: max(6, w) for c, _, w in rows}, fit.widths())
        for c in spanish.LETTERS:
            offset = spanish.CONVERSION + 2 * (spanish.encode(c)[1] - 0xa1)
            self.assertEqual(struct.unpack_from("<H", elf, offset)[0], ord(c))
            self.assertEqual(fit.width(c), spanish.ADVANCE[c])

    def test_insert(self):
        entry = {"id": "test", "en": "¡Sí!\n¿Tú?"}
        raw = text.Insert({"test": entry})("test", b"", box="line")
        self.assertEqual(spanish.decode(raw), "¡Sí!\r\n¿Tú?")
        self.assertEqual(len(spanish.encode("año")), 4)
