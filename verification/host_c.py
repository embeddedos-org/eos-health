"""Compile a HEALTH-BAND Neuro algorithm source on the host and run a harness.

The algorithm files under firmware/health-band-neuro/algorithms include project
headers that are not in the repository, so no CMake target builds them. The
stand-ins below declare only the fields and functions those sources use. The
harness #includes the real source, so the code under test is the shipped code.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ALGORITHMS = (
    Path(__file__).resolve().parent.parent
    / "firmware" / "health-band-neuro" / "algorithms"
)

EDA_H = """
#pragma once
#include <stdint.h>
#include <stdbool.h>
typedef struct { float impedance_ohm; } eda_sample_t;
typedef enum { EDA_AROUSAL_CALM, EDA_AROUSAL_RELAXED,
               EDA_AROUSAL_ALERT, EDA_AROUSAL_STRESSED } eda_arousal_t;
typedef struct {
    float scl_uS, scr_uS;
    uint8_t scr_rate, stress_score;
    eda_arousal_t arousal;
} eos_eda_result_t;
"""

SEMG_H = """
#pragma once
#include <stdint.h>
#include <stdbool.h>
typedef struct {
    uint16_t rms_uv[8];
    uint8_t active[8];
    uint8_t fatigue_score;
    uint8_t tremor_4_6hz_pct, tremor_8_12hz_pct;
    uint8_t parkinson_tremor_flag, essential_tremor_flag;
    uint8_t nerve_conduction_ms;
} eos_semg_result_t;
"""

# semg_algorithm.c calls these before it defines them.
SEMG_PROTOTYPES = """
static void semg_compute_fatigue(void);
static void semg_compute_tremor(void);
static void semg_compute_nerve_conduction(const float *filtered);
"""

TENS_H = """
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
typedef enum { TENS_MODE_STOP, TENS_MODE_BURST, TENS_MODE_ACUPUNCTURE,
               TENS_MODE_CONVENTIONAL, TENS_MODE_MODULATION } tens_mode_t;
typedef struct {
    tens_mode_t mode;
    uint16_t frequency_hz;
    uint8_t intensity_ma;
    uint16_t duration_s;
} tens_command_t;
uint32_t band_sensors_measure_electrode_impedance(void);
void band_sensors_tens_set_polarity(bool polarity);
void band_sensors_tens_set_current(uint16_t dac);
void band_sensors_tens_enable(bool on);
"""

# A simulated clock in microseconds: sleeping and busy-waiting both advance it,
# and the longest stretch without a sleep is recorded.
ZEPHYR_KERNEL_H = """
#pragma once
#include <stdint.h>
#include <stdbool.h>
static int64_t sim_now_us, sim_busy_us, sim_awake_us, sim_longest_awake_us;
static void k_busy_wait(uint32_t us)
{
    sim_now_us += us; sim_busy_us += us; sim_awake_us += us;
    if (sim_awake_us > sim_longest_awake_us) sim_longest_awake_us = sim_awake_us;
}
#define K_USEC(us) ((int64_t)(us))
#define K_MSEC(ms) ((int64_t)(ms) * 1000)
#define K_NO_WAIT  ((int64_t)0)
static void k_sleep(int64_t us) { sim_now_us += us; sim_awake_us = 0; }
static int64_t k_uptime_get(void) { return sim_now_us / 1000; }
#define K_MSGQ_DEFINE(name, size, max, align) static int name
static int k_msgq_get(int *q, void *out, int64_t wait)
{ (void)q; (void)out; (void)wait; return -1; }
"""

ZEPHYR_LOG_H = """
#pragma once
#define LOG_LEVEL_INF 3
#define LOG_MODULE_REGISTER(...)
#define LOG_INF(...) ((void)0)
#define LOG_WRN(...) ((void)0)
#define LOG_ERR(...) ((void)0)
"""


def run(source, harness, semg_prototypes=True):
    """Build `harness` around algorithms/<source>; return its stdout lines."""
    cc = shutil.which("cc") or shutil.which("gcc")
    if cc is None:
        raise unittest.SkipTest("no host C compiler")
    headers = {
        "eda_algorithm.h": EDA_H,
        "semg_algorithm.h": SEMG_H + (SEMG_PROTOTYPES if semg_prototypes else ""),
        "tens_controller.h": TENS_H,
        "zephyr/kernel.h": ZEPHYR_KERNEL_H,
        "zephyr/drivers/pwm.h": "",
        "zephyr/logging/log.h": ZEPHYR_LOG_H,
    }
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, text in headers.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        main_c = root / "main.c"
        main_c.write_text(
            "#define _GNU_SOURCE\n#include <stdio.h>\n#include <math.h>\n"
            f'#include "{ALGORITHMS / source}"\n{harness}',
            encoding="utf-8",
        )
        exe = root / "harness"
        build = subprocess.run(
            [cc, "-std=gnu11", "-O2", f"-I{root}", str(main_c), "-o", str(exe), "-lm"],
            capture_output=True, text=True, timeout=60,
        )
        if build.returncode != 0:
            raise AssertionError(f"{source} does not compile:\n{build.stderr}")
        result = subprocess.run(
            [str(exe)], capture_output=True, text=True, timeout=60, check=True
        )
    return result.stdout.split("\n")[:-1]
