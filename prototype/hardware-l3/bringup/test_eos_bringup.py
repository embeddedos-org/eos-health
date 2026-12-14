"""Tests for eos_bringup.py
(run: python3 -m unittest discover -s prototype/hardware-l3/bringup)."""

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

import eos_bringup  # noqa: E402


def final_qc(*steps):
    """Run step_final_qc after the given (name, passed) steps; return the result."""
    result = eos_bringup.BringUpResult("health-ring", 1)
    result.serial_number = "EOS-RNG-TEST-0001"
    with contextlib.redirect_stdout(io.StringIO()):
        for name, passed in steps:
            result.add_step(name, passed)
        eos_bringup.step_final_qc(result)
    return result


class PpkiiSerialTest(unittest.TestCase):
    def ppkii_serial(self, device):
        from unittest import mock
        argv = ["eos_bringup.py", "--device", device, "--unit", "7", "--ppkii"]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(eos_bringup, "run_ppkii_profile") as run:
            eos_bringup.main()
        return run.call_args.args[1]

    def test_serial_uses_the_provisioning_device_code(self):
        self.assertEqual(self.ppkii_serial("health-ring"), "EOS-RNG-0007")
        self.assertEqual(self.ppkii_serial("health-band-neuro"), "EOS-BND-0007")
        self.assertEqual(self.ppkii_serial("health-key-ultra"), "EOS-KEY-0007")
        self.assertEqual(self.ppkii_serial("health-lab"), "EOS-LAB-0007")

    def test_provisioning_uses_the_same_device_code(self):
        result = eos_bringup.BringUpResult("health-ring", 7)
        with contextlib.redirect_stdout(io.StringIO()):
            eos_bringup.step_provisioning(result, eos_bringup.DEVICES["health-ring"], 7)
        self.assertTrue(result.serial_number.startswith("EOS-RNG-"))

    def test_ppkii_rejects_device_all_instead_of_labelling_it_unknown(self):
        """--device all is accepted by argparse but means nothing to the PPKII, which
        profiles one board in series with its battery. It must be rejected, not coerced
        into a serial (and a CSV filename) for a device that does not exist."""
        from unittest import mock
        argv = ["eos_bringup.py", "--device", "all", "--unit", "7", "--ppkii"]
        stderr = io.StringIO()
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(eos_bringup, "run_ppkii_profile") as run, \
             contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as caught:
                eos_bringup.main()
        self.assertEqual(caught.exception.code, 2)
        run.assert_not_called()
        self.assertIn("--ppkii", stderr.getvalue())

    def test_every_bring_up_device_has_a_serial_code(self):
        """The PPKII guard rejects anything missing from DEVICE_CODES, so a device added
        to DEVICES without a code would become un-profilable rather than mislabelled."""
        self.assertEqual(sorted(eos_bringup.DEVICE_CODES), sorted(eos_bringup.DEVICES))


class FinalQcTest(unittest.TestCase):
    def test_failed_step_fails_final_qc(self):
        result = final_qc(("J-Link SWD Connect", False), ("Flash Firmware", True))
        last = result.steps[-1]
        self.assertEqual(last["name"], "All Steps Passed")
        self.assertFalse(last["passed"])
        self.assertNotIn("ready for shipment", last["detail"])
        self.assertFalse(result.passed)

    def test_all_steps_passed(self):
        result = final_qc(("J-Link SWD Connect", True), ("Flash Firmware", True))
        last = result.steps[-1]
        self.assertTrue(last["passed"])
        self.assertIn("ready for shipment", last["detail"])
        self.assertTrue(result.passed)

    def test_saved_log_agrees_with_result(self):
        result = final_qc(("Power-On Check", False))
        data = result.to_dict()
        self.assertFalse(data["passed"])
        self.assertTrue(all(s["passed"] is False for s in data["steps"]))


class PpkiiHourlyAverageTest(unittest.TestCase):
    def test_hourly_average_covers_the_whole_hour(self):
        # 86,000 samples are 0.86 s at the 100 kHz the profiler states, so all
        # of them belong to the first hour's average.
        chunks = [[100.0] * 50000, [10.0] * 36000]

        class FakePPK2:
            def __init__(self, port): pass
            def get_modifiers(self): pass
            def set_source_voltage(self, mv): pass
            def use_source_meter(self): pass
            def start_measuring(self): pass
            def stop_measuring(self): pass
            def get_data(self): return b"x" if chunks else b""
            def get_samples(self, data): return chunks.pop(0), []

        module = types.ModuleType("ppk2_api.ppk2_api")
        module.PPK2_API = FakePPK2
        package = types.ModuleType("ppk2_api")
        package.ppk2_api = module
        # start, then (loop check, elapsed) pairs; the hour mark is hit at 3600.
        times = iter([0, 0, 1, 1, 3600, 7200])
        out = io.StringIO()
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)  # run_ppkii_profile writes its CSV under the cwd
            try:
                with mock.patch.dict(sys.modules, {"ppk2_api": package,
                                                   "ppk2_api.ppk2_api": module}), \
                     mock.patch("time.time", side_effect=lambda: next(times)), \
                     mock.patch("time.sleep"), \
                     contextlib.redirect_stdout(out):
                    eos_bringup.run_ppkii_profile("health-ring", "EOS-RNG-TEST-0001", 2)
            finally:
                os.chdir(cwd)
        hourly = [line.strip() for line in out.getvalue().splitlines() if "h: avg=" in line]
        self.assertEqual(hourly, ["1h: avg=62.3 µA"])


if __name__ == "__main__":
    unittest.main()
