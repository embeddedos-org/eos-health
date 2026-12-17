"""Tests for Clarke Error Grid zone classification.

The Zone D conditions were unreachable: they were a subset of the Zone E
conditions checked earlier in the elif chain, so every true Zone D point
was misclassified as Zone E.

Zone D ("failure to detect"): reference is extreme but the device reads
normal (70–180 mg/dL), so the clinician has no warning.

Zone E ("erroneous treatment"): reference is extreme and the device reads
the *opposite* extreme, so the clinician treats the wrong direction.
"""
import sys
import unittest

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent.parent))
from clinical.analysis.clinical_analysis_pipeline import clarke_error_grid


class TestClarkeZoneD(unittest.TestCase):
    """Zone D must be reachable and distinct from Zone E."""

    def _zone_for(self, ref, dev):
        """Return the zone index (0=A..4=E) for a single point."""
        result = clarke_error_grid(np.array([ref]), np.array([dev]))
        counts = result["zone_counts"]
        for z in range(5):
            if counts[z] == 1:
                return z
        raise AssertionError(f"No zone assigned for ref={ref}, dev={dev}")

    def test_zone_d_high_ref_normal_dev(self):
        """ref=300, dev=120 → device reads normal while patient is hyperglycemic."""
        z = self._zone_for(300.0, 120.0)
        self.assertEqual(z, 3, "Expected Zone D (failure to detect hyperglycemia)")

    def test_zone_d_low_ref_normal_dev(self):
        """ref=50, dev=120 → device reads normal while patient is hypoglycemic."""
        z = self._zone_for(50.0, 120.0)
        self.assertEqual(z, 3, "Expected Zone D (failure to detect hypoglycemia)")

    def test_zone_e_high_ref_low_dev(self):
        """ref=250, dev=50 → device reads low while patient is hyperglycemic."""
        z = self._zone_for(250.0, 50.0)
        self.assertEqual(z, 4, "Expected Zone E (erroneous treatment)")

    def test_zone_e_low_ref_high_dev(self):
        """ref=50, dev=250 → device reads high while patient is hypoglycemic."""
        z = self._zone_for(50.0, 250.0)
        self.assertEqual(z, 4, "Expected Zone E (erroneous treatment)")

    def test_zone_d_is_reachable(self):
        """Zone D must have a non-zero count with appropriate test data."""
        refs = np.array([300.0, 50.0, 280.0, 60.0])
        devs = np.array([120.0, 120.0, 150.0, 100.0])
        result = clarke_error_grid(refs, devs)
        self.assertGreater(result["zone_counts"][3], 0,
                           "Zone D count is zero — conditions are unreachable")

    def test_zone_d_and_e_are_distinct(self):
        """Points in Zone D must not be classified as Zone E."""
        # Mix of Zone D and Zone E points
        refs = np.array([300.0, 300.0, 50.0, 50.0])
        devs = np.array([120.0, 40.0, 120.0, 250.0])
        result = clarke_error_grid(refs, devs)
        self.assertGreater(result["zone_counts"][3], 0, "No Zone D points")
        self.assertGreater(result["zone_counts"][4], 0, "No Zone E points")


class TestClarkeZoneALowGlucose(unittest.TestCase):
    """Zone A for reference < 70 mg/dL must use ±15 mg/dL absolute criterion."""

    def _zone_for(self, ref, dev):
        result = clarke_error_grid(np.array([ref]), np.array([dev]))
        counts = result["zone_counts"]
        for z in range(5):
            if counts[z] == 1:
                return z
        raise AssertionError(f"No zone assigned for ref={ref}, dev={dev}")

    def test_low_ref_within_15_is_zone_a(self):
        """ref=65, dev=79 → |diff|=14 ≤ 15 → Zone A."""
        self.assertEqual(self._zone_for(65.0, 79.0), 0,
                         "ref=65, dev=79 should be Zone A (within ±15 mg/dL)")

    def test_low_ref_both_low_is_zone_a(self):
        """ref=65, dev=65 → Zone A."""
        self.assertEqual(self._zone_for(65.0, 65.0), 0)

    def test_low_ref_outside_15_is_not_zone_a(self):
        """ref=65, dev=81 → |diff|=16 > 15 → not Zone A."""
        self.assertNotEqual(self._zone_for(65.0, 81.0), 0,
                            "ref=65, dev=81 should NOT be Zone A (outside ±15 mg/dL)")

    def test_high_ref_still_uses_pct(self):
        """ref=100, dev=121 → |diff|/ref=0.21 > 0.20 → not Zone A."""
        self.assertNotEqual(self._zone_for(100.0, 121.0), 0,
                            "ref=100, dev=121 should not be Zone A (>20% relative)")

    def test_boundary_ref_70_uses_pct(self):
        """ref=70 is at the boundary; uses ±20% relative criterion."""
        # dev=84 → |diff|/ref = 14/70 = 0.20 → Zone A (exactly 20%)
        self.assertEqual(self._zone_for(70.0, 84.0), 0)
        # dev=85 → |diff|/ref = 15/70 ≈ 0.214 > 0.20 → not Zone A
        self.assertNotEqual(self._zone_for(70.0, 85.0), 0)


if __name__ == "__main__":
    unittest.main()
