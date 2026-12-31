"""eos_factory_test.py finds and connects to a unit with the current bleak API."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                "firmware", "shared", "factory-test"))



class CurrentBleakClient:
    """bleak 3.x surface: there is no request_mtu()."""

    mtu_size = 247

    def __init__(self, address, timeout=None):
        self.is_connected = False

    async def connect(self):
        self.is_connected = True


class CurrentScanner:
    """BLEDevice has no rssi; it comes with the advertisement data."""

    rssi = -55

    @classmethod
    async def discover(cls, timeout, return_adv=False):
        device = types.SimpleNamespace(address="AA:01", name="EOS-FACTORY-RING")
        adv = types.SimpleNamespace(rssi=cls.rssi)
        return {"AA:01": (device, adv)} if return_adv else [device]


with mock.patch.dict(sys.modules, {"bleak": types.SimpleNamespace(
        BleakClient=CurrentBleakClient, BleakScanner=CurrentScanner)}):
    import eos_factory_test as eft  # noqa: E402


class FactoryTestBleTest(unittest.TestCase):
    def setUp(self):
        self.unit = eft.EosFactoryTest("health-ring-ultra", "EHR-2026-000001", "TEST")

    def run_quiet(self, coro):
        with contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(coro)

    def test_finds_and_connects(self):
        self.assertEqual(self.run_quiet(self.unit.find_device()), "AA:01")
        self.assertTrue(self.run_quiet(self.unit.connect("AA:01")))
        self.assertEqual(self.run_quiet(self.unit.test_ble_connection()), "MTU=247")

    def test_rssi_limit(self):
        self.unit.report.ble_address = "AA:01"
        self.assertEqual(self.run_quiet(self.unit.test_ble_advertising()), "-55 dBm")
        with mock.patch.object(CurrentScanner, "rssi", -80), \
                self.assertRaisesRegex(AssertionError, "RSSI too low"):
            self.run_quiet(self.unit.test_ble_advertising())


if __name__ == "__main__":
    unittest.main()
