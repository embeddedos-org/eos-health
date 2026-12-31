"""The harness uses only what current bleak provides, and measures the MTU."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ble_hardware_test as bht  # noqa: E402


class CurrentBleakClient:
    """bleak 3.x surface: mtu_size exists, get_services() was removed."""

    mtu_size = 247

    def __init__(self, address, timeout=None):
        self.is_connected = False

    async def connect(self):
        self.is_connected = True


class SmallMtuClient(CurrentBleakClient):
    mtu_size = 23


class CurrentBleakApiTest(unittest.TestCase):
    def connect(self, client_class):
        tester = bht.BLEHardwareTest("AA:BB:CC:DD:EE:FF", "health-ring")
        bleak = types.SimpleNamespace(BleakClient=client_class)
        with mock.patch.dict(sys.modules, {"bleak": bleak}), \
                contextlib.redirect_stdout(io.StringIO()):
            connected = asyncio.run(tester.connect())
        return connected, {r["name"]: r["passed"] for r in tester.results}

    def test_connect_succeeds(self):
        self.assertEqual(self.connect(CurrentBleakClient),
                         (True, {"BLE Connect": True, "MTU Negotiation": True}))

    def test_small_mtu_is_reported_as_failed(self):
        connected, results = self.connect(SmallMtuClient)
        self.assertTrue(connected)
        self.assertFalse(results["MTU Negotiation"])

    def test_scan_prints_rssi_from_the_advertisement(self):
        async def discover(timeout, return_adv=False):
            device = types.SimpleNamespace(address="AA:01", name="EoS RING")   # no .rssi
            adv = types.SimpleNamespace(rssi=-61)
            return {"AA:01": (device, adv)} if return_adv else [device]
        bleak = types.SimpleNamespace(BleakScanner=types.SimpleNamespace(discover=discover))
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"bleak": bleak}), \
                mock.patch.object(sys, "argv", ["ble_hardware_test.py", "--scan"]), \
                contextlib.redirect_stdout(out):
            bht.main()
        self.assertIn("RSSI=-61 dBm", out.getvalue())


if __name__ == "__main__":
    unittest.main()
