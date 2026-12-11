"""Tests for verification/run_l2_verification.py."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_l2_verification as rl2  # noqa: E402


class RunSimulationOutputTest(unittest.TestCase):
    """run_simulation() on a real child that prints what the simulations print."""

    def test_passing_simulation_that_prints_unicode_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            sim = Path(tmp) / "sim.py"
            sim.write_text(
                'print("  Electrode impedance: 10 k\\u03a9, LSB = 0.3 \\u00b5V")\n'
                'print("  5.0 mM \\u2192 estimated 5.1 mM")\n'
                'print("  OVERALL STATUS: \\u2705 ALL POWER SPECS MET")\n',
                encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                passed, output = rl2.run_simulation("stub", sim)
        self.assertTrue(passed, output)
        self.assertIn("10 kΩ", output)
        self.assertIn("✅ ALL POWER SPECS MET", output)


if __name__ == "__main__":
    unittest.main()
