"""Tests for run_all_checks.py (run: python3 -m unittest verification/test_run_all_checks.py)."""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_all_checks as rac  # noqa: E402

SUCCESS_CLAIMS = (
    "51/51 PASSED",
    "All 51 algorithm unit tests pass",
    "0 Errors",
    "ready to proceed",
)


def report_for(exit_codes):
    """Run main() with stubbed checks; return (exit code, report text).

    exit_codes gives the leading checks' exit codes in order; any check
    beyond the end of the list is treated as passing, so these tests do not
    have to be updated whenever a check is added to the suite. No subprocess
    runs and the report goes to a temporary file, never into the repository.
    """
    codes = iter(exit_codes)

    def fake_run_check(script, name):
        return next(codes, 0), "STATUS: stub", 0.0

    with tempfile.TemporaryDirectory() as tmp:
        report_path = Path(tmp) / "VERIFICATION_REPORT.md"
        with mock.patch.object(rac, "REPORT_PATH", report_path), \
                mock.patch.object(rac, "run_check", fake_run_check), \
                contextlib.redirect_stdout(io.StringIO()):
            code = rac.main()
        return code, report_path.read_text(encoding="utf-8")


class RunCheckOutputTest(unittest.TestCase):
    """run_check() on a real child that prints the emoji the checks use."""

    def test_passing_check_that_prints_emoji_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            vdir = Path(tmp) / "verification"
            vdir.mkdir()
            (vdir / "chk.py").write_text(
                'print("\\u2705 RESULTS: 3 PASS  |  \\u26a0\\ufe0f 0 WARNINGS")\n',
                encoding="utf-8")
            with mock.patch.object(rac, "VERIFICATION_DIR", vdir), \
                    contextlib.redirect_stdout(io.StringIO()):
                code, output, _ = rac.run_check("chk.py", "stub")
        self.assertEqual(code, 0, output)
        self.assertIn("✅ RESULTS: 3 PASS", output)


class ReportStatusTest(unittest.TestCase):
    def test_failing_run_reports_failure_without_success_claims(self):
        code, report = report_for([0, 1, 0, 0])
        self.assertEqual(code, 1)
        self.assertIn("FAILED", report)
        self.assertNotIn("ALL L1 CHECKS PASSED", report)
        for claim in SUCCESS_CLAIMS:
            self.assertNotIn(claim, report)

    def test_passing_run_keeps_the_success_narrative(self):
        code, report = report_for([0, 0, 0, 0])
        self.assertEqual(code, 0)
        self.assertIn("ALL L1 CHECKS PASSED", report)
        for claim in SUCCESS_CLAIMS:
            self.assertIn(claim, report)


class _ClockAtUtcPlus930(rac.datetime):
    """A clock on a UTC+09:30 host: local 09:30 is 00:00 UTC."""

    @classmethod
    def now(cls, tz=None):
        utc = rac.datetime(2026, 1, 1, 0, 0, 0, tzinfo=rac.timezone.utc)
        return utc.astimezone(tz) if tz is not None else rac.datetime(2026, 1, 1, 9, 30, 0)


class ReportTimestampTest(unittest.TestCase):
    def test_generated_time_labelled_utc_is_utc(self):
        with mock.patch.object(rac, "datetime", _ClockAtUtcPlus930):
            _, report = report_for([0, 0, 0, 0])
        self.assertIn("**Generated:** 2026-01-01 00:00:00 UTC", report)


if __name__ == "__main__":
    unittest.main()
