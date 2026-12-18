"""Clarke Zone A+B pass/fail must use the exact share, not rounded zone shares."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import clinical.analysis.clinical_analysis_pipeline as pipeline  # noqa: E402


def _grid(monkeypatch, tmp_path, ref, dev):
    monkeypatch.setattr(pipeline, "OUTPUT_DIR", tmp_path)
    return pipeline.clarke_error_grid(np.array(ref, dtype=float), np.array(dev, dtype=float))


def test_just_below_95_percent_fails(monkeypatch, tmp_path):
    # 113 Zone A points (100, 100) and 6 Zone C points (100, 250): A+B = 94.96 %.
    # Rounded alone, Zone A is 95.0 % and the old sum passed.
    result = _grid(monkeypatch, tmp_path, [100] * 119, [100] * 113 + [250] * 6)
    assert result["zone_counts"][0] == 113 and result["zone_counts"][2] == 6
    assert result["iso_15197_passed"] is False


def test_exactly_95_percent_passes(monkeypatch, tmp_path):
    # 19 Zone A points and 1 Zone C point: A+B = 95.0 % exactly.
    result = _grid(monkeypatch, tmp_path, [100] * 20, [100] * 19 + [250])
    assert result["iso_15197_passed"] is True
