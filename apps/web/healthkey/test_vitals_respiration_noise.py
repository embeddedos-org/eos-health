"""Sensor noise must not be counted as breaths."""

from __future__ import annotations

import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vitals import RespiratoryRateEstimator  # noqa: E402

FS = 50


def noisy_breathing(rate_bpm, noise, seed, seconds=30):
    """0.05 g breathing sine on a 1 g offset, with Gaussian noise (g RMS)."""
    rng = random.Random(seed)
    return [1.0 + 0.05 * math.sin(2 * math.pi * rate_bpm / 60 * i / FS + 0.3) + rng.gauss(0, noise)
            for i in range(FS * seconds)]


class RespirationNoiseTest(unittest.TestCase):
    def test_rate_is_right_with_sensor_noise(self):
        for rate in (8, 15, 24, 30):
            for noise in (0.002, 0.01):
                for seed in range(5):
                    with self.subTest(rate=rate, noise=noise, seed=seed):
                        result = RespiratoryRateEstimator().estimate(noisy_breathing(rate, noise, seed))
                        self.assertTrue(result.is_valid, result)
                        self.assertAlmostEqual(result.breaths_per_min, rate, delta=1.5)

    def test_constant_signal_that_is_not_a_binary_fraction(self):
        result = RespiratoryRateEstimator().estimate([0.1] * 1000)
        self.assertEqual(result.breaths_per_min, 0.0)


if __name__ == "__main__":
    unittest.main()
