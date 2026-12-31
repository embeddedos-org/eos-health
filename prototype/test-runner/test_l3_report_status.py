"""The level table in the L3 report agrees with the suite results."""

from __future__ import annotations

import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_l3_verification as l3  # noqa: E402


class LevelTableTest(unittest.TestCase):
    def hil_row(self, *passed):
        results = {f"suite {i}": {"passed": p} for i, p in enumerate(passed)}
        report = l3.generate_l3_report(results, time.time())
        (row,) = [line for line in report.splitlines() if "L3 — Prototype (HIL)" in line]
        return row

    def test_failed_suite(self):
        row = self.hil_row(True, False, True)
        self.assertNotIn("All software tests pass", row)
        self.assertNotIn("✅", row)
        self.assertIn("2/3 suites passed", row)

    def test_all_passed(self):
        self.assertEqual(
            self.hil_row(True, True),
            "| **L3 — Prototype (HIL)** | ✅ Simulation complete | "
            "All software tests pass · Hardware tests pending |")


if __name__ == "__main__":
    unittest.main()
