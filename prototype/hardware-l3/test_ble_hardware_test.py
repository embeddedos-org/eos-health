"""Tests for prototype/hardware-l3/ble_hardware_test.py (no BLE hardware needed)."""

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


class ConnectionStabilityPdrTest(unittest.TestCase):
    """Packet delivery ratio = received / (received + lost)."""

    def run_stability(self, seqs):
        """Deliver packets with the given sequence numbers during a 1-minute run."""
        clock = [1000.0]
        handlers = []

        async def start_notify(uuid, handler):
            handlers.append(handler)

        async def fake_sleep(seconds):
            for seq in seqs:
                handlers[0](None, struct.pack("<I", seq) + b"\x00" * 16)
            clock[0] += seconds

        client = mock.Mock(is_connected=True)
        client.start_notify = start_notify
        client.stop_notify = mock.AsyncMock()

        test = bht.BLEHardwareTest("AA:BB:CC:DD:EE:FF", "health-ring")
        test.client = client
        fake_bleak = types.SimpleNamespace(BleakClient=object)
        with mock.patch.dict(sys.modules, {"bleak": fake_bleak}), \
                mock.patch.object(bht.asyncio, "sleep", fake_sleep), \
                mock.patch.object(bht.time, "time", lambda: clock[0]), \
                contextlib.redirect_stdout(io.StringIO()):
            asyncio.run(test.test_connection_stability(duration_minutes=1))
        (result,) = [r for r in test.results if r["name"] == "Connection Stability"]
        return result

    def test_one_percent_loss_meets_99_percent_spec(self):
        # 990 received, 10 lost (seq 500-509 missing): PDR is exactly 99.0 %.
        seqs = [s for s in range(1000) if not 500 <= s < 510]
        result = self.run_stability(seqs)
        self.assertIn("PDR=99.0%", result["detail"])
        self.assertTrue(result["passed"], result["detail"])

    def test_half_lost_reports_fifty_percent(self):
        result = self.run_stability(list(range(0, 200, 2)))  # 100 received, 99 lost
        self.assertIn("PDR=50.3%", result["detail"])
        self.assertFalse(result["passed"])

    def test_no_packets_received_fails(self):
        result = self.run_stability([])
        self.assertIn("PDR=0.0%", result["detail"])
        self.assertFalse(result["passed"])


if __name__ == "__main__":
    unittest.main()
