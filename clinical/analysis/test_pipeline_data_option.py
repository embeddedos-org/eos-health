"""--data must analyse the given file, never synthetic data in its place."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import clinical.analysis.clinical_analysis_pipeline as pipeline  # noqa: E402


@pytest.fixture
def run(monkeypatch, tmp_path):
    """Run main() with the given arguments; return the data it analysed."""
    seen = []
    monkeypatch.setattr(pipeline, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(pipeline, "run_full_analysis", lambda data: seen.append(data) or {})

    def _run(*args):
        monkeypatch.setattr(sys, "argv", ["pipeline", *map(str, args)])
        pipeline.main()
        return seen[-1] if seen else None
    return _run


def dataset(**changes):
    data = {k: v.tolist() for k, v in pipeline.generate_demo_data(n=20, seed=7).items()}
    data.update(changes)
    return data


@pytest.mark.parametrize("flags", [[], ["--all"]])
def test_file_is_analysed(run, tmp_path, flags):
    path = tmp_path / "study.json"
    path.write_text(json.dumps(dataset()))
    data = run(*flags, "--data", path)
    assert data is not None, "nothing was analysed"
    np.testing.assert_array_equal(data["glucose_ref"], dataset()["glucose_ref"])


@pytest.mark.parametrize("changes", [
    {"sbp_dev": [120.0]},
    {"spo2_ref": [], "spo2_dev": []},
    {"hba1c_ref": [float("nan")] * 20},
])
def test_unusable_file_stops_the_run(run, tmp_path, changes):
    path = tmp_path / "study.json"
    path.write_text(json.dumps(dataset(**changes)))
    with pytest.raises(SystemExit) as e:
        run("--all", "--data", path)
    assert e.value.code == 2


def test_missing_file_or_key_stops_the_run(run, tmp_path):
    path = tmp_path / "study.json"
    path.write_text("{}")
    for bad in (path, tmp_path / "absent.json"):
        with pytest.raises(SystemExit) as e:
            run("--all", "--data", bad)
        assert e.value.code == 2


def test_demo_still_uses_synthetic_data(run):
    np.testing.assert_array_equal(run("--demo")["sbp_ref"], pipeline.generate_demo_data(200)["sbp_ref"])
