"""Validation tests for bundled p02 role palettes and render_palette_sheet.py."""
import copy
import json
from pathlib import Path
import sys
import unittest

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_palette_sheet as rps


class PaletteSheetTests(unittest.TestCase):
    def setUp(self):
        self.palettes_path = SKILL_ROOT / "assets" / "palettes.json"
        self.data = json.loads(self.palettes_path.read_text(encoding="utf-8"))

    def test_bundled_p02_palettes_pass_contrast_and_schema(self):
        self.assertEqual(self.data["version"], "p02-role-separated-1")
        self.assertTrue((SKILL_ROOT / "assets" / "palettes.png").is_file())
        self.assertTrue((SKILL_ROOT / "assets" / "palettes.svg").is_file())
        rps.validate(self.data)
        self.assertEqual(len(self.data["palettes"]), 4)

    def test_rejects_low_contrast_and_invalid_hex(self):
        bad_hex = copy.deepcopy(self.data)
        bad_hex["palettes"][0]["colors"][0]["fill"] = "#FFF"
        with self.assertRaises(ValueError):
            rps.validate(bad_hex)

        low_contrast = copy.deepcopy(self.data)
        low_contrast["palettes"][0]["colors"][0]["fill"] = "#202020"
        with self.assertRaises(ValueError):
            rps.validate(low_contrast)


if __name__ == "__main__":
    unittest.main()
