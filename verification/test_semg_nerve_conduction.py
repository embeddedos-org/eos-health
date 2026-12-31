#!/usr/bin/env python3
"""Nerve conduction velocity from the ch0 to ch7 activation latency."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
/* ADC counts for a value in uV (the inverse of the driver's conversion). */
static int32_t counts(double uv) { return (int32_t)lround(uv * 8388607.0 / 4500000.0); }

/* A 1 mV, 100 Hz burst that reaches channel 7 20 mm / v after channel 0. */
static unsigned measure(double v_m_s)
{
    double delay_s = 0.020 / v_m_s;
    semg_algorithm_init();
    for (int i = 0; i < SEMG_FS; i++) {
        int32_t raw[SEMG_CHANNELS] = { 0 };
        for (int k = 0; k < 2; k++) {
            double t = (double)i / SEMG_FS - 0.5 - (k ? delay_s : 0.0);
            raw[k ? 7 : 0] = counts(1000.0 * exp(-t * t / (2 * 0.02 * 0.02)) *
                                    sin(2.0 * M_PI * 100.0 * t));
        }
        semg_process_sample(raw);
    }
    return semg_get_result()->nerve_conduction_ms;
}

int main(void)
{
    semg_algorithm_init();
    /* One call per statement: printf arguments have no fixed order. */
    printf("%u", semg_get_result()->nerve_conduction_ms);
    printf(" %u", measure(20.0));
    printf(" %u", measure(40.0));
    printf(" %u\n", measure(60.0));
    return 0;
}
"""


class SemgNerveConductionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idle, *cls.ncv = map(int, host_c.run("semg_algorithm.c", HARNESS)[0].split())

    def test_velocity_is_measured(self):
        for measured, true in zip(self.ncv, (20, 40, 60)):
            self.assertAlmostEqual(measured, true, delta=0.1 * true)

    def test_no_measurement_is_not_zero(self):
        self.assertEqual(self.idle, 0xFF)


if __name__ == "__main__":
    unittest.main()
