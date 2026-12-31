"""Without bleak no survival check runs, so no environmental test passes."""

from __future__ import annotations

import asyncio
import contextlib
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import env_test_logger as env  # noqa: E402


class MissingBleakTest(unittest.TestCase):
    def test_no_test_passes_without_a_ble_check(self):
        tests = (env.run_ip68_test, env.run_drop_test, env.run_thermal_test,
                 env.run_flex_fatigue_test)
        for test in tests:
            # None in sys.modules makes "from bleak import ..." raise ImportError.
            with self.subTest(test=test.__name__), \
                    mock.patch.dict(sys.modules, {"bleak": None}), \
                    mock.patch("builtins.input", return_value="y"), \
                    contextlib.redirect_stdout(io.StringIO()):
                log = asyncio.run(test("health-lab", "AA:01", "EOS-LAB-TEST-0001"))
                self.assertFalse(log.get("passed"))


if __name__ == "__main__":
    unittest.main()
