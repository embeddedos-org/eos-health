"""The run summary must report SpO2 with the same ARMS verdict as step 3/6."""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import clinical.analysis.clinical_analysis_pipeline as pipeline  # noqa: E402


def test_summary_spo2_matches_arms_verdict(monkeypatch, tmp_path):
    monkeypatch.setattr(pipeline, "OUTPUT_DIR", tmp_path)
    data = pipeline.generate_demo_data(n=60)
    # Bias 1.25 % (> the 1.0 % Bland-Altman limit) but ARMS 1.27 % (<= 2 %).
    ref = np.array([90.0, 92.0, 94.0, 96.0] * 5)
    data["spo2_ref"], data["spo2_dev"] = ref, ref + np.array([1.5, 1.0, 1.5, 1.0] * 5)

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        results = pipeline.run_full_analysis(data)
    text = out.getvalue()

    assert results["spo2"]["iso_80601_passed"]
    assert not results["spo2"]["overall_passed"]
    summary = text.split("CLINICAL ANALYSIS SUMMARY")[1]
    assert "PASS  SPO2" in summary, summary
