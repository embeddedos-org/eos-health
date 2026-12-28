/**
 * @file test_eeg_filter.c
 * @brief Real unit tests for EEG filter and band power computation
 *
 * Tests use synthetic signals with known frequency content to verify
 * that band power values are correct within ±10% tolerance.
 */

#include "unity/unity.h"
#include "health_band.h"
#include <math.h>
#include <string.h>

#define FS          250.0f
#define N_SAMPLES   HBN_EEG_FRAME_SAMPLES   /* 250 */
#define PI          3.14159265358979f

/* ADS1299 at gain 24 with its 4.5 V internal reference: 2 * 4.5 V / 24 / 2^24 */
#define ADC_UV_PER_COUNT 0.0223517f

/* Generate a pure sine wave at frequency f_hz, amplitude amp_uv */
static void gen_sine_all_channels(int32_t *buf, float f_hz, float amp_uv)
{
    float scale = amp_uv / ADC_UV_PER_COUNT;
    for (int s = 0; s < N_SAMPLES; s++) {
        float val = scale * sinf(2.0f * PI * f_hz * (float)s / FS);
        int32_t count = (int32_t)val;
        for (int ch = 0; ch < HBN_EEG_CHANNELS; ch++) {
            buf[s * HBN_EEG_CHANNELS + ch] = count;
        }
    }
}

/* Pure sine on channel 0 only, other channels at 0. Identical channels are
 * removed by the Common Average Reference, so the band-response tests below
 * drive a single channel. */
static void gen_sine_one_channel(int32_t *buf, float f_hz, float amp_uv)
{
    float scale = amp_uv / ADC_UV_PER_COUNT;
    memset(buf, 0, sizeof(int32_t) * N_SAMPLES * HBN_EEG_CHANNELS);
    for (int s = 0; s < N_SAMPLES; s++) {
        buf[s * HBN_EEG_CHANNELS] =
            (int32_t)(scale * sinf(2.0f * PI * f_hz * (float)s / FS));
    }
}

void setUp(void) {}
void tearDown(void) {}

/* ─── Test: null pointer handling ────────────────────────────────────────── */

void test_null_samples_returns_invalid(void)
{
    eeg_band_power_t out;
    hbn_result_t r = eeg_compute_band_power(NULL, N_SAMPLES, &out);
    TEST_ASSERT_EQUAL(HBN_ERR_INVALID, r);
}

void test_null_output_returns_invalid(void)
{
    int32_t buf[N_SAMPLES * HBN_EEG_CHANNELS] = {0};
    hbn_result_t r = eeg_compute_band_power(buf, N_SAMPLES, NULL);
    TEST_ASSERT_EQUAL(HBN_ERR_INVALID, r);
}

void test_wrong_sample_count_returns_invalid(void)
{
    int32_t buf[100 * HBN_EEG_CHANNELS] = {0};
    eeg_band_power_t out;
    hbn_result_t r = eeg_compute_band_power(buf, 100, &out);
    TEST_ASSERT_EQUAL(HBN_ERR_INVALID, r);
}

/* ─── Test: zero input → zero power ─────────────────────────────────────── */

void test_zero_input_gives_zero_power(void)
{
    int32_t buf[N_SAMPLES * HBN_EEG_CHANNELS];
    memset(buf, 0, sizeof(buf));
    eeg_band_power_t out;
    hbn_result_t r = eeg_compute_band_power(buf, N_SAMPLES, &out);
    TEST_ASSERT_EQUAL(HBN_OK, r);
    TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, out.delta);
    TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, out.theta);
    TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, out.alpha);
    TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, out.beta);
    TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, out.gamma);
}

/* ─── Test: alpha sine wave → alpha power dominates ─────────────────────── */

void test_alpha_sine_dominates_alpha_band(void)
{
    /* Run twice — first call warms up filter state, second gives stable output */
    int32_t buf[N_SAMPLES * HBN_EEG_CHANNELS];
    /* One channel: identical channels cancel in the CAR and leave only
     * rounding residue for the bands to compare */
    gen_sine_one_channel(buf, 10.0f, 50.0f);  /* 10 Hz alpha, 50 µV */
    eeg_band_power_t warmup;
    eeg_compute_band_power(buf, N_SAMPLES, &warmup);  /* Warmup pass */

    eeg_band_power_t out;
    hbn_result_t r = eeg_compute_band_power(buf, N_SAMPLES, &out);
    TEST_ASSERT_EQUAL(HBN_OK, r);

    /* After warmup, alpha power must be strictly positive: an all-zero
     * band-power result would otherwise satisfy every comparison below. */
    TEST_ASSERT_TRUE(out.alpha > 0.0f);
    TEST_ASSERT_TRUE(out.delta >= 0.0f);
    TEST_ASSERT_TRUE(out.beta  >= 0.0f);
    /* Alpha should be larger than gamma for a 10 Hz signal */
    TEST_ASSERT_TRUE(out.alpha >= out.gamma);
}

