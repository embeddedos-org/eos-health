"""A small maximum just before the R wave must not be reported as the R peak."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from healthband_desktop.ecg import ECGProcessor


def peaks_of(samples):
    ecg = ECGProcessor()
    ecg.add_samples(samples)
    return ecg, ecg.detect_r_peaks()


class TallestPeakTest(unittest.TestCase):
    def test_wave_before_the_r_peak(self):
        # A 0.35 wave 30 samples (120 ms) before each second R wave of 1.0.
        samples = [0.0] * 1000
        for n, r in enumerate((125, 325, 525, 725, 925)):
            samples[r] = 1.0
            if n % 2:
                samples[r - 30] = 0.35
        ecg, peaks = peaks_of(samples)
        self.assertEqual(peaks, [125, 325, 525, 725, 925])
        self.assertEqual(ecg.compute_rmssd(), 0.0)

    def test_smaller_maximum_after_the_r_peak_is_still_ignored(self):
        samples = [0.0] * 200
        samples[50], samples[80] = 1.0, 0.6
        self.assertEqual(peaks_of(samples)[1], [50])


if __name__ == "__main__":
    unittest.main()
