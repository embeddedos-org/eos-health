#!/usr/bin/env python3
"""A TENS session must let lower-priority threads run between pulses."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
static int pulses, on_state; static int64_t charge_nC;   /* signed, per phase */
static bool pol; static float ma; static int64_t on_at;
uint32_t band_sensors_measure_electrode_impedance(void) { return 1000; }
void band_sensors_tens_set_polarity(bool p) { pol = p; }
void band_sensors_tens_set_current(uint16_t dac) { ma = dac * 80.0f / 4095.0f; }
void band_sensors_tens_enable(bool on)
{
    if (on && !on_state) { pulses++; on_at = sim_now_us; }
    if (!on && on_state)
        charge_nC += (pol ? 1 : -1) * lroundf(ma * (float)(sim_now_us - on_at));
    on_state = on;
}

int main(void)
{
    tens_controller_init();
    tens_command_t cmd = { TENS_MODE_CONVENTIONAL, 100, 20, 90 };
    tens_run_session(&cmd);
    printf("%lld %d\n", (long long)sim_longest_awake_us, pulses);
    return 0;
}
"""


class TensYieldsCpuTest(unittest.TestCase):
    def test_no_long_stretch_without_a_sleep(self):
        longest_us, pulses = host_c.run("tens_controller.c", HARNESS)[0].split()
        # One phase is a 200 us pulse plus a 10 us gap.
        self.assertLess(int(longest_us), 1000)
        # 90 s at 100 Hz, two phases each: the pulse rate is unchanged.
        self.assertAlmostEqual(int(pulses), 18000, delta=100)


if __name__ == "__main__":
    unittest.main()
