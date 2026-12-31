"""ECG signal processing for HEALTH-BAND-Neuro."""
import math

class ECGProcessor:
    SAMPLE_RATE = 250  # Hz
    QRS_EDGE_FRACTION = 0.1  # of the R height: where the QRS starts and ends
    QRS_SEARCH_S = 0.12      # s, furthest onset/offset looked for from the R peak
    QRS_GAP_S = 0.012        # s, baseline crossing allowed inside one QRS

    def __init__(self):
        self._samples = []
        self._r_peaks = []
        self._r_peaks_threshold = None

    def add_samples(self, samples):
        if not all(isinstance(s, (int, float)) for s in samples):
            raise TypeError("Samples must be numeric")
        self._samples.extend(float(s) for s in samples)
        self._r_peaks = []  # invalidate cache
        self._r_peaks_threshold = None

    def get_stats(self):
        if not self._samples:
            return {"count": 0, "mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0}
        n = len(self._samples)
        mean = sum(self._samples) / n
        std = math.sqrt(sum((x - mean) ** 2 for x in self._samples) / n)
        return {"count": n, "mean": round(mean, 4), "std": round(std, 4),
                "min": round(min(self._samples), 4), "max": round(max(self._samples), 4)}

    def detect_r_peaks(self, threshold=0.3):
        # The cached peaks are only valid for the threshold they were found with.
        if self._r_peaks and self._r_peaks_threshold == threshold:
            return self._r_peaks
        peaks = []
        s = self._samples
        # Refractory period: 200ms minimum between peaks
        refractory = int(self.SAMPLE_RATE * 0.2)
        for i in range(1, len(s) - 1):
            if s[i] > threshold and s[i] >= s[i-1] and s[i] >= s[i+1]:
                if not peaks or (i - peaks[-1]) >= refractory:
                    peaks.append(i)
        self._r_peaks = peaks
        self._r_peaks_threshold = threshold
        return peaks

    def compute_heart_rate(self):
        peaks = self.detect_r_peaks()
        if len(peaks) < 2:
            return 0.0
        rr_intervals = [(peaks[i+1] - peaks[i]) / self.SAMPLE_RATE for i in range(len(peaks)-1)]
        mean_rr = sum(rr_intervals) / len(rr_intervals)
        return round(60.0 / mean_rr, 1) if mean_rr > 0 else 0.0

    def compute_rmssd(self):
        peaks = self.detect_r_peaks()
        if len(peaks) < 3:
            return 0.0
        rr = [(peaks[i+1] - peaks[i]) / self.SAMPLE_RATE * 1000 for i in range(len(peaks)-1)]
        diffs = [(rr[i+1] - rr[i]) ** 2 for i in range(len(rr)-1)]
        return round(math.sqrt(sum(diffs) / len(diffs)), 2) if diffs else 0.0

    def compute_qrs_duration(self):
        peaks = self.detect_r_peaks()
        if not peaks:
            return 0.0
        durations = [d for d in (self._qrs_width_ms(p) for p in peaks) if d is not None]
        return round(sum(durations) / len(durations), 1) if durations else 0.0

    def _qrs_width_ms(self, peak):
        """QRS onset-to-offset time around one R peak, or None if it cannot be measured.

        The complex is every sample around the peak that is more than
        QRS_EDGE_FRACTION of the R height away from the local baseline (the
        median of +/-400 ms). A short return to the baseline, as between the R
        and S waves, does not end it.
        """
        s = self._samples
        half = int(0.4 * self.SAMPLE_RATE)
        window = sorted(s[max(0, peak - half):peak + half + 1])
        baseline = window[len(window) // 2]
        level = self.QRS_EDGE_FRACTION * (s[peak] - baseline)
        if level <= 0:
            return None
        limit = int(self.QRS_SEARCH_S * self.SAMPLE_RATE)
        gap = int(self.QRS_GAP_S * self.SAMPLE_RATE)
        width = 0
        for step in (-1, 1):
            edge = 0  # samples from the peak to the last one inside the complex
            for k in range(1, limit + 1):
                i = peak + step * k
                if not 0 <= i < len(s):
                    return None  # the complex may be cut off by the end of the record
                if abs(s[i] - baseline) > level:
                    edge = k
                elif k - edge > gap:
                    break
            width += edge + 1  # onset/offset: the first sample back at the baseline
        return width / self.SAMPLE_RATE * 1000

    def detect_arrhythmia(self):
        peaks = self.detect_r_peaks()
        if len(peaks) < 4:
            return {"type": "insufficient_data", "confidence": 0.0}
        rr = [(peaks[i+1] - peaks[i]) / self.SAMPLE_RATE * 1000 for i in range(len(peaks)-1)]
        mean_rr = sum(rr) / len(rr)
        cv = math.sqrt(sum((r - mean_rr)**2 for r in rr) / len(rr)) / mean_rr
        hr = self.compute_heart_rate()
        if hr > 100:
            return {"type": "tachycardia", "confidence": min(0.95, cv * 3 + 0.6)}
        if hr < 60:
            return {"type": "bradycardia", "confidence": min(0.95, 0.7)}
        if cv > 0.15:
            return {"type": "atrial_fibrillation", "confidence": min(0.90, cv * 2)}
        return {"type": "normal_sinus_rhythm", "confidence": 0.95}

    def clear(self):
        self._samples = []
        self._r_peaks = []
        self._r_peaks_threshold = None
