import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import release
import romdiff
import xmb


class XmbTest(unittest.TestCase):
    def test_label(self):
        original = Image.new("RGB", (144, 80), "green")
        buf = io.BytesIO()
        original.save(buf, format="PNG")
        icons = []
        for lang, version in [("en", "1.1.1"), ("es-419", "1.1.1"), ("en", "1.2"), ("en", "1.2-rc.1")]:
            raw = xmb.labeled_icon(buf.getvalue(), lang, version)
            icon = Image.open(io.BytesIO(raw))
            self.assertEqual((icon.mode, icon.size), ("RGB", original.size))
            logo = (0, 0, 144, 58)
            self.assertEqual(icon.crop(logo).tobytes(), original.crop(logo).tobytes())
            icons.append(icon.tobytes())
        self.assertEqual(len(set(icons)), len(icons))
        self.assertTrue(romdiff.editable(xmb.ICON))
        self.assertFalse(romdiff.editable("/PSP_GAME/PIC1.PNG"))

    def test_release_uses_requested_version(self):
        for language_args in ([], ["--lang", "es-419"]):
            cmd = release.PY + ["tools/build.py", *language_args]
            with patch.dict(release.STEPS, build=cmd), patch.object(release.subprocess, "run") as run:
                run.return_value.returncode = 0
                for version in ("1.1.1", "1.2.0"):
                    self.assertFalse(release.run("build", "", version=version))
                    self.assertEqual(run.call_args.args[0], [*cmd, "--version", version])
