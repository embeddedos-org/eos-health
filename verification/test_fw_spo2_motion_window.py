"""SpO2 confidence drops for motion anywhere in the 4 s window."""

import unittest

import fw_host

# spo2_algorithm.h is not in the repository.
HEADERS = {"spo2_algorithm.h": r"""
#pragma once
#include <stdint.h>
#define MIN(a, b) ((a) < (b) ? (a) : (b))
typedef struct { uint8_t spo2, confidence, perfusion_index; } eos_spo2_result_t;
static void spo2_compute(void);
"""}

PROGRAM = r"""
#include <stdio.h>
#include "health-algorithms/spo2/spo2_algorithm.c"

static void window(const char *name, int from, int to)
{
    static int n;
    for (int i = 0; i < SPO2_WINDOW_SAMP; i++, n++) {
        double s = sin(2 * M_PI * 1.2 * n / SPO2_FS);
        spo2_process_sample((uint32_t)(100000 + 4000 * s), (uint32_t)(100000 + 8000 * s),
                            i >= from && i < to ? 2.0f : 0.0f);
    }
    printf("%s=%d\n", name, spo2_get_result()->confidence);
}

int main(void)
{
    spo2_algorithm_init();
    window("settle", 0, 0);
    window("still", 0, 0);
    window("moving", 0, SPO2_WINDOW_SAMP - 1);
    window("spike_at_end", SPO2_WINDOW_SAMP - 1, SPO2_WINDOW_SAMP);
    window("still_again", 0, 0);
    return 0;
}
"""


class Spo2MotionWindowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM, headers=HEADERS))

    def test_motion_before_the_last_sample_is_penalised(self):
        self.assertEqual(self.got["moving"], self.got["still"] // 2)

    def test_motion_on_the_last_sample_is_penalised(self):
        self.assertEqual(self.got["spike_at_end"], self.got["still"] // 2)

    def test_penalty_does_not_carry_over(self):
        self.assertEqual(self.got["still_again"], self.got["still"])


if __name__ == "__main__":
    unittest.main()
