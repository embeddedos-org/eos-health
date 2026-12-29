"""scan_for_eos_devices() lists each device once
(run: python3 -m unittest discover -s prototype/ble-commissioning)."""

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

import ble_commissioning as bc  # noqa: E402


def advert(rssi):
    return types.SimpleNamespace(rssi=rssi, tx_power=None, service_uuids=[bc.EOS_SERVICE_UUID])


def device(address, name):
    return types.SimpleNamespace(address=address, name=name)


class FakeScanner:
    """Delivers a fixed sequence of advertisements, as bleak does, on start()."""

    adverts = []

    def __init__(self, detection_callback):
        self.callback = detection_callback

    async def start(self):
        for dev, adv in self.adverts:
            self.callback(dev, adv)

    async def stop(self):
        pass


class ScanDedupeTest(unittest.TestCase):
    def scan(self, adverts):
        FakeScanner.adverts = adverts
        with mock.patch.object(bc, "BleakScanner", FakeScanner, create=True), \
                contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(bc.scan_for_eos_devices(timeout=0))

    def test_repeated_advertisements_list_a_device_once(self):
        ring = device("AA:BB:CC:DD:EE:01", "EoS RING")
        lab = device("AA:BB:CC:DD:EE:02", "EoS LAB")
        found = self.scan([(ring, advert(-60)), (ring, advert(-58)), (lab, advert(-70)),
                           (ring, advert(-61))])
        self.assertEqual([d["address"] for d in found],
                         ["AA:BB:CC:DD:EE:01", "AA:BB:CC:DD:EE:02"])

    def test_other_devices_still_ignored(self):
        found = self.scan([(device("11:22:33:44:55:66", "Headphones"), advert(-40))])
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
