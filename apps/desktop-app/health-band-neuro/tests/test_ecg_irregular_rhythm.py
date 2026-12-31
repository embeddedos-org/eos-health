"""detect_arrhythmia() must report an irregular rhythm at any heart rate."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from healthband_desktop.ecg import ECGProcessor


def classify(rr_samples):
    """One-sample R spikes with the given RR intervals (samples at 250 Hz)."""
    samples = [0.0] * 20 + [1.0]
    for rr in rr_samples:
        samples += [0.0] * (rr - 1) + [1.0]
    ecg = ECGProcessor()
    ecg.add_samples(samples + [0.0] * 20)
    return ecg.detect_arrhythmia()


class IrregularRhythmTest(unittest.TestCase):
    def test_fast_irregular(self):
        result = classify([90, 180, 110, 170, 95, 150, 88, 185])   # 0.35-0.74 s
        self.assertEqual(result["type"], "tachycardia")
        self.assertTrue(result["irregular"])

    def test_slow_irregular(self):
        result = classify([250, 420, 300, 460, 260, 400])
        self.assertEqual(result["type"], "bradycardia")
        self.assertTrue(result["irregular"])

    def test_regular_rhythms_are_not_flagged(self):
        for rr, kind in ((125, "tachycardia"), (200, "normal_sinus_rhythm"), (300, "bradycardia")):
            with self.subTest(kind=kind):
                result = classify([rr] * 8)
                self.assertEqual(result["type"], kind)
                self.assertFalse(result["irregular"])

    def test_normal_rate_irregular_is_still_afib(self):
        result = classify([150, 260, 170, 250, 160, 240])
        self.assertEqual(result["type"], "atrial_fibrillation")
        self.assertTrue(result["irregular"])


if __name__ == "__main__":
    unittest.main()
