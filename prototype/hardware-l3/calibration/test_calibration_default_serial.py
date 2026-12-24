"""Tests for factory_calibration's default serial number
(run: python3 -m unittest discover -s prototype/hardware-l3/calibration)."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import factory_calibration as fc  # noqa: E402


class DefaultSerialTest(unittest.TestCase):
    def serial_for(self, device):
        """Run async_main without --serial and return the serial it calibrates."""
        seen = []

        async def fake_run_calibration(device_type, address, serial, full):
            seen.append(serial)
            return {"passed": False}

        args = argparse.Namespace(report=False, label=False, verify=False, serial=None,
                                  device=device, addr=None, unit=7, full=False)
        with mock.patch.object(fc, "run_calibration", fake_run_calibration), \
                contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit):
            asyncio.run(fc.async_main(args))
        (serial,) = seen
        return serial

    def test_serial_carries_the_device_code(self):
        for device, code in (("health-key-ultra", "KEY"), ("health-band-neuro", "BND"),
                             ("health-ring", "RNG"), ("health-lab", "LAB")):
            with self.subTest(device=device):
                self.assertRegex(self.serial_for(device), rf"^EOS-{code}-\d{{8}}-0007$")

    def test_same_unit_of_different_devices_gets_different_serials(self):
        # register_unit() uses INSERT OR REPLACE on a UNIQUE serial, so a
        # shared serial made one device's unit overwrite another's.
        serials = {self.serial_for(d) for d in
                   ("health-key-ultra", "health-band-neuro", "health-ring", "health-lab")}
        self.assertEqual(len(serials), 4)


if __name__ == "__main__":
    unittest.main()