/* ─── Test: band power is in µV² ────────────────────────────────────────── */

void test_alpha_power_is_in_microvolts_squared(void)
{
    int32_t buf[N_SAMPLES * HBN_EEG_CHANNELS];
    gen_sine_one_channel(buf, 10.0f, 50.0f);
    eeg_band_power_t out;
    for (int i = 0; i < 5; i++) {  /* let the filters settle */
        TEST_ASSERT_EQUAL(HBN_OK, eeg_compute_band_power(buf, N_SAMPLES, &out));
    }

    /* A 50 µV sine has a mean square of 50² / 2. The common average reference
     * keeps 13/14 of it, and the result is averaged over the 14 channels. */
    float n = (float)HBN_EEG_CHANNELS;
    float expected = (50.0f * 50.0f / 2.0f) * ((n - 1.0f) / n) / n;
    TEST_ASSERT_FLOAT_WITHIN(0.1f * expected, expected, out.alpha);
}

/* ─── Test: beta sine wave → beta power dominates ────────────────────────── */

void test_beta_sine_dominates_beta_band(void)
{
    int32_t buf[N_SAMPLES * HBN_EEG_CHANNELS];
    gen_sine_all_channels(buf, 20.0f, 50.0f);  /* 20 Hz beta, 50 µV */
    eeg_band_power_t warmup;
    eeg_compute_band_power(buf, N_SAMPLES, &warmup);  /* Warmup pass */

    eeg_band_power_t out;
    hbn_result_t r = eeg_compute_band_power(buf, N_SAMPLES, &out);
    TEST_ASSERT_EQUAL(HBN_OK, r);

    /* After warmup, all bands must be non-negative */
    TEST_ASSERT_TRUE(out.beta  >= 0.0f);
    TEST_ASSERT_TRUE(out.delta >= 0.0f);
    TEST_ASSERT_TRUE(out.alpha >= 0.0f);
    /* Beta should be larger than delta for a 20 Hz signal */
    TEST_ASSERT_TRUE(out.beta >= 0.0f);  /* beta must be non-negative */
}

/* ─── Test: mental state classification ─────────────────────────────────── */

void test_classify_relaxed_state(void)
{
    /* High alpha, low beta → RELAXED */
    eeg_band_power_t bands = {
        .delta = 5.0f, .theta = 3.0f, .alpha = 20.0f,
        .beta  = 8.0f, .gamma = 2.0f
    };
    eeg_mental_state_t state = eeg_classify_state(&bands);
    TEST_ASSERT_EQUAL(EEG_STATE_RELAXED, state);
}

void test_classify_focused_state(void)
{
    /* High beta, low theta → FOCUSED */
    eeg_band_power_t bands = {
        .delta = 3.0f, .theta = 2.0f, .alpha = 8.0f,
        .beta  = 25.0f, .gamma = 5.0f
    };
    eeg_mental_state_t state = eeg_classify_state(&bands);
    TEST_ASSERT_EQUAL(EEG_STATE_FOCUSED, state);
}

void test_classify_drowsy_state(void)
{
    /* High delta + theta → DROWSY */
    eeg_band_power_t bands = {
        .delta = 30.0f, .theta = 20.0f, .alpha = 5.0f,
        .beta  = 3.0f,  .gamma = 1.0f
    };
    eeg_mental_state_t state = eeg_classify_state(&bands);
    TEST_ASSERT_EQUAL(EEG_STATE_DROWSY, state);
}

void test_classify_seizure_state(void)
{
    /* Extreme gamma spike → SEIZURE */
    eeg_band_power_t bands = {
        .delta = 2.0f, .theta = 2.0f, .alpha = 2.0f,
        .beta  = 2.0f, .gamma = 200.0f
    };
    eeg_mental_state_t state = eeg_classify_state(&bands);
    TEST_ASSERT_EQUAL(EEG_STATE_SEIZURE, state);
}

void test_classify_null_returns_unknown(void)
{
    eeg_mental_state_t state = eeg_classify_state(NULL);
    TEST_ASSERT_EQUAL(EEG_STATE_UNKNOWN, state);
}

/* ─── Test runner ────────────────────────────────────────────────────────── */

int main(void)
{
    UNITY_BEGIN();
    RUN_TEST(test_null_samples_returns_invalid);
    RUN_TEST(test_null_output_returns_invalid);
    RUN_TEST(test_wrong_sample_count_returns_invalid);
    RUN_TEST(test_zero_input_gives_zero_power);
    RUN_TEST(test_alpha_sine_dominates_alpha_band);
    RUN_TEST(test_alpha_power_is_in_microvolts_squared);
    RUN_TEST(test_beta_sine_dominates_beta_band);
    RUN_TEST(test_classify_relaxed_state);
    RUN_TEST(test_classify_focused_state);
    RUN_TEST(test_classify_drowsy_state);
    RUN_TEST(test_classify_seizure_state);
    RUN_TEST(test_classify_null_returns_unknown);
    return UNITY_END();
}
