"""Tests for env_test_logger's default serial number
(run: python3 -m unittest discover -s prototype/hardware-l3/environmental)."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import env_test_logger  # noqa: E402


class DefaultSerialTest(unittest.TestCase):
    def serial_for(self, device):
        """Run async_main without --serial and return the serial it tests."""
        seen = []

        async def fake_ip68_test(device_type, address, unit_serial):
            seen.append(unit_serial)
            return {"serial": unit_serial, "test": "IP68", "passed": True}

        args = argparse.Namespace(test="ip68", device=device, addr=None, serial=None,
                                  cycles=None, report=False)
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(env_test_logger, "LOG_DIR", Path(tmp)), \
                mock.patch.object(env_test_logger, "run_ip68_test", fake_ip68_test), \
                contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit):
            asyncio.run(env_test_logger.async_main(args))
        (serial,) = seen
        return serial

    def test_serial_carries_the_device_code(self):
        for device, code in (("health-key-ultra", "KEY"), ("health-band-neuro", "BND"),
                             ("health-ring", "RNG"), ("health-lab", "LAB")):
            with self.subTest(device=device):
                self.assertRegex(self.serial_for(device), rf"^EOS-{code}-\d{{8}}-0001$")


if __name__ == "__main__":
    unittest.main()
