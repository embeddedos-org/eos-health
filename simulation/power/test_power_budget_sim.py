"""Tests for simulation/power/power_budget_sim.py."""

import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import power_budget_sim as sim  # noqa: E402


@pytest.fixture
def lab_axes(monkeypatch, tmp_path):
    """Run the simulation and return the HEALTH-LAB 14-day axes of its figure."""
    figures = []
    monkeypatch.setattr(sim, "PLOTS_DIR", tmp_path)
    monkeypatch.setattr(sim.plt, "close", lambda *a: figures.append(sim.plt.gcf()))
    sim.run_power_simulation()
    (ax,) = [a for a in figures[0].axes if a.get_title().startswith("HEALTH-LAB Patch")]
    return ax


def test_lab_charge_curve_counts_mah_used(lab_axes):
    soc = lab_axes.lines[0].get_ydata()
    device = sim.DEVICES["HEALTH-LAB"]
    avg_ma = sim.compute_battery_life("HEALTH-LAB")["avg_current_ma"]
    hours = 14 * 24
    # mA x h = mAh; the 2 %/day self-discharge factor is applied on top.
    expected = (device["battery_mah"] - avg_ma * hours) / device["battery_mah"] * 100 \
        * math.exp(-0.02 * 14)
    assert soc[-1] == pytest.approx(expected, rel=1e-6)
    assert soc[-1] < soc[0] - 50, "a 14-day patch must visibly drain its battery"
