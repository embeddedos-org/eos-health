#!/usr/bin/env python3
"""One zero-impedance reading must not disable EDA until reboot."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
int main(void)
{
    eda_algorithm_init();
    eda_sample_t good = { 200000.0f }, bad = { 0.0f };     /* 5 uS, short */
    for (int i = 0; i < 960; i++) eda_process_sample(&good);
    eda_process_sample(&bad);
    for (int i = 0; i < 960; i++) eda_process_sample(&good);
    printf("%f\n", eda_get_result()->scl_uS);
    return 0;
}
"""


class EdaZeroImpedanceTest(unittest.TestCase):
    def test_scl_recovers_after_a_zero_reading(self):
        scl = float(host_c.run("eda_algorithm.c", HARNESS)[0])
        self.assertAlmostEqual(scl, 5.0, places=2)


if __name__ == "__main__":
    unittest.main()
