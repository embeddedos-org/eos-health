"""A flat signal has no R peaks, whatever its level."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from healthband_desktop.ecg import ECGProcessor


class FlatSignalTest(unittest.TestCase):
    def test_saturated_input_has_no_heart_rate(self):
        ecg = ECGProcessor()
        ecg.add_samples([1.0] * 1000)
        self.assertEqual(ecg.detect_r_peaks(), [])
        self.assertEqual(ecg.compute_heart_rate(), 0.0)
        self.assertEqual(ecg.detect_arrhythmia()["type"], "insufficient_data")

    def test_clipped_r_wave_counts_once_at_its_start(self):
        ecg = ECGProcessor()
        ecg.add_samples([0.0] * 50 + [1.0] * 5 + [0.0] * 50)
        self.assertEqual(ecg.detect_r_peaks(), [50])


if __name__ == "__main__":
    unittest.main()
