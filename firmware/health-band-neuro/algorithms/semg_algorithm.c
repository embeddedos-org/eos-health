/*
 * EoS Health — sEMG (Surface Electromyography) Algorithm
 * File: firmware/health-band-neuro/algorithms/semg_algorithm.c
 *
 * Processes 8-channel 24-bit sEMG from ADS1299 at 2000 Hz.
 *
 * Features:
 *   1. Bandpass filter (20–450 Hz) — removes motion artifacts + HF noise
 *   2. Notch filter (50/60 Hz) — removes power line interference
 *   3. RMS envelope (100ms window) — muscle activation level
 *   4. Muscle fatigue detection (median frequency shift)
 *   5. Gesture recognition (8-class, TFLite Micro model)
 *   6. Nerve conduction velocity estimation (multi-channel latency)
 *   7. Tremor detection (Parkinson's: 4–6 Hz, Essential: 8–12 Hz)
 *   8. Muscle co-activation ratio (agonist/antagonist balance)
 *
 * Clinical applications:
 *   - Neuromuscular disease monitoring (ALS, Parkinson's, MS)
 *   - Sports performance (muscle activation efficiency)
 *   - Rehabilitation progress tracking
 *   - Prosthetic limb control interface
 *
 * No competitor wearable offers multi-channel sEMG — this is unique to
 * HEALTH-BAND Neuro and is the core patent claim (EOS-2026-002).
 */

#include <math.h>
#include <string.h>
#include <zephyr/kernel.h>
#include "semg_algorithm.h"

#define SEMG_FS         2000    /* Sample rate Hz */
#define SEMG_CHANNELS   8
#define SEMG_ENV_DECIM  20              /* 2000 Hz → 100 Hz tremor envelope */
#define SEMG_ENV_WINDOW (SEMG_FS / SEMG_ENV_DECIM / 2)  /* 500 ms */
#define SEMG_BP_LOW     20.0f   /* Bandpass lower cutoff Hz */
#define SEMG_BP_HIGH    450.0f  /* Bandpass upper cutoff Hz */
#define SEMG_RMS_WINDOW (SEMG_FS / 10)  /* 100ms = 200 samples */
#define SEMG_MDF_WINDOW (SEMG_FS / 2)   /* 500ms for median frequency */
#define SEMG_FFT_SIZE   512

/* ── Bandpass filter coefficients (4th order Butterworth, 20–450 Hz @ 2kHz) */
/* Generated with scipy.signal.butter(4, [20/1000, 450/1000], btype='band') */
static const float bp_b[5] = { 0.1749f, 0.0f, -0.3498f, 0.0f, 0.1749f };
static const float bp_a[5] = { 1.0f, -1.8227f, 1.4365f, -0.5965f, 0.1070f };

/* ── Notch filter coefficients (50 Hz @ 2kHz) */
static const float notch_b[3] = { 0.9911f, -1.9021f, 0.9911f };
static const float notch_a[3] = { 1.0f, -1.9021f, 0.9822f };

/* ── Tremor bandpass coefficients (envelope at 100 Hz) ──────────
 * scipy.signal.butter(1, [lo, hi], btype='band', fs=100): b = {g, 0, -g} */
static const float tremor_4_6_b0 = 0.05919070f;
static const float tremor_4_6_a[2]  = { -1.79306383f, 0.88161859f };
static const float tremor_8_12_b0 = 0.11216024f;
static const float tremor_8_12_a[2] = { -1.44797260f, 0.77567951f };

typedef struct { float x[2], y[2]; } tremor_bp_t;

