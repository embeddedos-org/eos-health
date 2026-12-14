"""Tests for healthkey/vitals.py (run: python3 -m unittest apps/web/healthkey/test_vitals.py)."""

from __future__ import annotations

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from vitals import RespiratoryRateEstimator, SpO2Calculator, TemperatureProcessor  # noqa: E402

FS = 50.0


def breathing(rate_bpm: float, seconds: float, *, offset: float, amplitude: float,
              integer: bool, phase: float = 0.0) -> list:
    """Z-axis chest movement: a sine at the breathing rate around a resting offset."""
    f = rate_bpm / 60.0
    samples = []
    for i in range(int(FS * seconds)):
        v = offset + amplitude * math.sin(2 * math.pi * f * i / FS + phase)
        samples.append(float(round(v)) if integer else v)
    return samples


class RespiratoryRateTest(unittest.TestCase):
    def setUp(self):
        self.est = RespiratoryRateEstimator()

    def test_float_signal(self):
        res = self.est.estimate(breathing(15, 20, offset=0.0, amplitude=0.05,
                                          integer=False, phase=0.3))
        self.assertTrue(res.is_valid)
        self.assertAlmostEqual(res.breaths_per_min, 15.0, delta=1.5)

    def test_integer_counts_crossing_through_the_mean(self):
        # Raw accelerometer counts are integers; when the mean is itself a
        # count, the signal passes through the mean on an exact sample.
        res = self.est.estimate(breathing(15, 20, offset=1000.0, amplitude=100.0,
                                          integer=True))
        self.assertTrue(res.is_valid, res)
        self.assertAlmostEqual(res.breaths_per_min, 15.0, delta=1.5)

    def test_flat_sample_at_the_mean_counts_once(self):
        # Mean exactly 0. -1, 0, 0, 1 is one crossing, not zero and not two.
        one_cycle = [-1.0] * 24 + [0.0, 0.0] + [1.0] * 48 + [0.0] + [-1.0] * 24
        signal = one_cycle * 8          # 8 cycles of 99 samples, about 30/min
        res = self.est.estimate(signal)
        self.assertTrue(res.is_valid, res)
        self.assertAlmostEqual(res.breaths_per_min, 30.0, delta=4.0)

    def test_still_signal_is_invalid(self):
        res = self.est.estimate([512.0] * 600)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.breaths_per_min, 0.0)

    def test_too_short_is_invalid(self):
        self.assertFalse(self.est.estimate([0.0, 1.0] * 100).is_valid)


class TemperatureProcessorTest(unittest.TestCase):
    def setUp(self):
        self.tp = TemperatureProcessor()

    def test_warm_ambient_lowers_core_estimate(self):
        ref = self.tp.process(34.5, ambient_temp_c=22.0)
        warm = self.tp.process(34.5, ambient_temp_c=30.0)
        self.assertLess(warm.celsius, ref.celsius)

    def test_cold_ambient_raises_core_estimate(self):
        ref = self.tp.process(34.5, ambient_temp_c=22.0)
        cold = self.tp.process(34.5, ambient_temp_c=14.0)
        self.assertGreater(cold.celsius, ref.celsius)

    def test_reference_ambient_uses_baseline_offset(self):
        result = self.tp.process(34.5, ambient_temp_c=22.0)
        self.assertAlmostEqual(result.celsius, 37.0, places=1)


def square(dc: float, amplitude: float, n: int = 20) -> list:
    """A square wave around `dc`: its RMS AC component equals `amplitude`."""
    return [dc + (amplitude if i % 2 else -amplitude) for i in range(n)]


class SpO2ValidityTest(unittest.TestCase):
    def setUp(self):
        self.calc = SpO2Calculator()

    def test_raw_value_above_100_is_not_valid(self):
        # Flat red channel: R = 0, so the calibration curve gives 110 %.
        result = self.calc.calculate([1000.0] * 20, square(1000.0, 10.0))
        self.assertEqual(result.spo2_pct, 100.0)
        self.assertFalse(result.is_valid)

    def test_normal_reading_is_valid(self):
        # R = 0.8, so SpO2 = 110 - 25 * 0.8 = 90 %.
        result = self.calc.calculate(square(1000.0, 8.0), square(1000.0, 10.0))
        self.assertAlmostEqual(result.spo2_pct, 90.0, places=1)
        self.assertTrue(result.is_valid)


if __name__ == "__main__":
    unittest.main()
