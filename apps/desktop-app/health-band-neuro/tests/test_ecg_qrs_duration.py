"""compute_qrs_duration() must measure the QRS, not return a fixed window."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from healthband_desktop.ecg import ECGProcessor

FS = ECGProcessor.SAMPLE_RATE


def record(complex_, beats=5, spacing=250):
    """`complex_` maps an offset from the R peak (samples) to an amplitude."""
    s = [0.0] * (beats * spacing)
    for b in range(beats):
        for k, v in complex_.items():
            s[b * spacing + spacing // 2 + k] = v
    return s


def triangle(half):
    """R wave falling linearly from 1.0 to 0 at +/- `half` samples."""
    return {k: 1 - abs(k) / half for k in range(-half + 1, half)}


def duration(samples):
    ecg = ECGProcessor()
    ecg.add_samples(samples)
    return ecg.compute_qrs_duration()


class QrsDurationTest(unittest.TestCase):
    def test_width_follows_the_signal(self):
        # Base widths of 80 ms and 160 ms at 250 Hz; one sample (4 ms) per edge.
        self.assertAlmostEqual(duration(record(triangle(10))), 80.0, delta=8.0)
        self.assertAlmostEqual(duration(record(triangle(20))), 160.0, delta=16.0)

    def test_baseline_offset_does_not_change_the_width(self):
        base = record(triangle(10))
        self.assertEqual(duration([v + 0.2 for v in base]), duration(base))

    def test_q_and_s_waves_are_part_of_the_qrs(self):
        qrs = dict(triangle(6))
        qrs.update({-8: -0.15, -7: -0.2, 7: -0.3, 8: -0.3, 9: -0.2})
        # Q starts 8 samples before R and S ends 9 after: edges at -9 and +10.
        self.assertEqual(duration(record(qrs)), 19 / FS * 1000)

    def test_p_and_t_waves_are_not(self):
        qrs = triangle(10)
        with_pt = dict(qrs)
        with_pt.update({k: 0.15 for k in range(-45, -25)})   # P, ends 100 ms before R
        with_pt.update({k: 0.25 for k in range(50, 80)})     # T, starts 200 ms after R
        self.assertEqual(duration(record(with_pt)), duration(record(qrs)))

    def test_complex_cut_off_by_the_record_is_not_measured(self):
        ecg = ECGProcessor()
        ecg.add_samples([0.8, 1.0, 0.8, 0.6, 0.4, 0.2] + [0.0] * 200)
        self.assertEqual(ecg.compute_qrs_duration(), 0.0)


if __name__ == "__main__":
    unittest.main()
