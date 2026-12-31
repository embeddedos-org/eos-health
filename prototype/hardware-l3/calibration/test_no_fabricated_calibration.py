"""A calibration that measured nothing is not saved and not passed (#157)."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sys
import sqlite3
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import factory_calibration as fc  # noqa: E402

SERIAL = "EOS-TST-0001"


async def _no_sleep(*args, **kwargs):
    return None


class DeadClient:
    """Connects, but every GATT read fails."""

    def __init__(self):
        self.locked = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def write_gatt_char(self, uuid, data):
        self.locked |= data[0] == fc.BLECalibrator.CMD_LOCK_CAL

    async def read_gatt_char(self, uuid):
        raise OSError("GATT read failed")


class NoMeasurementTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._cwd = os.getcwd()
        os.chdir(self._tmp.name)   # DB_PATH is relative to the working directory

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def run_cal(self, device, bleak):
        with mock.patch.dict(sys.modules, {"bleak": bleak}), \
             mock.patch.object(fc.asyncio, "sleep", _no_sleep), \
             contextlib.redirect_stdout(io.StringIO()):
            result = asyncio.run(fc.run_calibration(device, "AA:BB", SERIAL))
        with contextlib.closing(sqlite3.connect(str(fc.DB_PATH))) as conn:
            status = conn.execute("SELECT status FROM units").fetchone()[0]
            saved = conn.execute("SELECT sensor, parameter FROM calibrations").fetchall()
        return result, status, saved

    def assertUncalibrated(self, outcome):
        result, status, saved = outcome
        self.assertFalse(result["passed"])
        self.assertEqual(status, "calibration_failed")
        self.assertEqual(saved, [])

    def test_missing_bleak(self):
        for device in ("health-ring", "health-key-ultra", "health-band-neuro", "health-lab"):
            with self.subTest(device=device):
                # None in sys.modules makes "from bleak import ..." raise ImportError.
                self.assertUncalibrated(self.run_cal(device, None))

    def test_failed_reads(self):
        for device in ("health-ring", "health-band-neuro", "health-lab"):
            with self.subTest(device=device):
                client = DeadClient()
                bleak = types.SimpleNamespace(BleakClient=lambda *a, **k: client)
                outcome = self.run_cal(device, bleak)
                self.assertUncalibrated(outcome)
                self.assertIn("GATT read failed", outcome[0]["calibrations"]["ecg"]["error"])
                self.assertFalse(client.locked, "incomplete calibration was locked to NVM")


if __name__ == "__main__":
    unittest.main()
