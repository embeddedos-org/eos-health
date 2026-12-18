"""Tests for simulation/ppg-spo2/ppg_biosensor_sim.py."""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppg_biosensor_sim as sim  # noqa: E402


@pytest.fixture
def no_noise(monkeypatch):
    """Absorbance noise off, so the inversion can be checked exactly."""
    monkeypatch.setattr(sim.np.random, "normal", lambda loc, scale: 0.0)


@pytest.mark.parametrize("hba1c_pct", [5.0, 5.7, 6.5, 8.0, 10.0])
def test_noiseless_hba1c_is_recovered(no_noise, hba1c_pct):
    estimated, _ = sim.simulate_5wavelength_hba1c(hba1c_pct=hba1c_pct)
    assert estimated == pytest.approx(hba1c_pct, abs=0.01)


def test_hba1c_mean_error_check_is_not_a_coin_flip():
    # The suite's check: mean error over these levels must be < 0.5 %.
    np.random.seed(1)
    levels = [5.0, 5.7, 6.5, 8.0, 10.0]
    failures = 0
    for _ in range(200):
        errors = [abs(sim.simulate_5wavelength_hba1c(h)[0] - h) for h in levels]
        failures += np.mean(errors) >= 0.5
    assert failures <= 2, f"{failures}/200 runs failed the < 0.5 % check"
