"""Tests for validate_hardware.py (run: python3 -m unittest verification/test_validate_hardware.py)."""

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


def decoupling_result(schematic_body):
    """Validate a one-file schematic; return the SCH-DECOUPLING result."""
    before = len(vh.RESULTS)
    with tempfile.TemporaryDirectory() as tmp:
        # A neutral directory name, so no device-specific check runs.
        dev = Path(tmp) / "dev"
        dev.mkdir()
        (dev / "board.kicad_sch").write_text(
            f"(kicad_sch GND VDD nRF52 {schematic_body})", encoding="utf-8"
        )
        with contextlib.redirect_stdout(io.StringIO()):
            vh.validate_kicad_schematic(dev, "DEV")
    (result,) = [r for r in vh.RESULTS[before:] if r["check"] == "SCH-DECOUPLING"]
    return result


class DecouplingCountTest(unittest.TestCase):
    def test_each_100nF_counted_once(self):
        result = decoupling_result('(value "100nF") (value "100nF")')
        self.assertEqual(result["level"], "WARN")
        self.assertIn("Only 2 decoupling caps", result["msg"])

    def test_three_caps_pass(self):
        result = decoupling_result('(value "100nF") (value "100n") (value "0.1uF")')
        self.assertEqual(result["level"], "PASS")
        self.assertIn("3 decoupling capacitors", result["msg"])

    def test_wavelength_and_inductor_not_counted(self):
        result = decoupling_result('"Broadband 400-1100nm" (value "100nH") (value "100nF")')
        self.assertIn("Only 1 decoupling caps", result["msg"])


def power_result(readme, check):
    """Validate a one-README device; return the result of the given POWER-* check."""
    before = len(vh.RESULTS)
    with tempfile.TemporaryDirectory() as tmp:
        dev = Path(tmp) / "dev"
        dev.mkdir()
        (dev / "README.md").write_text(readme, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            vh.validate_power_budget(dev, "DEV")
    (result,) = [r for r in vh.RESULTS[before:] if r["check"] == check]
    return result


class PowerConsumptionTest(unittest.TestCase):
    def test_battery_capacity_alone_is_not_consumption(self):
        result = power_result("Battery: 200mAh Li-Po. Lasts 7 days.\n", "POWER-CONSUMPTION")
        self.assertEqual(result["level"], "WARN")

    def test_battery_capacity_still_found(self):
        result = power_result("Battery: 200mAh Li-Po. Lasts 7 days.\n", "POWER-BATTERY")
        self.assertEqual(result["level"], "PASS")

    def test_consumption_figures_found(self):
        for text in ("Active: 4.2 mA", "Sleep 8uA", "Sleep 8 µA", "Radio 12mW", "Idle 30 µW",
                     "Battery 200 mAh, average draw 1.5 mA"):
            with self.subTest(text=text):
                self.assertEqual(power_result(text, "POWER-CONSUMPTION")["level"], "PASS")


def bom_result(build):
    """Build a device folder with build(dev); return the BOM-PRESENT result."""
    before = len(vh.RESULTS)
    with tempfile.TemporaryDirectory() as tmp:
        dev = Path(tmp) / "dev"
        dev.mkdir()
        (dev / "README.md").write_text("# Device\n", encoding="utf-8")
        build(dev)
        with contextlib.redirect_stdout(io.StringIO()):
            vh.validate_bom(dev, "DEV")
    (result,) = [r for r in vh.RESULTS[before:] if r["check"] == "BOM-PRESENT"]
    return result


class BomPresentTest(unittest.TestCase):
    def test_empty_bom_folder_is_not_a_bom(self):
        # The device trees ship hardware/.../bom/ holding only .gitkeep.
        def build(dev):
            (dev / "hardware" / "bom").mkdir(parents=True)
            (dev / "hardware" / "bom" / ".gitkeep").write_text("", encoding="utf-8")

        result = bom_result(build)
        self.assertEqual(result["level"], "WARN")
        self.assertIn("No BOM file or table found", result["msg"])

    def test_bom_file_still_found(self):
        def build(dev):
            (dev / "hardware" / "bom").mkdir(parents=True)
            (dev / "hardware" / "bom" / "board_bom.csv").write_text("Ref,Part\n", encoding="utf-8")

        result = bom_result(build)
        self.assertEqual(result["level"], "PASS")
        self.assertIn("board_bom.csv", result["msg"])


if __name__ == "__main__":
    unittest.main()