typedef struct {
    /* Per-channel filter states */
    float bp_x[SEMG_CHANNELS][5];
    float bp_y[SEMG_CHANNELS][5];
    float notch_x[SEMG_CHANNELS][3];
    float notch_y[SEMG_CHANNELS][3];

    /* RMS envelope buffers */
    float rms_buf[SEMG_CHANNELS][SEMG_RMS_WINDOW];
    float rms_sq_sum[SEMG_CHANNELS];
    uint16_t rms_idx;

    /* Median frequency tracking (for fatigue) */
    float mdf_buf[SEMG_CHANNELS][SEMG_MDF_WINDOW];
    uint16_t mdf_idx;
    float initial_mdf[SEMG_CHANNELS];  /* MDF at start of session */
    bool  mdf_initialized;

    /* Tremor detection */
    float env_acc[SEMG_CHANNELS];              /* Rectified sum, 10 ms */
    float env_buf[SEMG_CHANNELS][SEMG_ENV_WINDOW];
    tremor_bp_t tremor_4_6[SEMG_CHANNELS];     /* Parkinson's range */
    tremor_bp_t tremor_8_12[SEMG_CHANNELS];    /* Essential tremor range */
    float tremor_prev[3];                      /* Previous 500 ms: bands, total */

    /* Results */
    eos_semg_result_t result;
    uint32_t sample_count;
} semg_state_t;

static semg_state_t semg;

void semg_algorithm_init(void)
{
    memset(&semg, 0, sizeof(semg));
}

/* ── Apply 4th-order IIR bandpass ───────────────────────────── */
static float apply_bandpass(float x, float *xbuf, float *ybuf)
{
    xbuf[4] = xbuf[3]; xbuf[3] = xbuf[2]; xbuf[2] = xbuf[1]; xbuf[1] = xbuf[0];
    xbuf[0] = x;
    float y = bp_b[0]*xbuf[0] + bp_b[1]*xbuf[1] + bp_b[2]*xbuf[2]
             + bp_b[3]*xbuf[3] + bp_b[4]*xbuf[4]
             - bp_a[1]*ybuf[0] - bp_a[2]*ybuf[1]
             - bp_a[3]*ybuf[2] - bp_a[4]*ybuf[3];
    ybuf[3] = ybuf[2]; ybuf[2] = ybuf[1]; ybuf[1] = ybuf[0]; ybuf[0] = y;
    return y;
}

/* ── Apply 2nd-order IIR notch ──────────────────────────────── */
static float apply_notch(float x, float *xbuf, float *ybuf)
{
    xbuf[2] = xbuf[1]; xbuf[1] = xbuf[0]; xbuf[0] = x;
    float y = notch_b[0]*xbuf[0] + notch_b[1]*xbuf[1] + notch_b[2]*xbuf[2]
             - notch_a[1]*ybuf[0] - notch_a[2]*ybuf[1];
    ybuf[1] = ybuf[0]; ybuf[0] = y;
    return y;
}

/* ── Process 8-channel sEMG sample ─────────────────────────── */
void semg_process_sample(const int32_t *raw_samples)
{
    semg.sample_count++;
    float filtered[SEMG_CHANNELS];

    for (int ch = 0; ch < SEMG_CHANNELS; ch++) {
        /* Convert 24-bit ADC to µV (ADS1299: ±4.5V range, 24-bit) */
        float uv = (float)raw_samples[ch] * (4500000.0f / 8388607.0f);

        /* Bandpass filter */
        float bp = apply_bandpass(uv, semg.bp_x[ch], semg.bp_y[ch]);

        /* Notch filter */
        float notch = apply_notch(bp, semg.notch_x[ch], semg.notch_y[ch]);
        filtered[ch] = notch;

        /* ── RMS envelope ──────────────────────────────────────── */
        semg.rms_sq_sum[ch] -= semg.rms_buf[ch][semg.rms_idx % SEMG_RMS_WINDOW] *
                                semg.rms_buf[ch][semg.rms_idx % SEMG_RMS_WINDOW];
        semg.rms_buf[ch][semg.rms_idx % SEMG_RMS_WINDOW] = notch;
        semg.rms_sq_sum[ch] += notch * notch;

        float rms = sqrtf(semg.rms_sq_sum[ch] / SEMG_RMS_WINDOW);
        semg.result.rms_uv[ch] = (uint16_t)fminf(rms, 65535.0f);

        /* ── Muscle activation threshold (>50 µV RMS = active) ── */
        semg.result.active[ch] = (rms > 50.0f) ? 1 : 0;

        /* ── Median frequency buffer (for fatigue) ────────────── */
        semg.mdf_buf[ch][semg.mdf_idx % SEMG_MDF_WINDOW] = notch;

        /* ── Tremor envelope: 10 ms means of the rectified signal ─ */
        semg.env_acc[ch] += fabsf(notch);
        if (semg.sample_count % SEMG_ENV_DECIM == 0) {
            uint32_t slot = semg.sample_count / SEMG_ENV_DECIM - 1;
            semg.env_buf[ch][slot % SEMG_ENV_WINDOW] =
                semg.env_acc[ch] / SEMG_ENV_DECIM;
            semg.env_acc[ch] = 0.0f;
        }
    }
    semg.rms_idx++;
    semg.mdf_idx++;

    /* ── Compute results every 500ms ────────────────────────── */
    if (semg.sample_count % (SEMG_FS / 2) == 0) {
        semg_compute_fatigue();
        semg_compute_tremor();
        semg_compute_nerve_conduction(filtered);
    }
}

