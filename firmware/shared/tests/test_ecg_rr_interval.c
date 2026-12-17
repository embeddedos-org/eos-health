/*
 * Regression test for the ECG RR interval narrowing in
 * firmware/shared/health-algorithms/ecg/ecg_algorithm.c.
 *
 * The RR interval was cast to uint16_t milliseconds before its 200-2000 ms
 * range check, so it wrapped every 65.536 s. A lead-off gap of
 * 65.536 s + 0.5 s between two QRS complexes was stored as a 500-ish ms beat.
 *
 * This includes the source rather than going through ecg_get_result(). The
 * public heart rate and HRV cannot isolate this defect: the detector
 * separately re-triggers about 201 ms after each QRS on this input, so they
 * move for reasons unrelated to the RR narrowing. The test instead stops on
 * the first QRS after the gap and checks whether that one detection stored
 * an RR interval.
 */
#include <stdio.h>
#include <stdlib.h>
#include "ecg_algorithm.c"

#define BEAT_SAMPLES 410

/* One synthetic QRS: a 10-sample triangle peaking at 16 mV, then baseline. */
static void beat(void)
{
    for (int i = 0; i < BEAT_SAMPLES; i++) {
        int16_t v = 0;
        if (i < 5)       v = (int16_t)(i * 3200);
        else if (i < 10) v = (int16_t)((10 - i) * 3200);
        ecg_process_sample(v);
    }
}

int main(void)
{
    ecg_algorithm_init();
    for (int b = 0; b < 3; b++) beat();

    if (ecg.rr_count == 0) {
        printf("FAIL setup: no RR interval stored from regular beats\n");
        return EXIT_FAILURE;
    }

    /* Lead off: flat line, so the next R peak lands 65.536 s + 0.5 s after
     * the last QRS. As uint16_t milliseconds that is 524 ms. */
    uint32_t last_qrs = ecg.last_qrs_sample;
    while (ecg.sample_count - last_qrs < 33812 - 1) ecg_process_sample(0);

    uint8_t count_before = ecg.rr_count;
    uint8_t idx_before   = ecg.rr_idx;

    /* Contact restored: feed the next beat sample by sample and stop on its
     * QRS detection, before any later detection can add its own interval. */
    int detected = 0;
    for (int i = 0; i < BEAT_SAMPLES && !detected; i++) {
        int16_t v = 0;
        if (i < 5)       v = (int16_t)(i * 3200);
        else if (i < 10) v = (int16_t)((10 - i) * 3200);
        ecg_process_sample(v);
        detected = (ecg.last_qrs_sample != last_qrs);
    }
    if (!detected) {
        printf("FAIL setup: the beat after the gap was not detected\n");
        return EXIT_FAILURE;
    }

    uint32_t gap_samples = ecg.last_qrs_sample - last_qrs;
    printf("gap between QRS complexes: %u samples (%.3f s)\n",
           gap_samples, gap_samples / (double)ECG_FS);

    if (ecg.rr_count != count_before || ecg.rr_idx != idx_before) {
        printf("FAIL a %.3f s gap was stored as an RR interval of %u ms\n",
               gap_samples / (double)ECG_FS,
               ecg.rr_buf[idx_before % RR_BUFFER_SIZE]);
        return EXIT_FAILURE;
    }
    printf("PASS a %.3f s gap was rejected by the 200-2000 ms range check\n",
           gap_samples / (double)ECG_FS);
    return EXIT_SUCCESS;
}
