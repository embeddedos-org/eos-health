#!/usr/bin/env python3
"""The TENS intensity ramps must be charge balanced like the main waveform."""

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
    tens_command_t cmd = { TENS_MODE_CONVENTIONAL, 100, 80, 1 };
    tens_run_session(&cmd);
    printf("%lld\n", (long long)charge_nC);
    return 0;
}
"""


class TensRampChargeTest(unittest.TestCase):
    def test_session_delivers_no_net_charge(self):
        net_nC = int(host_c.run("tens_controller.c", HARNESS)[0])
        self.assertEqual(net_nC, 0)


if __name__ == "__main__":
    unittest.main()
