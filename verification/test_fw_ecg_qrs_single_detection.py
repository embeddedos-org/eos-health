"""ECG QRS detector: one detection per beat, at physiological amplitudes (#162)."""

import unittest

import fw_host

PROGRAM = r"""
#include <stdio.h>
#include "health-algorithms/ecg/ecg_algorithm.c"

/* Triangular QRS (40 samples, 78 ms) and a T wave at 25% of its height. */
static void run(const char *name, double peak_uv, double bpm)
{
    double period = ECG_FS * 60.0 / bpm;
    ecg_algorithm_init();
    for (int i = 0; i < ECG_FS * 30; i++) {
        double t = fmod(i, period), x = 0.0;
        if (t < 40) x = peak_uv * (1.0 - fabs(t - 20.0) / 20.0);
        x += 0.25 * peak_uv * exp(-(t - 130.0) * (t - 130.0) / 1250.0);
        ecg_process_sample((int16_t)x);
    }
    printf("%s_hr=%d\n%s_afib=%d\n", name, ecg_get_result()->heart_rate,
           name, ecg_get_result()->afib_flag);
}

int main(void)
{
    run("1mV_75", 1000, 75);
    run("1mV_45", 1000, 45);
    run("1mV_150", 1000, 150);
    run("32mV_75", 32000, 75);
    return 0;
}
"""


class EcgQrsDetectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def check(self, name, bpm):
        self.assertAlmostEqual(self.got[name + "_hr"], bpm, delta=1)
        self.assertEqual(self.got[name + "_afib"], 0)

    def test_1mv_ecg_is_detected(self):
        self.check("1mV_75", 75)

    def test_slow_and_fast_rates(self):
        self.check("1mV_45", 45)
        self.check("1mV_150", 150)

    def test_large_qrs_is_not_counted_twice(self):
        self.check("32mV_75", 75)


if __name__ == "__main__":
    unittest.main()
