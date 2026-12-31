"""Physical steps are recorded only when the operator confirms them."""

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

TESTS = (env.run_ip68_test, env.run_drop_test, env.run_thermal_test,
         env.run_flex_fatigue_test)


async def reachable(address, label):
    return {"label": label, "connected": True, "battery": 90, "firmware": "test"}


class OperatorConfirmationTest(unittest.TestCase):
    def run_test(self, test, answers):
        with mock.patch.object(env, "ble_health_check", reachable), \
                mock.patch("builtins.input", side_effect=answers), \
                contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(test("health-lab", "AA:01", "EOS-LAB-TEST-0001"))

    def test_nobody_answers(self):
        for test in TESTS:
            with self.subTest(test=test.__name__):
                self.assertFalse(self.run_test(test, EOFError)["passed"])

    def test_all_confirmed(self):
        for test in TESTS:
            with self.subTest(test=test.__name__):
                self.assertTrue(self.run_test(test, lambda prompt: "y")["passed"])

    def test_visible_damage_stops_and_fails_the_drop_test(self):
        log = self.run_test(env.run_drop_test, ["y", "y", "n"])
        self.assertFalse(log["passed"])
        self.assertEqual([d["visual_ok"] for d in log["drop_results"]], [True, True, False])


if __name__ == "__main__":
    unittest.main()
