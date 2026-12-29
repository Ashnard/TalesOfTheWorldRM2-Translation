import json
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import es419 as es
import fit
import text


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.entry = dict(id="test", jp="テスト", en="English fallback")
        self.row = dict(source=es.digest(self.entry), state="draft", paragraphs=["¡Bienvenido!"])
        self.data = {"test": (self.entry, "dialogue", self.row)}

    def test_pending_uses_original_and_blocks_release(self):
        self.row.update(state="pending", paragraphs=[])
        lines = es.validate(self.data)
        insert = text.Insert({"test": self.entry}, lambda e: lines.get(e["id"]))
        self.assertEqual(insert("test", b"original", box="line"), b"original")
        with self.assertRaises(SystemExit):
            es.validate(self.data, complete=True)

    def test_review_is_bound_to_translation(self):
        value = es.validate(self.data)["test"]
        with self.assertRaises(SystemExit):
            es.validate(self.data, complete=True)
        self.row.update(state="approved", review=es.review_id(self.row, value))
        self.assertEqual(es.validate(self.data, complete=True), {"test": value})
        self.row["paragraphs"] = ["Otro texto"]
        with self.assertRaisesRegex(SystemExit, "stale review"):
            es.validate(self.data, complete=True)

    def test_kept_requires_reason_and_review(self):
        self.row.update(state="kept", paragraphs=[])
        with self.assertRaisesRegex(SystemExit, "reason"):
            es.validate(self.data)
        self.row.update(reason="Símbolo del juego", state="retain")
        with self.assertRaises(SystemExit):
            es.validate(self.data, complete=True)
        self.row.update(state="kept", review=es.review_id(self.row, None))
        self.assertEqual(es.validate(self.data, complete=True), {})

    def test_menu_labels_leave_room_for_values(self):
        for key, short, long in (
            ("boot.42b04c", "Atq. fís.", "Ataque físico"),
            ("boot.4292c0", "Nv. bajo", "Límite de nivel"),
            ("boot.42ab30", "Maestro", "Gran maestro"),
            ("boot.429884", "Armaduras", "Armaduras y joyas"),
        ):
            with self.subTest(key=key):
                entry = dict(self.entry, id=key)
                self.row["paragraphs"] = [short]
                self.assertEqual(es.render(entry, "field_192x24_14", self.row), short)
                self.row["paragraphs"] = [long]
                with self.assertRaisesRegex(ValueError, "next column"):
                    es.render(entry, "field_192x24_14", self.row)

    def test_protection(self):
        self.entry["jp"] = "$M %s ○○"
        for value in ["$M ○○", "$m %s ○○", "%s $M ○○", "$M %s ○○ 😀", "$M %s ○○ です"]:
            self.row["paragraphs"] = [value]
            with self.assertRaises(ValueError):
                es.render(self.entry, "dialogue", self.row)
        self.row["paragraphs"] = ["$M %s ○○"]
        self.assertEqual(es.render(self.entry, "dialogue", self.row), "$M %s ○○")

    def test_paragraphs_protected_terms_and_recap(self):
        self.assertEqual(es.wrap("Soy Reid Hershel", fit.width("Reid Hershel")), "Soy\nReid Hershel")
        self.assertEqual(es.wrap("Uno dos", 300, 4), "Uno\ndos")
        self.assertEqual(es.wrap("La World Tree", fit.width("World Tree")), "La\nWorld Tree")
        self.row["paragraphs"] = ["Uno", "Dos"]
        self.assertEqual(es.render(self.entry, "recap", self.row), "Uno\nDos\n")
        self.row["paragraphs"] = ["Sí"] * 129
        with self.assertRaisesRegex(ValueError, "128"):
            es.render(self.entry, "recap", self.row)

    def test_source_validation_and_merge(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(es, "HOME", Path(tmp)), \
                patch.object(es, "ID_HASH", hashlib.sha256(b"test").hexdigest()), \
                patch.object(fit, "entries", return_value=[(self.entry, "dialogue")]):
            folder = Path(tmp, "text")
            folder.mkdir()
            batch = Path(tmp, "batch.json")
            batch.write_text(json.dumps({"test": dict(self.row, jp=self.entry["jp"],
                                                       en=self.entry["en"], box="dialogue")}))
            es.merge(batch, es.catalog())
            self.assertEqual(es.validate(es.catalog())["test"], "¡Bienvenido!")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                es.merge(batch, es.catalog())
            other = folder / "other.json"
            other.write_text('{"test": {}, "test": {}}')
            with self.assertRaisesRegex(ValueError, "duplicate"):
                es.catalog()
            other.write_text('{"unknown": {}}')
            with self.assertRaisesRegex(ValueError, "unknown"):
                es.catalog()
            other.write_text("{}")
            self.entry["jp"] = "変更"
            with self.assertRaisesRegex(ValueError, "stale"):
                es.catalog()
