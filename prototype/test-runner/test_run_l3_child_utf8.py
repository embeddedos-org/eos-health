"""Tests for how run_l3_verification.py runs its suite scripts
(run: python3 -m unittest discover -s prototype/test-runner)."""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_l3_verification as l3  # noqa: E402

EMOJI_SUITE = {"emoji": {"name": "Emoji suite", "script": "verification/chk.py",
                         "args": [], "timeout": 60}}


def run_emoji_suite(fake_run=None):
    """Run main() --suite emoji in a temp eos-health tree; return (exit code, stdout).

    verification/chk.py prints the ✅/⚠️ the real suites print and exits 0.
    """
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "verification").mkdir()
        (Path(tmp) / "verification" / "chk.py").write_text(
            'print("\\u2705 RESULTS: 3 PASS  |  \\u26a0\\ufe0f 0 WARNINGS")\n', encoding="utf-8")
        fake_file = Path(tmp) / "prototype" / "test-runner" / "run_l3_verification.py"
        patches = [
            mock.patch.object(l3, "__file__", str(fake_file)),
            mock.patch.object(l3, "SUITES", EMOJI_SUITE),
            mock.patch.object(sys, "argv", ["run_l3_verification.py", "--suite", "emoji"]),
        ]
        if fake_run is not None:
            patches.append(mock.patch.object(l3.subprocess, "run", fake_run))
        out = io.StringIO()
        cwd = os.getcwd()
        os.chdir(tmp)
        try:
            with contextlib.ExitStack() as stack:
                for p in patches:
                    stack.enter_context(p)
                stack.enter_context(contextlib.redirect_stdout(out))
                stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
                code = l3.main()
        finally:
            os.chdir(cwd)
        return code, out.getvalue()


class SuiteOutputEncodingTest(unittest.TestCase):
    def test_passing_suite_that_prints_emoji_passes(self):
        # A real child process. On a non-UTF-8 locale (Windows) it crashed
        # with UnicodeEncodeError and the suite was reported FAILED.
        code, out = run_emoji_suite()
        self.assertEqual(code, 0, out)
        self.assertIn("✅ RESULTS: 3 PASS", out)

    def test_child_runs_in_utf8_mode_and_is_decoded_as_utf8(self):
        # The same requirement, checkable on a UTF-8 locale too.
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0, stdout="ok\n", stderr="")

        code, _ = run_emoji_suite(fake_run)
        self.assertEqual(code, 0)
        ((cmd, kwargs),) = calls
        self.assertEqual(cmd[1:3], ["-X", "utf8"])
        self.assertEqual(kwargs.get("encoding"), "utf-8")


if __name__ == "__main__":
    unittest.main()
