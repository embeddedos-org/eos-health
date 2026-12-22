"""HEALTH-LAB: a unit without a glucose slope gets a usable calibration."""

import os
import unittest

import fw_host

MAIN_C = os.path.join(fw_host.REPO, "firmware", "health-lab", "src", "main", "main.c")

# Headers main.c includes that are not in the repository, reduced to what the
# biosensor thread uses.
HEADERS = {
    "zephyr/bluetooth/bluetooth.h": "#pragma once\n#include <zephyr/bluetooth/conn.h>\n",
    "h/a/glucose_algorithm.h": r"""
#pragma once
typedef struct { float glucose_sensitivity, lactate_sensitivity, cortisol_sensitivity,
                 sodium_e0, potassium_e0; } glucose_cal_t;
typedef struct { int unused; } glucose_raw_t;
typedef struct { int alert; } eos_glucose_result_t;
#define GLUCOSE_ALERT_NONE 0
void glucose_algorithm_init(const glucose_cal_t *);
void glucose_process_reading(const glucose_raw_t *);
const eos_glucose_result_t *glucose_get_result(void);
""",
    "h/a/sensor_fusion.h": "#pragma once\nvoid sensor_fusion_init(void);\n",
    "h/a/lab_sensors.h": r"""
#pragma once
typedef struct { uint32_t red, ir; float accel_mag; } ppg_sample_t;
void lab_sensors_iontophoresis_start(int ua, int s);
void lab_sensors_iontophoresis_pulse(int ua, int s);
void lab_sensors_read_all(glucose_raw_t *, bool);
float lab_sensors_read_temp(void);
void lab_sensors_read_ppg(ppg_sample_t *);
uint32_t lab_sensors_get_activation_time(void);
void spo2_process_sample(uint32_t, uint32_t, float);
void spo2_algorithm_init(void);
""",
    "h/a/lab_ble_services.h": r"""
#pragma once
void lab_ble_notify_glucose(const eos_glucose_result_t *);
void lab_ble_notify_patch_expired(uint32_t);
void lab_ble_notify_patch_expiring(uint32_t);
void lab_ble_start_factory_mode(void);
void lab_ble_services_init(bool);
""",
}


def main_source():
    """main.c with its includes pointed at the repository or the stubs."""
    out = []
    with open(MAIN_C, encoding="utf-8") as f:
        for line in f:
            if line.startswith('#include "'):
                rel = line.split('"')[1].replace("../../shared/", "")
                name = rel if os.path.exists(os.path.join(fw_host.SHARED, rel)) \
                    else "h/a/" + os.path.basename(rel)
                line = f'#include "{name}"\n'
            out.append(line)
    # Only the biosensor thread is run; main() and the rest need a full build.
    text = "".join(out)
    return text[:text.index("/* ── PPG + temperature thread")]


PROGRAM = "#include <zephyr/kernel.h>\n#include <setjmp.h>\n" + main_source() + r"""
static prov_calibration_t cal;
const prov_calibration_t *provisioning_get_calibration(void) { return &cal; }
bool ble_is_connected(void) { return false; }
void crash_thread_kick(struct k_thread *t) { }
void lab_sensors_iontophoresis_start(int a, int s) { }
void lab_sensors_iontophoresis_pulse(int a, int s) { }
void lab_ble_notify_glucose(const eos_glucose_result_t *r) { }
void glucose_process_reading(const glucose_raw_t *r) { }
const eos_glucose_result_t *glucose_get_result(void) { return NULL; }
int data_buffer_write(sensor_type_t t, uint8_t f, const uint8_t *d, uint16_t n) { return 0; }
struct k_thread *k_current_get(void) { return NULL; }

static float used; /* -1: the algorithm's own defaults */
void glucose_algorithm_init(const glucose_cal_t *c) { used = c ? c->glucose_sensitivity : -1.0f; }
static jmp_buf done;
void lab_sensors_read_all(glucose_raw_t *r, bool ultra) { longjmp(done, 1); }

static float sensitivity(uint16_t slope)
{
    cal.glucose_slope = slope;
    if (!setjmp(done)) biosensor_thread_fn(NULL, NULL, NULL);
    return used;
}

int main(void)
{
    printf("base=%f\nultra=%f\n", sensitivity(0), sensitivity(1320));
    return 0;
}
"""
PROGRAM = PROGRAM.replace("static bool is_ultra", "struct k_thread *k_current_get(void);\nstatic bool is_ultra")


class LabGlucoseCalibrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM, headers=HEADERS))

    def test_unit_without_a_slope_uses_the_defaults(self):
        self.assertNotEqual(self.got["base"], 0, "sensitivity 0 divides by zero")
        self.assertEqual(self.got["base"], -1)

    def test_provisioned_slope_is_used(self):
        self.assertAlmostEqual(self.got["ultra"], 13.2, places=4)


if __name__ == "__main__":
    unittest.main()
