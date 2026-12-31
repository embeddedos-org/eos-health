"""ble_commissioning.py exits 1 when a device check failed or could not run."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ble_commissioning as bc  # noqa: E402

RING = {"address": "AA:01", "name": "EoS RING"}
LAB = {"address": "AA:02", "name": "EoS LAB"}


class ExitStatusTest(unittest.TestCase):
    def exit_code(self, *argv, results=(), devices=(), bleak=True):
        outcomes = [{"passed": p} for p in results]
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)  # the validation report is written under the cwd
            try:
                with mock.patch.object(bc, "BLEAK_AVAILABLE", bleak), \
                        mock.patch.object(bc, "scan_for_eos_devices",
                                          mock.AsyncMock(return_value=list(devices))), \
                        mock.patch.object(bc, "validate_gatt_profile",
                                          mock.AsyncMock(side_effect=outcomes)), \
                        mock.patch.object(bc, "test_connection_stability",
                                          mock.AsyncMock(side_effect=outcomes)), \
                        mock.patch.object(sys, "argv", ["ble_commissioning.py", *argv]), \
                        contextlib.redirect_stdout(io.StringIO()):
                    bc.main()
            except SystemExit as e:
                return e.code
            finally:
                os.chdir(cwd)
        return 0

    def test_validate(self):
        self.assertEqual(self.exit_code("validate", "AA:01", results=[False]), 1)
        self.assertEqual(self.exit_code("validate", "AA:01", results=[True]), 0)

    def test_stability(self):
        self.assertEqual(self.exit_code("stability", "AA:01", results=[False]), 1)
        self.assertEqual(self.exit_code("stability", "AA:01", results=[True]), 0)

    def test_all(self):
        both = (RING, LAB)
        self.assertEqual(self.exit_code("all", devices=both, results=[False, True]), 1)
        self.assertEqual(self.exit_code("all", devices=both, results=[True, True]), 0)
        self.assertEqual(self.exit_code("all"), 1, "no device was validated")

    def test_without_bleak(self):
        self.assertEqual(self.exit_code("validate", "AA:01", bleak=False), 1)
        self.assertEqual(self.exit_code("vna", bleak=False), 0)


if __name__ == "__main__":
    unittest.main()