/* ── Muscle fatigue: median frequency shift ─────────────────── */
static void semg_compute_fatigue(void)
{
    /* Fatigue = decrease in median power frequency (MDF)
     * Healthy: MDF ~80–100 Hz
     * Fatigued: MDF drops to ~40–60 Hz
     * Fatigue score = 100 × (1 - MDF_current/MDF_initial)
     */
    for (int ch = 0; ch < SEMG_CHANNELS; ch++) {
        /* Simple power spectrum via Welch's method (approximated) */
        float power_low = 0.0f, power_high = 0.0f;
        float total_power = 0.0f;
        float freq_weighted_power = 0.0f;

        /* Approximate FFT with frequency band energy */
        /* Band 1: 20–100 Hz (low frequency) */
        /* Band 2: 100–450 Hz (high frequency) */
        /* MDF = frequency where cumulative power = 50% */
        for (int i = 0; i < SEMG_MDF_WINDOW; i++) {
            float s = semg.mdf_buf[ch][i];
            float sq = s * s;
            /* Simple approximation: low-pass filtered = low freq */
            static float lp_state[SEMG_CHANNELS] = {0};
            lp_state[ch] = 0.95f * lp_state[ch] + 0.05f * s;
            float high_freq = s - lp_state[ch];

            power_low  += lp_state[ch] * lp_state[ch];
            power_high += high_freq * high_freq;
            total_power += sq;
        }

        /* Approximate MDF */
        float mdf = 0.0f;
        if (total_power > 0.0f) {
            float low_fraction = power_low / total_power;
            /* MDF ≈ 20 + (450-20) × (1 - low_fraction) */
            mdf = 20.0f + 430.0f * (1.0f - low_fraction);
        }

        /* Initialize MDF reference on first computation */
        if (!semg.mdf_initialized && mdf > 30.0f) {
            semg.initial_mdf[ch] = mdf;
        }

        /* Fatigue score */
        if (semg.initial_mdf[ch] > 0.0f) {
            float fatigue = 100.0f * (1.0f - mdf / semg.initial_mdf[ch]);
            fatigue = fmaxf(0.0f, fminf(100.0f, fatigue));
            semg.result.fatigue_score = (uint8_t)fatigue;
        }
    }
    semg.mdf_initialized = true;
}

static float tremor_bandpass(tremor_bp_t *s, float x, float b0, const float a[2])
{
    float y = b0 * (x - s->x[1]) - a[0] * s->y[0] - a[1] * s->y[1];
    s->x[1] = s->x[0]; s->x[0] = x;
    s->y[1] = s->y[0]; s->y[0] = y;
    return y;
}

