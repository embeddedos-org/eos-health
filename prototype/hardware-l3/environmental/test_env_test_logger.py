"""Tests for env_test_logger.py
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


async def fake_ble_health_check(address, label):
    """Stand-in for a reachable device, so no BLE stack or hardware is needed."""
    return {"label": label, "connected": True, "battery": 90, "firmware": "test"}


class CyclesArgumentTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.log_dir = Path(tmp.name)
        patches = (
            mock.patch.object(env_test_logger, "LOG_DIR", self.log_dir),
            mock.patch.object(env_test_logger, "ble_health_check", fake_ble_health_check),
            mock.patch("builtins.input", return_value="y"),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def run_test(self, test, cycles, device="health-lab"):
        """Run async_main for one test and return the saved JSON log."""
        args = argparse.Namespace(test=test, device=device, addr=None,
                                  serial="EOS-TEST-0001", cycles=cycles, report=False)
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                asyncio.run(env_test_logger.async_main(args))
        logs = list(self.log_dir.glob("*.json"))
        self.assertEqual(len(logs), 1)
        return json.loads(logs[0].read_text(encoding="utf-8"))

    def test_thermal_uses_requested_cycles(self):
        log = self.run_test("thermal", 3)
        self.assertEqual(log["n_cycles"], 3)
        self.assertEqual(len(log["cycles"]), 3)

    def test_flex_uses_requested_cycles(self):
        log = self.run_test("flex", 2000)
        self.assertEqual(log["n_cycles"], 2000)
        self.assertEqual([c["cycles"] for c in log["checkpoints"]], [1000, 2000])

    def test_thermal_default_without_cycles(self):
        self.assertEqual(self.run_test("thermal", None)["n_cycles"], 10)

    def test_flex_default_without_cycles(self):
        self.assertEqual(self.run_test("flex", None)["n_cycles"], 10000)

    def test_cycles_ignored_for_tests_without_cycles(self):
        log = self.run_test("ip68", 3)
        self.assertEqual(log["test"], "IP68")
        self.assertNotIn("n_cycles", log)


if __name__ == "__main__":
    unittest.main()
