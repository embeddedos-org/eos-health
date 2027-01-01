"""BOM-VERIFIED-ICS needs a verified part number, not just the IC's name
(run: python3 -m unittest verification/test_validate_hardware_verified_ics.py)."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import validate_hardware as vh  # noqa: E402

TABLE = "| Part | Description | Manufacturer | Part number |\n|---|---|---|---|\n"


def verified_ics_result(rows):
    """Validate a device whose README holds a BOM table; return BOM-VERIFIED-ICS."""
    before = len(vh.RESULTS)
    with tempfile.TemporaryDirectory() as tmp:
        dev = Path(tmp) / "dev"
        dev.mkdir()
        (dev / "README.md").write_text("# Device\n\n" + TABLE + rows, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            vh.validate_bom(dev, "DEV")
    (result,) = [r for r in vh.RESULTS[before:] if r["check"] == "BOM-VERIFIED-ICS"]
    return result


class VerifiedIcsTest(unittest.TestCase):
    def test_ic_named_without_part_number_is_not_verified(self):
        result = verified_ics_result(
            "| U1 | MCU nRF52840 | Nordic | TBD |\n| U2 | AFE LMP91000 | TI | TBD |\n")
        self.assertEqual(result["level"], "WARN")
        self.assertIn("No verified IC part numbers", result["msg"])

    def test_verified_part_number_passes(self):
        result = verified_ics_result(
            "| U1 | MCU nRF52840 | Nordic | NRF52840-QIAA-R7 |\n| U2 | AFE LMP91000 | TI | TBD |\n")
        self.assertEqual(result["level"], "PASS")
        self.assertEqual(result["msg"], "Verified ICs: nRF52840")


if __name__ == "__main__":
    unittest.main()
