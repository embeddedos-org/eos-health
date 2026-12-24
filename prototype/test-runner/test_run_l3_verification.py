"""Tests for run_l3_verification.py
(run: python3 -m unittest discover -s prototype/test-runner)."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_l3_verification as l3  # noqa: E402

BLE_OK = (True, [{"passed": True}])
REL_OK = (True, {"simulated_passed": 1, "hardware_required": 0, "note": ""})


class ReportEncodingTest(unittest.TestCase):
    """The real report generator's output (✅, ⚠️, ₂) must reach both report files."""

    def test_reports_written_as_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_file = Path(tmp) / "prototype" / "test-runner" / "run_l3_verification.py"
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                with mock.patch.object(l3, "__file__", str(fake_file)), \
                     mock.patch.object(l3, "run_hil_ble_test", return_value=BLE_OK), \
                     mock.patch.object(sys, "argv", ["run_l3_verification.py", "--suite", "ble"]), \
                     contextlib.redirect_stdout(io.StringIO()), \
                     contextlib.redirect_stderr(io.StringIO()):
                    code = l3.main()
            finally:
                os.chdir(cwd)
            root_report = (Path(tmp) / "L3_VERIFICATION_REPORT.md").read_text(encoding="utf-8")
            (dated,) = (Path(tmp) / "prototype" / "test-runner" / "reports").glob("*.md")
            dated_report = dated.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("✅", root_report)
        self.assertEqual(dated_report, root_report)


class SuiteChoiceTest(unittest.TestCase):
    """--suite selection. Reports go to a temp tree; no suite script or HIL check really runs."""

    def run_main(self, suite):
        with tempfile.TemporaryDirectory() as tmp:
            fake_file = Path(tmp) / "prototype" / "test-runner" / "run_l3_verification.py"
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                with mock.patch.object(l3, "__file__", str(fake_file)), \
                     mock.patch.object(l3, "run_hil_ble_test", return_value=BLE_OK) as ble, \
                     mock.patch.object(l3, "run_hil_reliability_checklist",
                                       return_value=REL_OK) as rel, \
                     mock.patch.object(l3, "generate_l3_report", return_value="report\n"), \
                     mock.patch.object(l3.subprocess, "run") as run, \
                     mock.patch.object(sys, "argv", ["run_l3_verification.py", "--suite", suite]), \
                     contextlib.redirect_stdout(io.StringIO()), \
                     contextlib.redirect_stderr(io.StringIO()):
                    code = l3.main()
            finally:
                os.chdir(cwd)
        return code, ble, rel, run

    def test_ble_suite_accepted(self):
        code, ble, rel, run = self.run_main("ble")
        self.assertEqual(code, 0)
        ble.assert_called_once()
        rel.assert_not_called()
        run.assert_not_called()

    def test_reliability_suite_accepted(self):
        code, ble, rel, run = self.run_main("reliability")
        self.assertEqual(code, 0)
        rel.assert_called_once()
        ble.assert_not_called()
        run.assert_not_called()

    def test_script_suite_runs_only_itself(self):
        # The script is not found in the temp tree, so the suite fails; only
        # which checks were selected matters here.
        code, ble, rel, _ = self.run_main("firmware")
        self.assertEqual(code, 1)
        ble.assert_not_called()
        rel.assert_not_called()

    def test_unknown_suite_rejected(self):
        with self.assertRaises(SystemExit) as cm:
            self.run_main("nope")
        self.assertEqual(cm.exception.code, 2)


class ScriptPathTest(unittest.TestCase):
    """Suite scripts are found relative to the eos-health root, from any cwd."""

    def run_firmware_suite_from(self, subdir):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            runner_dir = root / "prototype" / "test-runner"
            runner_dir.mkdir(parents=True)
            script = root / l3.SUITES["firmware"]["script"]
            script.parent.mkdir(parents=True)
            script.write_text("", encoding="utf-8")
            done = mock.Mock(returncode=0, stdout="", stderr="")
            cwd = os.getcwd()
            os.chdir(root / subdir)
            try:
                with mock.patch.object(l3, "__file__", str(runner_dir / "run_l3_verification.py")), \
                     mock.patch.object(l3, "generate_l3_report", return_value="report\n"), \
                     mock.patch.object(l3.subprocess, "run", return_value=done) as run, \
                     mock.patch.object(sys, "argv",
                                       ["run_l3_verification.py", "--suite", "firmware"]), \
                     contextlib.redirect_stdout(io.StringIO()), \
                     contextlib.redirect_stderr(io.StringIO()):
                    code = l3.main()
            finally:
                os.chdir(cwd)
        return code, run, script

    def test_started_from_repo_root(self):
        # Already worked before the fix; kept so the root case cannot regress.
        code, run, _ = self.run_firmware_suite_from(".")
        self.assertEqual(code, 0)
        run.assert_called_once()

    def test_started_from_runner_directory(self):
        code, run, script = self.run_firmware_suite_from("prototype/test-runner")
        self.assertEqual(code, 0)
        # The script is the last element: interpreter flags (-X utf8) come
        # before it and the firmware suite takes no arguments.
        self.assertEqual(Path(run.call_args.args[0][-1]), script)


class ReportDirTest(unittest.TestCase):
    """Reports go under the eos-health root; nothing is created in the cwd."""

    def test_no_report_folder_in_cwd(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            elsewhere = Path(tmp) / "elsewhere"
            elsewhere.mkdir(parents=True)
            fake_file = root / "prototype" / "test-runner" / "run_l3_verification.py"
            cwd = os.getcwd()
            os.chdir(elsewhere)
            try:
                with mock.patch.object(l3, "__file__", str(fake_file)), \
                     mock.patch.object(l3, "run_hil_ble_test", return_value=BLE_OK), \
                     mock.patch.object(l3, "generate_l3_report", return_value="report\n"), \
                     mock.patch.object(sys, "argv", ["run_l3_verification.py", "--suite", "ble"]), \
                     contextlib.redirect_stdout(io.StringIO()), \
                     contextlib.redirect_stderr(io.StringIO()):
                    code = l3.main()
            finally:
                os.chdir(cwd)
            in_cwd = sorted(p.name for p in elsewhere.iterdir())
            dated = list((root / "prototype" / "test-runner" / "reports").glob("*.md"))
        self.assertEqual(code, 0)
        self.assertEqual(in_cwd, [])
        self.assertEqual(len(dated), 1)


if __name__ == "__main__":
    unittest.main()