/* ── Tremor detection ───────────────────────────────────────── */
static void semg_compute_tremor(void)
{
    /* Compute power in Parkinson's (4–6 Hz) and Essential (8–12 Hz) bands
     * of the muscle activation envelope, as a share of its total power.
     * Tremor modulates the envelope; the raw sEMG has nothing below 20 Hz.
     * The envelope is sampled at 100 Hz: at the 2 Hz this function runs at,
     * neither band is observable and any steady contraction looked like tremor.
     */
    float power_4_6 = 0.0f, power_8_12 = 0.0f, total = 0.0f;

    for (int ch = 0; ch < SEMG_CHANNELS; ch++) {
        for (int i = 0; i < SEMG_ENV_WINDOW; i++) {
            float env = semg.env_buf[ch][i];
            float band_4_6  = tremor_bandpass(&semg.tremor_4_6[ch], env,
                                              tremor_4_6_b0, tremor_4_6_a);
            float band_8_12 = tremor_bandpass(&semg.tremor_8_12[ch], env,
                                              tremor_8_12_b0, tremor_8_12_a);

            power_4_6  += band_4_6  * band_4_6;
            power_8_12 += band_8_12 * band_8_12;
            total      += env * env;
        }
    }

    /* Report over 1 s, a whole number of 5 Hz and 10 Hz cycles: over 500 ms
     * the 4–6 Hz share swings with the phase of the tremor. */
    const float current[3] = { power_4_6, power_8_12, total };
    power_4_6  += semg.tremor_prev[0];
    power_8_12 += semg.tremor_prev[1];
    total      += semg.tremor_prev[2];
    memcpy(semg.tremor_prev, current, sizeof(current));

    if (total > 0.0f) {
        semg.result.tremor_4_6hz_pct  = (uint8_t)fminf(100.0f, power_4_6  / total * 100.0f);
        semg.result.tremor_8_12hz_pct = (uint8_t)fminf(100.0f, power_8_12 / total * 100.0f);
    }

    /* Tremor alert thresholds */
    semg.result.parkinson_tremor_flag = (semg.result.tremor_4_6hz_pct > 30) ? 1 : 0;
    semg.result.essential_tremor_flag = (semg.result.tremor_8_12hz_pct > 25) ? 1 : 0;
}

/* ── Nerve conduction velocity (multi-channel latency) ──────── */
static void semg_compute_nerve_conduction(const float *filtered)
{
    /* Estimate nerve conduction velocity from latency between
     * proximal (ch0) and distal (ch7) electrode activation.
     * NCV = electrode_distance_mm / latency_ms
     * Normal: 50–70 m/s; Neuropathy: <40 m/s
     */
    static float ch0_prev = 0.0f, ch7_prev = 0.0f;
    static uint32_t ch0_activation = 0, ch7_activation = 0;

    /* Detect activation onset (threshold crossing) */
    float threshold = 100.0f; /* µV */
    if (ch0_prev < threshold && filtered[0] >= threshold) {
        ch0_activation = semg.sample_count;
    }
    if (ch7_prev < threshold && filtered[7] >= threshold) {
        ch7_activation = semg.sample_count;
    }
    ch0_prev = filtered[0];
    ch7_prev = filtered[7];

    /* Compute NCV if both activations detected */
    if (ch0_activation > 0 && ch7_activation > ch0_activation) {
        uint32_t latency_samples = ch7_activation - ch0_activation;
        float latency_ms = (float)latency_samples * 1000.0f / SEMG_FS;
        /* Electrode spacing: 20mm between ch0 and ch7 */
        float ncv_ms = 20.0f / latency_ms; /* m/s */
        semg.result.nerve_conduction_ms = (uint8_t)fmaxf(0, fminf(100, ncv_ms));
        ch0_activation = 0;
        ch7_activation = 0;
    }
}

const eos_semg_result_t *semg_get_result(void) { return &semg.result; }
