"""A not-applicable flex test is logged with its unit and test name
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

SERIAL = "EOS-RNG-20261224-0042"


class FlexNotApplicableTest(unittest.TestCase):
    def test_log_and_report_name_the_unit_and_test(self):
        args = argparse.Namespace(test="flex", device="health-ring", addr=None,
                                  serial=SERIAL, cycles=None, report=False)
        with tempfile.TemporaryDirectory() as tmp:
            log_dir = Path(tmp)
            with mock.patch.object(env_test_logger, "LOG_DIR", log_dir), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    asyncio.run(env_test_logger.async_main(args))
                (log_path,) = log_dir.glob("*.json")
                log = json.loads(log_path.read_text(encoding="utf-8"))
                report = env_test_logger.generate_env_report(log_dir)
        self.assertEqual(cm.exception.code, 0)
        self.assertEqual(log.get("serial"), SERIAL)
        self.assertEqual(log.get("test"), "Flex Fatigue")
        self.assertEqual(log["note"], "Not applicable")
        self.assertIn(f"| {SERIAL} | Flex Fatigue | ✅ PASS | Not applicable |", report)


if __name__ == "__main__":
    unittest.main()
