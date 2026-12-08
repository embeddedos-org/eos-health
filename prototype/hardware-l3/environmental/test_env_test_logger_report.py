"""Tests for the --report mode of env_test_logger.py
(run: python3 -m unittest discover -s prototype/hardware-l3/environmental)."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import env_test_logger  # noqa: E402


class ReportEncodingTest(unittest.TestCase):
    def test_report_is_written_as_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_dir = Path(tmp)
            (log_dir / "pass.json").write_text(json.dumps(
                {"serial": "EOS-TEST-0001", "test": "IP68", "passed": True}), encoding="utf-8")
            (log_dir / "fail.json").write_text(json.dumps(
                {"serial": "EOS-TEST-0002", "test": "Drop", "passed": False}), encoding="utf-8")
            args = argparse.Namespace(test=None, device="health-ring", addr=None,
                                      serial=None, cycles=10, report=True)

            with mock.patch.object(env_test_logger, "LOG_DIR", log_dir), \
                    contextlib.redirect_stdout(io.StringIO()):
                asyncio.run(env_test_logger.async_main(args))

            reports = list(log_dir.glob("ENV_SUMMARY_*.md"))
            self.assertEqual(len(reports), 1)
            text = reports[0].read_text(encoding="utf-8")
        self.assertIn("| EOS-TEST-0001 | IP68 | ✅ PASS |", text)
        self.assertIn("| EOS-TEST-0002 | Drop | ❌ FAIL |", text)
        self.assertIn("**Overall: 1/2 tests passed**", text)


if __name__ == "__main__":
    unittest.main()
