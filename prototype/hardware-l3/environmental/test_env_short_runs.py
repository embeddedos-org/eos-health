"""A cycling test always checks the device after its last cycle."""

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


class ShortRunTest(unittest.TestCase):
    def flex(self, n_cycles, connected):
        async def check(address, label):
            return {"label": label, "connected": connected, "battery": 90}
        with mock.patch.object(env, "ble_health_check", check), \
                mock.patch("builtins.input", return_value="y"), \
                contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(env.run_flex_fatigue_test(
                "health-lab", "AA:01", "EOS-LAB-TEST-0001", n_cycles))

    def test_dead_device_fails_a_run_below_1000_cycles(self):
        self.assertFalse(self.flex(500, connected=False)["passed"])

    def test_last_cycle_is_always_checked(self):
        for n, expected in ((500, [500]), (1000, [1000]), (2500, [1000, 2000, 2500])):
            with self.subTest(cycles=n):
                log = self.flex(n, connected=True)
                self.assertEqual([c["cycles"] for c in log["checkpoints"]], expected)
                self.assertTrue(log["passed"])

    def test_zero_cycles_is_rejected(self):
        run = mock.AsyncMock()
        argv = ["env_test_logger.py", "--test", "thermal", "--cycles", "0"]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(env, "async_main", run), \
                contextlib.redirect_stderr(io.StringIO()), \
                self.assertRaises(SystemExit) as caught:
            env.main()
        self.assertEqual(caught.exception.code, 2)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
