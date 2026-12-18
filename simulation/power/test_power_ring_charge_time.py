"""The figure must state one HEALTH-RING charge time, not two."""

import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import power_budget_sim as sim  # noqa: E402


def test_nfc_panel_charge_time_matches_summary_table(monkeypatch, tmp_path):
    figures = []
    monkeypatch.setattr(sim, "PLOTS_DIR", tmp_path)
    monkeypatch.setattr(sim.plt, "close", lambda *a: figures.append(sim.plt.gcf()))
    sim.run_power_simulation()

    texts = [t.get_text() for ax in figures[0].axes for t in ax.texts]
    (note,) = [t for t in texts if t.startswith("Charge time:")]
    hours = float(re.match(r"Charge time: ([\d.]+)h", note).group(1))
    assert hours == pytest.approx(sim.compute_charging_time("HEALTH-RING"), abs=0.05)
