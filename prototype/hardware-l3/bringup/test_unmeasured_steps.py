"""A bring-up step that did nothing is not recorded as passed (#158)."""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import eos_bringup  # noqa: E402


class UnmeasuredStepsTest(unittest.TestCase):
    def bring_up(self, device, build_firmware=False):
        """Run a bring-up with no pylink and no nrfjprog; return result and output."""
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            if build_firmware:
                fw = root / eos_bringup.DEVICES[device]["firmware"]
                fw.parent.mkdir(parents=True)
                fw.write_text(":00000001FF\n")
            with mock.patch.dict(sys.modules, {"pylink": None}), \
                    mock.patch.object(eos_bringup.subprocess, "run",
                                      side_effect=FileNotFoundError), \
                    contextlib.redirect_stdout(out):
                result = eos_bringup.run_bringup(device, 1, eos_root=root)
        return result, out.getvalue()

    def test_nothing_measured_means_nothing_passed(self):
        for device in eos_bringup.DEVICES:
            for built in (False, True):
                with self.subTest(device=device, built=built):
                    result, out = self.bring_up(device, built)
                    self.assertEqual([s["name"] for s in result.steps if s["passed"]], [])
                    self.assertFalse(result.passed)
                    self.assertNotIn("ready for shipment", out)

    def test_log_does_not_claim_readback_protection(self):
        result, _ = self.bring_up("health-ring")
        (step,) = [s for s in result.steps if s["name"] == "APPROTECT Enabled"]
        self.assertFalse(step["passed"])
        self.assertIn("NOT RUN", step["detail"])

    def test_real_flash_result_is_still_recorded(self):
        result = eos_bringup.BringUpResult("health-ring", 1)
        cfg = eos_bringup.DEVICES["health-ring"]
        with tempfile.TemporaryDirectory() as tmp:
            fw = Path(tmp) / cfg["firmware"]
            fw.parent.mkdir(parents=True)
            fw.write_text(":00000001FF\n")
            done = mock.Mock(returncode=0, stderr="")
            with mock.patch.object(eos_bringup.subprocess, "run", return_value=done), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(eos_bringup.step_flash_firmware(result, cfg, Path(tmp)))
        self.assertTrue(result.steps[-1]["passed"])


if __name__ == "__main__":
    unittest.main()
