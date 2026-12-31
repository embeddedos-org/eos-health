"""ECG results are cleared when beats stop arriving."""

import unittest

import fw_host

PROGRAM = r"""
#include <stdio.h>
#include "health-algorithms/ecg/ecg_algorithm.c"

static void beats(int seconds)
{
    for (int i = 0; i < seconds * ECG_FS; i++) {
        int t = i % 410;
        ecg_process_sample((int16_t)(t < 20 ? 3200 * (t < 10 ? t : 20 - t) : 0));
    }
}

static void flat(int seconds)
{
    for (int i = 0; i < seconds * ECG_FS; i++) ecg_process_sample(0);
}

static void show(const char *name)
{
    const eos_ecg_result_t *r = ecg_get_result();
    printf("%s_hr=%d\n%s_rmssd=%d\n%s_sdnn=%d\n%s_afib=%d\n", name, r->heart_rate,
           name, r->hrv_rmssd, name, r->hrv_sdnn, name, r->afib_flag);
}

int main(void)
{
    ecg_algorithm_init();
    beats(20);
    show("contact");
    flat(5);
    show("pause");
    flat(55);
    show("off");
    beats(20);
    show("again");
    return 0;
}
"""


class EcgStaleHeartRateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_reading_while_in_contact(self):
        self.assertGreater(self.got["contact_hr"], 0)

    def test_short_pause_keeps_the_reading(self):
        self.assertEqual(self.got["pause_hr"], self.got["contact_hr"])

    def test_no_reading_a_minute_after_the_last_beat(self):
        for field in ("hr", "rmssd", "sdnn", "afib"):
            self.assertEqual(self.got["off_" + field], 0, field)

    def test_reading_returns_with_contact(self):
        self.assertGreater(self.got["again_hr"], 0)


if __name__ == "__main__":
    unittest.main()
