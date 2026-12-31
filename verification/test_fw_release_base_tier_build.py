"""eos_release.py builds the tier it was asked for."""

import contextlib
import io
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "firmware", "build-system"))

with contextlib.redirect_stdout(io.StringIO()):
    import eos_release  # noqa: E402  (prints a warning if cryptography is absent)


def configure_args(device, tier):
    """Return the CMake configure arguments build_firmware() uses."""
    failed = unittest.mock.Mock(returncode=1, stderr="stop after configure")
    with tempfile.TemporaryDirectory() as tmp, \
         unittest.mock.patch.object(eos_release, "BUILD_DIR", Path(tmp)), \
         unittest.mock.patch.object(eos_release.subprocess, "run", return_value=failed) as run, \
         contextlib.redirect_stdout(io.StringIO()):
        eos_release.build_firmware(device, tier, "1.0.0")
    return run.call_args_list[0][0][0]


class ReleaseTierTest(unittest.TestCase):
    def test_base_tier_is_passed(self):
        self.assertIn("-DEOS_RING_TIER=base", configure_args("health-ring", "base"))
        self.assertIn("-DEOS_LAB_TIER=base", configure_args("health-lab", "base"))

    def test_ultra_tier_is_passed(self):
        self.assertIn("-DEOS_RING_TIER=ultra", configure_args("health-ring", "ultra"))

    def test_single_tier_device_gets_no_tier(self):
        args = configure_args("health-key-ultra", "default")
        self.assertEqual([a for a in args if "_TIER=" in a], [])


if __name__ == "__main__":
    unittest.main()
