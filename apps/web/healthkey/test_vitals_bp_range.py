"""A blood pressure that had to be clamped is not a valid measurement."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vitals import BPEstimator  # noqa: E402


class BPRangeTest(unittest.TestCase):
    def test_clamped_pressure_is_not_valid(self):
        # 200 - 0.5 * 350 = 25 and 120 - 0.3 * 350 = 15 mmHg before clamping.
        result = BPEstimator().estimate(350.0)
        self.assertEqual((result.systolic_mmhg, result.diastolic_mmhg), (60.0, 40.0))
        self.assertFalse(result.is_valid)

    def test_only_the_diastolic_clamped_is_not_valid_either(self):
        self.assertFalse(BPEstimator().estimate(275.0).is_valid)   # 62.5 / 37.5

    def test_pressure_in_range_is_valid(self):
        result = BPEstimator().estimate(160.0)
        self.assertEqual((result.systolic_mmhg, result.diastolic_mmhg), (120.0, 72.0))
        self.assertTrue(result.is_valid)


if __name__ == "__main__":
    unittest.main()
