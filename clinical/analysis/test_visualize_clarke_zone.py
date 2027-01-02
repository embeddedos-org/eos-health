"""clarke_zone() in the visualizer must follow the Clarke grid used by the pipeline."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import clinical.analysis.visualize_clinical_results as vis  # noqa: E402


@pytest.mark.parametrize("ref, meas, zone", [
    (50, 250, "E"),   # hypoglycaemic, device reads hyperglycaemic
    (300, 50, "E"),   # hyperglycaemic, device reads hypoglycaemic
    (50, 120, "D"),   # hypoglycaemia missed
    (300, 150, "D"),  # hyperglycaemia missed
    (100, 250, "C"),  # overcorrection
    (200, 100, "B"),
    (100, 190, "B"),
    (300, 400, "B"),
    (100, 110, "A"),
])
def test_clarke_zone(ref, meas, zone):
    assert vis.clarke_zone(ref, meas) == zone
