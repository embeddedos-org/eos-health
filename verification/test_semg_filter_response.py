#!/usr/bin/env python3
"""sEMG filter gain at the frequencies the source states: 20-450 Hz, 50 Hz notch."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
/* Steady-state gain of the bandpass and notch, over the last of 4 s. The
 * filters are called directly so the RMS envelope's rounding is not included. */
static double gain(double hz)
{
    float bx[5] = {0}, by[5] = {0}, nx[3] = {0}, ny[3] = {0};
    double sq = 0.0;
    for (int i = 0; i < 4 * SEMG_FS; i++) {
        float x = (float)(1000.0 * sin(2.0 * M_PI * hz * i / SEMG_FS));
        double y = apply_notch(apply_bandpass(x, bx, by), nx, ny);
        if (i >= 3 * SEMG_FS) sq += y * y;
    }
    return sqrt(sq / SEMG_FS) / (1000.0 / sqrt(2.0));
}

int main(void)
{
    static const double hz[] = { 10, 20, 30, 50, 90, 100, 200, 450, 800 };
    for (unsigned i = 0; i < sizeof(hz) / sizeof(hz[0]); i++)
        printf("%g %f\n", hz[i], gain(hz[i]));
    return 0;
}
"""


class SemgFilterResponseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lines = host_c.run("semg_algorithm.c", HARNESS)
        cls.gain = {float(f): float(g) for f, g in (line.split() for line in lines)}

    def test_notch_removes_50_hz_only(self):
        self.assertLess(self.gain[50], 0.02)
        self.assertGreater(self.gain[90], 0.95)

    def test_passband_and_band_edges(self):
        for hz in (100, 200):
            self.assertAlmostEqual(self.gain[hz], 1.0, delta=0.05)
        for edge in (20, 450):
            self.assertAlmostEqual(self.gain[edge], 0.707, delta=0.03)
        self.assertGreater(self.gain[30], 0.85)

    def test_stopband(self):
        self.assertLess(self.gain[10], 0.3)
        self.assertLess(self.gain[800], 0.15)


if __name__ == "__main__":
    unittest.main()
