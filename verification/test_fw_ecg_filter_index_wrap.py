"""ECG low-pass filter: the delay line stays in order when its index wraps."""

import unittest

import fw_host

PROGRAM = r"""
#include <stdio.h>
#include "health-algorithms/ecg/ecg_algorithm.c"

int main(void)
{
    /* Feed a 10 Hz sine and compare the filter output, which is the newest
     * entry of the derivative delay line, with the same FIR computed over a
     * plain history of the high-pass output. */
    static double hist[2000];
    double worst = 0.0;
    ecg_algorithm_init();
    for (int n = 0; n < 2000; n++) {
        ecg_process_sample((int16_t)(1000.0 * sin(2.0 * M_PI * 10.0 * n / ECG_FS)));
        hist[n] = ecg.hp_prev_out;
        double want = 0.0;
        for (int i = 0; i < ECG_LP_TAPS && i <= n; i++) want += lp_coeffs[i] * hist[n - i];
        double got = ecg.deriv_buf[(uint8_t)(ecg.deriv_idx - 1) % ECG_DERIV_TAPS];
        if (fabs(got - want) > worst) worst = fabs(got - want);
    }
    printf("worst_mv=%f\n", worst);
    return 0;
}
"""


class EcgFilterIndexTest(unittest.TestCase):
    def test_output_matches_direct_fir_over_2000_samples(self):
        got = fw_host.values(fw_host.run_c(PROGRAM))
        self.assertLess(got["worst_mv"], 1e-4)


if __name__ == "__main__":
    unittest.main()
