"""Items the simulation cannot check are reported as not run, not passed."""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sensor_validation_suite as suite  # noqa: E402

UNCHECKED = ("Output stops on BLE disconnect", "Electrode impedance monitoring",
             "Thermal cutoff")


class NotRunTest(unittest.TestCase):
    def test_tens_firmware_behaviour_is_not_claimed(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result = suite.test_tens_safety(sim=True)
        checks = {c["name"]: c["passed"] for c in result["checks"]}
        for name in UNCHECKED:
            self.assertIsNone(checks[name], name)
        self.assertTrue(checks["Charge/pulse (Maximum)"])
        self.assertTrue(result["passed"])

    def test_summary_does_not_count_the_hba1c_protocol(self):
        ran = {"test": "stub", "passed": True, "checks": []}
        out = io.StringIO()
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)  # so a report folder relative to the cwd is discarded
            try:
                with mock.patch.multiple(suite, test_ecg=lambda sim: ran,
                                         test_spo2=lambda sim: ran, test_glucose=lambda sim: ran,
                                         test_semg=lambda sim: ran,
                                         test_tens_safety=lambda sim: ran), \
                        mock.patch.object(suite, "__file__", str(
                            Path(tmp) / "prototype" / "sensor-validation" / "suite.py")), \
                        contextlib.redirect_stdout(out):
                    self.assertTrue(suite.run_all_tests(sim=True))
                (report,) = Path(tmp).rglob("sensor_validation_*.json")
                summary = json.loads(report.read_text(encoding="utf-8"))["summary"]
            finally:
                os.chdir(cwd)
        self.assertIn("5/5 tests passed, 1 not run", out.getvalue())
        self.assertEqual((summary["passed"], summary["not_run"]), (5, 1))


if __name__ == "__main__":
    unittest.main()
