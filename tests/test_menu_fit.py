import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fit
import text


class MenuFitTests(unittest.TestCase):
    def test_expanded_quest_messages(self):
        # The normal width check ignores substitutions. Exercise the actual
        # hardware reports plus longer names and two-digit quantities.
        entries = text.load()
        levels = "Levels 1 and 2"

        def check(key, **values):
            entry = entries[key]
            line = entry["en"]
            for token, value in values.items():
                line = line.replace("$" + token, value)
            self.assertNotIn("$", line)
            group = fit.group(entry, "quests")
            self.assertFalse(fit.problems(entry, group, line), (key, line))
            if group == "window":
                # Only the first newline splits the centered objective popup.
                rows = 3 if key == "qtext.03b5d" else 2
                self.assertLessEqual(len(line.splitlines()), rows, line)
                for part in line.splitlines():
                    self.assertLessEqual(fit.width(part), 380, part)

        for key in ("qsummary.02834", "qsummary.02e93"):
            check(key, I="Wheat", D="Den of Mycetozoan", S=levels, N="3")
        for item in ("Rough Opal", "Rough Aquamarine"):
            check("qsummary.02a54", I=item, D="Coral Woods", S=levels, N="3")
        for enemy in ("Rhinenail", "Mandroten", "Death Bee Knight"):
            check("qtext.023e5", M=enemy, S=levels, N="10")
            check("qtext.0242d", M=enemy, S=levels)
            check("qtext.0247a", M=enemy, S=levels, I="Rough Aquamarine", N="10")
            check("qtext.024ac", M=enemy, S=levels, f="Kanonno", N="10")
        check("qtext.0245a", T="Barbatos", S=levels)
        for item in ("Mushroom", "Wheat", "Rough Aquamarine"):
            check("qtext.02409", I=item, S=levels, N="3")
            check("qtext.03b5d", I=item)

    def test_save_number_cells_cannot_embed_terminators(self):
        entries = text.load()
        for i, ascii_char in enumerate("0123456789 "):
            key = f"boot.{0x41e5cc + 4 * i:x}"
            with self.subTest(key=key):
                entry = entries[key]
                group = fit.group(entry, "system/rooms")
                self.assertEqual(len(entry["en"].encode("euc_jp")), 2)
                self.assertFalse(fit.problems(entry, group, entry["en"]))
                self.assertTrue(fit.problems(entry, group, ascii_char))

    def test_menu_labels_leave_room_for_values(self):
        entries = text.load()
        for key, long_label in (
            ("boot.42b02c", "Maximum HP"),
            ("boot.42b04c", "Physical Attack"),
            ("boot.429278", "Physical Attack Power"),
            ("boot.4292c0", "Level Limit"),
            ("boot.429884", "Armor and Gems"),
            ("boot.42ab30", "Grandmaster"),
        ):
            with self.subTest(key=key):
                entry = entries[key]
                group = "field_192x24_14"
                self.assertFalse(fit.problems(entry, group, entry["en"]))
                errors = fit.problems(entry, group, long_label)
                self.assertTrue(any("wide" in error for error in errors), errors)
