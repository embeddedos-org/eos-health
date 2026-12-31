"""ble_hardware_test.py exits non-zero when the device test did not pass."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ble_hardware_test as bht  # noqa: E402


class ExitStatusTest(unittest.TestCase):
    def exit_code(self, bleak, *argv):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)  # the report is written under the cwd
            try:
                with mock.patch.dict(sys.modules, {"bleak": bleak}), \
                        mock.patch.object(sys, "argv", ["ble_hardware_test.py", *argv]), \
                        contextlib.redirect_stdout(io.StringIO()):
                    bht.main()
            except SystemExit as e:
                return e.code
            finally:
                os.chdir(cwd)
        return 0

    def run_with_connect(self, connect_passes):
        async def connect(tester):
            tester.add_result("BLE Connect", connect_passes)
            return False   # stop after the connection step
        bleak = types.SimpleNamespace(BleakScanner=object)
        with mock.patch.object(bht.BLEHardwareTest, "connect", connect):
            return self.exit_code(bleak, "--addr", "AA:BB:CC:DD:EE:FF")

    def test_failed_device_test_exits_1(self):
        self.assertEqual(self.run_with_connect(False), 1)

    def test_passed_device_test_exits_0(self):
        self.assertEqual(self.run_with_connect(True), 0)

    def test_device_test_without_bleak_exits_1(self):
        self.assertEqual(self.exit_code(None, "--addr", "AA:BB:CC:DD:EE:FF"), 1)

    def test_manual_procedure_without_bleak_exits_0(self):
        self.assertEqual(self.exit_code(None), 0)


if __name__ == "__main__":
    unittest.main()
