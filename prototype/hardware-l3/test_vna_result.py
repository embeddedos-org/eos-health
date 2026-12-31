"""The antenna test passes only on a measured S11 within the limit."""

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


class VnaResultTest(unittest.TestCase):
    def exit_code(self, nanovna):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)  # the S11 CSV is written under the cwd
            try:
                with mock.patch.dict(sys.modules, {"nanovna": nanovna}), \
                        mock.patch.object(sys, "argv", ["ble_hardware_test.py", "--vna"]), \
                        contextlib.redirect_stdout(io.StringIO()):
                    bht.main()
            except SystemExit as e:
                return e.code
            finally:
                os.chdir(cwd)
        return 0

    def with_s11(self, db):
        vna = mock.Mock(frequencies=[2.40e9, 2.44e9, 2.48e9], s11_db=[-5.0, db, -5.0])
        return types.SimpleNamespace(NanoVNA=lambda port: vna)

    def test_missing_library_is_not_a_pass(self):
        self.assertEqual(self.exit_code(None), 1)

    def test_s11_out_of_spec_exits_1(self):
        self.assertEqual(self.exit_code(self.with_s11(-6.0)), 1)

    def test_s11_in_spec_exits_0(self):
        self.assertEqual(self.exit_code(self.with_s11(-14.0)), 0)


if __name__ == "__main__":
    unittest.main()
