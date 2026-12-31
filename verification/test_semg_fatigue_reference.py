#!/usr/bin/env python3
"""sEMG fatigue must work when the band is put on after boot."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
/* ADC counts for a value in uV (the inverse of the driver's conversion). */
static int32_t counts(double uv) { return (int32_t)lround(uv * 8388607.0 / 4500000.0); }

static void run(double seconds, double hz0, double hz7, double uv)
{
    static int n;
    for (int i = 0; i < seconds * SEMG_FS; i++, n++) {
        int32_t raw[SEMG_CHANNELS];
        for (int ch = 0; ch < SEMG_CHANNELS; ch++)
            raw[ch] = counts(uv * sin(2.0 * M_PI * (ch == 0 ? hz0 : hz7) * n / SEMG_FS));
        semg_process_sample(raw);
    }
}

int main(void)
{
    semg_algorithm_init();
    run(1.0, 200.0, 200.0, 0.0);       /* booted off the arm: no signal */
    run(2.0, 200.0, 200.0, 1000.0);
    run(2.0, 25.0, 25.0, 1000.0);
    printf("%u\n", semg_get_result()->fatigue_score);
    return 0;
}
"""


class SemgFatigueReferenceTest(unittest.TestCase):
    def test_fatigue_is_reported_after_a_silent_first_window(self):
        self.assertGreater(int(host_c.run("semg_algorithm.c", HARNESS)[0]), 10)


if __name__ == "__main__":
    unittest.main()
