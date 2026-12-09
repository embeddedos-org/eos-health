"""Tests for factory_calibration.CalibrationDB.get_production_summary()
(run: python3 -m unittest discover -s prototype/hardware-l3/calibration)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import factory_calibration  # noqa: E402


class ProductionSummaryTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.db = factory_calibration.CalibrationDB(
            Path(self._tmp.name) / "calibration.db")

    def tearDown(self):
        self.db.close()
        self._tmp.cleanup()

    def add_unit(self, serial, cal_results, test_results):
        self.db.register_unit(serial, "health-ring")
        for i, passed in enumerate(cal_results):
            self.db.save_calibration(serial, "ppg", f"gain_{i}", 1.0,
                                     passed=passed)
        for i, passed in enumerate(test_results):
            self.db.save_test_result(serial, f"test_{i}", passed)

    def summary(self):
        # serial -> (cal_count, cal_failures, test_count, test_failures)
        return {row[0]: tuple(row[5:]) for row in self.db.get_production_summary()}

    def test_counts_with_calibrations_and_tests(self):
        # 3 calibrations (1 failed) and 2 tests (1 failed).
        self.add_unit("EOS-RNG-TEST-0001", [True, False, True], [True, False])
        self.assertEqual(self.summary()["EOS-RNG-TEST-0001"], (3, 1, 2, 1))

    def test_counts_do_not_depend_on_the_other_table(self):
        # Adding tests must not change the calibration figures, and the
        # reverse.
        self.add_unit("EOS-RNG-TEST-0002", [True, True], [])
        self.add_unit("EOS-RNG-TEST-0003", [True, True], [True] * 5)
        self.add_unit("EOS-RNG-TEST-0004", [], [False, True, True])
        self.add_unit("EOS-RNG-TEST-0005", [False] * 4, [False, True, True])
        got = self.summary()
        self.assertEqual(got["EOS-RNG-TEST-0002"], (2, 0, 0, 0))
        self.assertEqual(got["EOS-RNG-TEST-0003"], (2, 0, 5, 0))
        self.assertEqual(got["EOS-RNG-TEST-0004"], (0, 0, 3, 1))
        self.assertEqual(got["EOS-RNG-TEST-0005"], (4, 4, 3, 1))

    def test_unit_without_records(self):
        self.add_unit("EOS-RNG-TEST-0006", [], [])
        self.assertEqual(self.summary()["EOS-RNG-TEST-0006"], (0, 0, 0, 0))

    def test_one_row_per_unit(self):
        self.add_unit("EOS-RNG-TEST-0007", [True] * 3, [True] * 3)
        self.add_unit("EOS-RNG-TEST-0008", [True], [True])
        rows = self.db.get_production_summary()
        self.assertEqual(sorted(r[0] for r in rows),
                         ["EOS-RNG-TEST-0007", "EOS-RNG-TEST-0008"])


if __name__ == "__main__":
    unittest.main()
