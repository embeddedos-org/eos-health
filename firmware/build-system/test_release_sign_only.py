"""--sign-only never builds (run: python3 -m unittest discover -s firmware/build-system)."""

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

with contextlib.redirect_stdout(io.StringIO()):
    import eos_release  # noqa: E402  (prints a warning if cryptography is absent)


class SignOnlyTest(unittest.TestCase):
    def test_sign_only_without_bin_is_refused_instead_of_building(self):
        argv = ["eos_release.py", "--device", "health-lab", "--tier", "ultra",
                "--version", "1.0.0", "--sign-only"]
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(eos_release, "BUILD_DIR", Path(tmp) / "build"), \
                mock.patch.object(eos_release, "RELEASE_DIR", Path(tmp) / "release"), \
                mock.patch.object(eos_release, "KEYS_DIR", Path(tmp) / "keys"), \
                mock.patch.object(eos_release.subprocess, "run") as run, \
                mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as cm:
                eos_release.main()
        self.assertEqual(cm.exception.code, 2)
        self.assertIn("--sign-only needs --bin", err.getvalue())
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
