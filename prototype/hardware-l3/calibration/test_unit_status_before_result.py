"""A unit whose calibration never finished is not recorded as calibrated."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import factory_calibration as fc  # noqa: E402


class UnreachableClient:
    async def __aenter__(self):
        raise TimeoutError("device not found")

    async def __aexit__(self, *exc):
        return False


class UnfinishedCalibrationTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._cwd = os.getcwd()
        os.chdir(self._tmp.name)   # DB_PATH is relative to the working directory

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def test_unreachable_device_is_not_counted_as_calibrated(self):
        bleak = types.SimpleNamespace(BleakClient=lambda *a, **k: UnreachableClient())
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"bleak": bleak}), contextlib.redirect_stdout(out):
            with contextlib.suppress(TimeoutError):
                asyncio.run(fc.run_calibration("health-ring", "AA:BB", "EOS-RNG-TEST-0001"))
            fc.print_production_report()
        self.assertIn("Total units: 1 | Passed: 0 | Failed: 1", out.getvalue())


if __name__ == "__main__":
    unittest.main()
