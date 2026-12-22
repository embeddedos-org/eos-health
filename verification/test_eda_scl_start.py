#!/usr/bin/env python3
"""EDA tonic level must start at the measured conductance, not at 0."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
int main(void)
{
    eda_algorithm_init();
    eda_sample_t s = { 200000.0f };          /* a constant 5 uS */
    for (int i = 0; i < 80; i++) eda_process_sample(&s);   /* 10 s */
    const eos_eda_result_t *r = eda_get_result();
    printf("%f %f %u\n", r->scl_uS, r->scr_uS, r->scr_rate);
    return 0;
}
"""


class EdaSclStartTest(unittest.TestCase):
    def test_constant_conductance_is_all_tonic(self):
        scl, scr, rate = host_c.run("eda_algorithm.c", HARNESS)[0].split()
        self.assertAlmostEqual(float(scl), 5.0, places=3)
        self.assertAlmostEqual(float(scr), 0.0, places=3)
        self.assertEqual(int(rate), 0)


if __name__ == "__main__":
    unittest.main()
