"""Dropped links count as reconnections in the stability test."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ble_commissioning as bc  # noqa: E402


class StabilityTest(unittest.TestCase):
    def run_stability(self, link_seconds, minutes=2):
        """Run against a link that drops cleanly every link_seconds."""
        clock = [0.0]

        class Client:
            def __init__(self, address, timeout):
                pass

            async def __aenter__(self):
                self.opened = clock[0]
                current.append(self)
                return self

            async def __aexit__(self, *exc):
                self.handler = None
                return False

            @property
            def is_connected(self):
                return clock[0] - self.opened < link_seconds

            async def start_notify(self, uuid, handler):
                self.handler = handler

        current = []

        async def fake_sleep(seconds):
            for _ in range(int(seconds * 26)):
                if current and current[-1].handler:
                    current[-1].handler(None, b"")
            clock[0] += seconds

        with mock.patch.object(bc, "BleakClient", Client, create=True), \
                mock.patch.object(bc.asyncio, "sleep", fake_sleep), \
                mock.patch.object(bc.time, "time", lambda: clock[0]), \
                contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(bc.test_connection_stability("AA:01", minutes))

    def test_clean_drops_are_counted_and_fail_the_limit(self):
        result = self.run_stability(link_seconds=20)
        self.assertGreater(result["reconnections"], 3)
        self.assertFalse(result["passed"])

    def test_stable_link_has_no_reconnections(self):
        result = self.run_stability(link_seconds=10_000)
        self.assertEqual(result["reconnections"], 0)
        self.assertTrue(result["passed"])


if __name__ == "__main__":
    unittest.main()
