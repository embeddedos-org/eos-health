"""The visualizer's summary must print Zone A+B as a percentage."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import clinical.analysis.visualize_clinical_results as vis  # noqa: E402


def test_summary_prints_zone_ab_in_percent(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(vis, "OUT", tmp_path)
    vis.main()
    out = capsys.readouterr().out
    plotted = float(re.search(r"Zone A\+B: ([\d.]+)%", out).group(1))
    (line,) = [l for l in out.splitlines() if "Glucose Zone A+B" in l]
    summary = float(re.search(r"Glucose Zone A\+B\s+([\d.]+)%", line).group(1))
    assert summary == round(summary, 3) and abs(summary - plotted) < 0.06, line
