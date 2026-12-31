#!/usr/bin/env python3
"""The sEMG RMS envelope must return to rest after a large motion artifact."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
/* ADC counts for a value in uV (the inverse of the driver's conversion). */
static int32_t counts(double uv) { return (int32_t)lround(uv * 8388607.0 / 4500000.0); }

int main(void)
{
    /* 1 s of full-scale artifact at a different frequency on each channel,
     * then 4 s of no signal. */
    semg_algorithm_init();
    for (int i = 0; i < 5 * SEMG_FS; i++) {
        int32_t raw[SEMG_CHANNELS];
        for (int ch = 0; ch < SEMG_CHANNELS; ch++) {
            double hz = 110.0 + 23.0 * ch;
            raw[ch] = i < SEMG_FS
                ? counts(4000000.0 * sin(2.0 * M_PI * hz * i / SEMG_FS)) : 0;
        }
        semg_process_sample(raw);
    }
    for (int ch = 0; ch < SEMG_CHANNELS; ch++)
        printf("%u\n", semg_get_result()->rms_uv[ch]);
    return 0;
}
"""


class SemgRmsDriftTest(unittest.TestCase):
    def test_rms_returns_to_zero_after_an_artifact(self):
        rms = [int(v) for v in host_c.run("semg_algorithm.c", HARNESS)]
        self.assertEqual(rms, [0] * 8)


if __name__ == "__main__":
    unittest.main()
