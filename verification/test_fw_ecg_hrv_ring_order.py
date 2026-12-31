"""ECG HRV: successive differences follow time order in a wrapped RR ring."""

import unittest

import fw_host

PROGRAM = r"""
#include <stdio.h>
#include "health-algorithms/ecg/ecg_algorithm.c"

/* Store `beats` RR intervals falling by 10 ms each, as the detector does. */
static void run(int beats)
{
    ecg_algorithm_init();
    for (int i = 0; i < beats; i++) {
        ecg.rr_buf[ecg.rr_idx % RR_BUFFER_SIZE] = (uint16_t)(900 + 10 * ((beats - i) % 40));
        ecg.rr_idx++;
        if (ecg.rr_count < RR_BUFFER_SIZE) ecg.rr_count++;
    }
    ecg_compute_results();
    printf("rmssd_%d=%d\npnn50_%d=%d\n", beats, ecg.result.hrv_rmssd,
           beats, ecg.result.hrv_pnn50);
}

int main(void)
{
    run(10);
    run(16);
    run(23);
    run(265); /* rr_idx itself has wrapped */
    return 0;
}
"""


class EcgHrvRingOrderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_before_the_ring_wraps(self):
        for beats in (10, 16):
            self.assertEqual(self.got[f"rmssd_{beats}"], 10)
            self.assertEqual(self.got[f"pnn50_{beats}"], 0)

    def test_after_the_ring_wraps(self):
        for beats in (23, 265):
            self.assertEqual(self.got[f"rmssd_{beats}"], 10)
            self.assertEqual(self.got[f"pnn50_{beats}"], 0)


if __name__ == "__main__":
    unittest.main()
