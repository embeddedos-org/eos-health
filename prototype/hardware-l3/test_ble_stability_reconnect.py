"""After a reconnect the stability test receives data again."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import struct
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ble_hardware_test as bht  # noqa: E402


class DroppingClient:
    """Sends one packet a second while subscribed; drops the link after minute 1."""

    def __init__(self):
        self.is_connected = True
        self.handler = None
        self.seq = 0
        self.minute = 0

    async def start_notify(self, uuid, handler):
        self.handler = handler

    async def stop_notify(self, uuid):
        self.handler = None

    async def connect(self):
        self.is_connected = True

    def run_minute(self):
        for _ in range(60):
            if self.handler:
                self.handler(None, struct.pack("<I", self.seq) + b"\x00" * 16)
            self.seq += 1
        self.minute += 1
        if self.minute == 1:
            self.is_connected = False
            self.handler = None      # subscriptions do not survive the connection


class ReconnectTest(unittest.TestCase):
    def test_packets_are_counted_after_a_reconnect(self):
        client = DroppingClient()
        clock = [1000.0]

        async def fake_sleep(seconds):
            clock[0] += seconds
            client.run_minute()

        test = bht.BLEHardwareTest("AA:BB:CC:DD:EE:FF", "health-ring")
        test.client = client
        with mock.patch.dict(sys.modules, {"bleak": types.SimpleNamespace(BleakClient=object)}), \
                mock.patch.object(bht.asyncio, "sleep", fake_sleep), \
                mock.patch.object(bht.time, "time", lambda: clock[0]), \
                contextlib.redirect_stdout(io.StringIO()):
            asyncio.run(test.test_connection_stability(duration_minutes=5))
        (result,) = test.results
        self.assertIn("reconnects=1", result["detail"])
        self.assertIn("packets=300", result["detail"])


if __name__ == "__main__":
    unittest.main()
