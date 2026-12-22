"""Glucose: the first readings of a patch reflect the measurement."""

import unittest

import fw_host

# glucose_algorithm.h is not in the repository. Field widths follow the casts
# in glucose_algorithm.c.
HEADERS = {"glucose_algorithm.h": r"""
#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef struct { float glucose_sensitivity, lactate_sensitivity, cortisol_sensitivity,
                 sodium_e0, potassium_e0; } glucose_cal_t;
typedef struct { float glucose_nA, lactate_nA, cortisol_nA, sodium_mv, potassium_mv, ph_mv,
                 skin_temp_c, ref_voltages[3]; bool has_cortisol; } glucose_raw_t;
enum { GLUCOSE_TREND_STABLE, GLUCOSE_TREND_RISING, GLUCOSE_TREND_FALLING };
enum { GLUCOSE_ALERT_NONE, GLUCOSE_ALERT_LOW, GLUCOSE_ALERT_HIGH, GLUCOSE_ALERT_CRITICAL };
typedef struct { uint16_t glucose_mgdl, lactate_mmol, cortisol_nmol;
                 uint8_t sodium_meql, potassium_meql, ph_x10, confidence, trend, alert;
                 bool warmed_up; } eos_glucose_result_t;
"""}

PROGRAM = r"""
#include <stdio.h>
#include "health-algorithms/glucose/glucose_algorithm.c"

static void run(const char *name, float mgdl)
{
    glucose_raw_t raw = { .glucose_nA = mgdl * 12.5f, .lactate_nA = 45.0f, .skin_temp_c = 37.0f,
                          .ref_voltages = {0.197f, 0.197f, 0.197f} };
    int alerts = 0;
    glucose_algorithm_init(NULL);
    for (int i = 0; i < 6; i++) {
        glucose_process_reading(&raw);
        const eos_glucose_result_t *r = glucose_get_result();
        if (i == 0) printf("%s_first=%d\n%s_trend=%d\n%s_lactate=%d\n", name, r->glucose_mgdl,
                           name, r->trend, name, r->lactate_mmol);
        alerts += (r->alert == GLUCOSE_ALERT_LOW);
    }
    printf("%s_low_alerts=%d\n", name, alerts);
}

int main(void)
{
    run("normal", 100.0f);
    run("low", 55.0f);
    return 0;
}
"""


class GlucoseFirstReadingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM, headers=HEADERS))

    def test_normal_glucose_raises_no_low_alert(self):
        self.assertEqual(self.got["normal_low_alerts"], 0)
        self.assertAlmostEqual(self.got["normal_first"], 1000, delta=5)
        self.assertEqual(self.got["normal_trend"], 0)

    def test_first_lactate_value(self):
        self.assertAlmostEqual(self.got["normal_lactate"], 100, delta=1)

    def test_low_glucose_still_alerts(self):
        self.assertEqual(self.got["low_low_alerts"], 6)


if __name__ == "__main__":
    unittest.main()
