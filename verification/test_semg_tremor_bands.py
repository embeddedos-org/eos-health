#!/usr/bin/env python3
"""sEMG tremor flags must follow the tremor frequency, not muscle contraction."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
/* ADC counts for a value in uV (the inverse of the driver's conversion). */
static int32_t counts(double uv) { return (int32_t)lround(uv * 8388607.0 / 4500000.0); }

/* 2 s at rest, then a 200 Hz contraction whose amplitude is modulated at
 * mod_hz (0 = steady). Prints the bands and flags every 500 ms after onset. */
static void contraction(const char *name, double mod_hz)
{
    semg_algorithm_init();
    for (int i = 0; i < 8 * SEMG_FS; i++) {
        double t = (double)i / SEMG_FS, amp = 0.0;
        if (t >= 2.0) amp = 1000.0 * (1.0 + (mod_hz > 0 ? sin(2 * M_PI * mod_hz * t) : 0.0));
        int32_t raw[SEMG_CHANNELS];
        for (int ch = 0; ch < SEMG_CHANNELS; ch++)
            raw[ch] = counts(amp * sin(2.0 * M_PI * 200.0 * t));
        semg_process_sample(raw);
        if (i >= 2 * SEMG_FS && (i + 1) % (SEMG_FS / 2) == 0) {
            const eos_semg_result_t *r = semg_get_result();
            printf("%s %u %u %u %u\n", name, r->tremor_4_6hz_pct, r->tremor_8_12hz_pct,
                   r->parkinson_tremor_flag, r->essential_tremor_flag);
        }
    }
}

int main(void)
{
    contraction("steady", 0);
    contraction("5hz", 5);
    contraction("10hz", 10);
    contraction("1hz", 1);
    return 0;
}
"""


class SemgTremorBandsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.windows = {}
        for line in host_c.run("semg_algorithm.c", HARNESS):
            name, *values = line.split()
            cls.windows.setdefault(name, []).append(tuple(map(int, values)))

    def test_contraction_without_tremor_raises_no_flag(self):
        for name in ("steady", "1hz"):
            flags = [w[2:] for w in self.windows[name]]
            self.assertEqual(flags, [(0, 0)] * len(flags), name)

    def test_each_band_is_flagged_once_settled(self):
        self.assertEqual({w[2:] for w in self.windows["5hz"][2:]}, {(1, 0)})
        self.assertEqual({w[2:] for w in self.windows["10hz"][2:]}, {(0, 1)})


if __name__ == "__main__":
    unittest.main()
