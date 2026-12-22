"""Tests for factory_calibration.run_calibration()
(run: python3 -m unittest discover -s prototype/hardware-l3/calibration)."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sqlite3
import struct
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import factory_calibration as fc  # noqa: E402

SERIAL = "EOS-RNG-TEST-0001"


class FakeClient:
    """Answers the calibration commands with fixed raw sensor readings."""

    def __init__(self, ecg, ppg, temp):
        self.ecg = ecg      # list of int16 ADC samples
        self.ppg = ppg      # list of 5 DC levels, one per wavelength
        self.temp = temp    # list of raw MAX30205 readings
        self.reply = b"\x00"

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def write_gatt_char(self, uuid, data):
        op = data[0]
        if op == fc.BLECalibrator.CMD_READ_RAW_ECG:
            self.reply = b"\x00" + struct.pack(f"<{len(self.ecg)}h", *self.ecg)
        elif op == fc.BLECalibrator.CMD_READ_RAW_PPG:
            dc = self.ppg[data[1]]
            self.reply = b"\x00" + struct.pack("<100I", *([dc] * 100))
        elif op == fc.BLECalibrator.CMD_READ_RAW_TEMP:
            self.reply = b"\x00" + struct.pack(f"<{len(self.temp)}h", *self.temp)
        else:
            self.reply = b"\x00"   # write / lock: success

    async def read_gatt_char(self, uuid):
        return self.reply


GOOD_ECG = [14, 16] * 125            # offset ~4.5 uV, noise ~0.3 uV
NOISY_ECG = [-50, 50] * 125          # offset 0 uV, noise ~15 uV (> 2 uV)
GOOD_PPG = [800000] * 5
UNEVEN_PPG = [800000] * 4 + [900000]   # 1300 nm channel ~10% high
GOOD_TEMP = [6400] * 10              # 25.00 C
WARM_TEMP = [6500] * 10              # 25.39 C


async def _no_sleep(*args, **kwargs):
    return None


class RunCalibrationTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._cwd = os.getcwd()
        os.chdir(self._tmp.name)   # DB_PATH is relative to the working directory

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def run_cal(self, device, ecg=GOOD_ECG, ppg=GOOD_PPG, temp=GOOD_TEMP):
        client = FakeClient(ecg, ppg, temp)
        bleak = types.ModuleType("bleak")
        bleak.BleakClient = lambda address, timeout=None: client
        with mock.patch.dict(sys.modules, {"bleak": bleak}), \
             mock.patch.object(fc.asyncio, "sleep", _no_sleep), \
             contextlib.redirect_stdout(io.StringIO()):
            result = asyncio.run(fc.run_calibration(device, "AA:BB", SERIAL))
        conn = sqlite3.connect(str(fc.DB_PATH))
        status = conn.execute("SELECT status FROM units WHERE serial_number=?",
                              (SERIAL,)).fetchone()[0]
        test_passed = conn.execute(
            "SELECT passed FROM test_results WHERE serial_number=?",
            (SERIAL,)).fetchone()[0]
        conn.close()
        return result["passed"], status, test_passed

    def assertFailed(self, outcome):
        self.assertEqual(outcome, (False, "calibration_failed", 0))

    def test_all_sensors_in_spec_pass(self):
        self.assertEqual(self.run_cal("health-ring"), (True, "calibrated", 1))

    def test_ppg_out_of_uniformity_fails_unit(self):
        self.assertFailed(self.run_cal("health-ring", ppg=UNEVEN_PPG))

    def test_ecg_noise_out_of_spec_fails_unit(self):
        self.assertFailed(self.run_cal("health-ring", ecg=NOISY_ECG))

    def test_temperature_offset_out_of_spec_fails_unit(self):
        self.assertFailed(self.run_cal("health-ring", temp=WARM_TEMP))

    def test_glucose_slope_out_of_range_fails_unit(self):
        # Blank reads 2 nA, the 10 mM standard 42 nA: 4 nA/mM, below 5-20.
        with mock.patch.object(fc.BLECalibrator, "read_glucose_current",
                               mock.AsyncMock(side_effect=[2.0, 42.0])):
            outcome = self.run_cal("health-lab")
        self.assertFailed(outcome)

    def test_glucose_in_range_passes(self):
        with mock.patch.object(fc.BLECalibrator, "read_glucose_current",
                               mock.AsyncMock(side_effect=[2.0, 102.0])):
            outcome = self.run_cal("health-lab")
        self.assertEqual(outcome, (True, "calibrated", 1))


if __name__ == "__main__":
    unittest.main()
