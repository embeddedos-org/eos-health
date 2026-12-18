"""The sensor-validation report must land in prototype/test-runner/reports from any cwd."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sensor_validation_suite as suite  # noqa: E402


def test_report_saved_under_test_runner_reports(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    suite.run_all_tests(sim=True)
    out = capsys.readouterr().out
    report = Path(re.search(r"Report saved: (\S+)", out).group(1))
    try:
        assert report.resolve().parent == HERE.parent / "test-runner" / "reports"
        assert list(tmp_path.iterdir()) == [], "report written under the cwd"
    finally:
        report.unlink(missing_ok=True)
