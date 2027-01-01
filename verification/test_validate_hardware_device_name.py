"""Device-specific schematic checks follow the device folder's name
(run: python3 -m unittest verification/test_validate_hardware_device_name.py)."""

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


def schematic_checks(*parts):
    """Validate a one-schematic device at tmp/<parts...>; return the check names run."""
    before = len(vh.RESULTS)
    with tempfile.TemporaryDirectory() as tmp:
        dev = Path(tmp).joinpath(*parts)
        dev.mkdir(parents=True)
        (dev / "board.kicad_sch").write_text(
            "(kicad_sch GND VDD nRF52 BQ51013 LMP91000 ADS1299 TENS)", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            vh.validate_kicad_schematic(dev, "DEV")
    return {r["check"] for r in vh.RESULTS[before:]}


class DeviceNameTest(unittest.TestCase):
    def test_checkout_folder_name_does_not_select_other_devices_checks(self):
        # A checkout under e.g. ~/health-lab-review/ ran the HEALTH-LAB and
        # HEALTH-BAND checks on every device.
        checks = schematic_checks("health-lab-review", "health-band-tools",
                                  "devices", "health-ring")
        self.assertIn("SCH-NFC", checks)
        self.assertNotIn("SCH-AFE", checks)
        self.assertNotIn("SCH-EMG", checks)
        self.assertNotIn("SCH-TENS", checks)

    def test_each_device_gets_its_own_checks(self):
        self.assertTrue({"SCH-AFE"} <= schematic_checks("devices", "health-lab"))
        self.assertTrue({"SCH-EMG", "SCH-TENS"} <= schematic_checks("devices", "health-band-neuro"))
        self.assertFalse({"SCH-NFC", "SCH-AFE", "SCH-EMG"} & schematic_checks("devices", "health-key-ultra"))


if __name__ == "__main__":
    unittest.main()
