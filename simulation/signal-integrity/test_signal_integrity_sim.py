"""Tests for simulation/signal-integrity/signal_integrity_sim.py."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signal_integrity_sim as sim  # noqa: E402


def test_50_ohm_trace_on_1_6_mm_fr4_is_about_3_mm():
    # Textbook reference: 50 ohm microstrip on 1.6 mm FR4 (er 4.4) is ~3 mm wide.
    assert sim.find_trace_width(50, 1.6, 4.4) == pytest.approx(3.0, abs=0.15)


@pytest.mark.parametrize("w_mm, h_mm, expected_ohm", [
    (3.0, 1.6, 49.9),   # wide trace, w/h >= 1 branch
    (0.3, 1.6, 124.0),  # narrow trace, w/h < 1 branch
])
def test_microstrip_impedance_uses_effective_permittivity(w_mm, h_mm, expected_ohm):
    # Hammerstad closed forms evaluated with e_eff (values computed by hand).
    assert sim.microstrip_impedance(w_mm, h_mm, 4.4) == pytest.approx(expected_ohm, abs=0.5)
