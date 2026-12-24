"""Tests for ecg_frontend_sim.py (run: python -m pytest simulation/ecg)."""

import os
import sys

import matplotlib

matplotlib.use("Agg")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ecg_frontend_sim as sim  # noqa: E402


def test_samples_are_one_over_fs_apart():
    # The 512 Hz filter chain in run_ecg_simulation() assumes this spacing.
    t, ecg = sim.simulate_ecg_signal(duration=4.0, fs=512)
    assert len(t) == len(ecg) == 2048
    assert t[0] == 0.0
    assert abs((t[1] - t[0]) - 1 / 512) < 1e-12
    assert abs(t[-1] - 2047 / 512) < 1e-12
