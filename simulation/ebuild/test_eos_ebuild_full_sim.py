"""Tests for simulation/ebuild/eos_ebuild_full_sim.py."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def test_results_dir_does_not_depend_on_current_directory(tmp_path):
    # Import the module from an unrelated working directory.
    code = ("import sys; sys.path.insert(0, sys.argv[1]); "
            "import eos_ebuild_full_sim as m; print(m.RESULTS_DIR)")
    out = subprocess.run([sys.executable, "-c", code, str(HERE)], cwd=tmp_path,
                         capture_output=True, text=True, check=True).stdout.strip()
    assert Path(out) == HERE / "results"
    assert list(tmp_path.iterdir()) == [], "importing created folders in the cwd"
