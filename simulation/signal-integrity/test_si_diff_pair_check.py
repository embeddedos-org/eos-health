"""The ECG differential pair check must look at the impedance, not only the spacing."""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signal_integrity_sim as sim  # noqa: E402


def diff_pair_line(monkeypatch, tmp_path, capsys, impedance=None):
    monkeypatch.setattr(sim, "PLOTS_DIR", tmp_path)
    if impedance:
        monkeypatch.setattr(sim, "differential_impedance", impedance)
    sim.run_signal_integrity_simulation()
    (line,) = [l for l in capsys.readouterr().out.splitlines() if "ECG diff pair" in l]
    return line


def test_fails_when_no_spacing_gives_100_ohm(monkeypatch, tmp_path, capsys):
    z = [sim.differential_impedance(0.15, s, sim.H_FR4_MM, sim.ER_FR4) for s in np.linspace(0.05, 1.0, 50)]
    assert min(z) > 110, "the 0.15 mm pair never gets near 100 ohm"
    assert "FAIL" in diff_pair_line(monkeypatch, tmp_path, capsys)


def test_passes_when_a_spacing_gives_100_ohm(monkeypatch, tmp_path, capsys):
    line = diff_pair_line(monkeypatch, tmp_path, capsys, lambda w, s, h, er: 80 + 60 * s)
    assert "PASS" in line
