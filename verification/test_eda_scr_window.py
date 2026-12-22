#!/usr/bin/env python3
"""A skin conductance response across the ring-buffer seam is one response."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
/* 10 min of 5 uS, then one 2 s response of +1 uS starting `offset` samples
 * after a ring-buffer wrap, then 20 s of baseline. */
static int rate_with_response_at(int offset)
{
    eda_algorithm_init();
    int start = 10 * EDA_SCR_WINDOW + offset;
    for (int i = 0; i < start + 176; i++) {
        float uS = (i >= start && i < start + 16) ? 6.0f : 5.0f;
        eda_sample_t s = { 1000000.0f / uS };
        eda_process_sample(&s);
    }
    return eda_get_result()->scr_rate;
}

int main(void)
{
    printf("%d %d\n", rate_with_response_at(100), rate_with_response_at(-8));
    return 0;
}
"""


class EdaScrWindowTest(unittest.TestCase):
    def test_response_across_the_seam_counts_once(self):
        middle, seam = host_c.run("eda_algorithm.c", HARNESS)[0].split()
        self.assertEqual(int(middle), 1)
        self.assertEqual(int(seam), 1)


if __name__ == "__main__":
    unittest.main()
