import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fit
import text


class MenuFitTests(unittest.TestCase):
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
