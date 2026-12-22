"""Regression test: setup.py must run from a clean checkout."""

import importlib.util
import os
import subprocess
import sys
import unittest

_SDK_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


@unittest.skipUnless(importlib.util.find_spec("setuptools"), "setuptools is not installed")
class TestSetupMetadata(unittest.TestCase):
    def test_setup_py_reports_its_name(self):
        result = subprocess.run([sys.executable, "setup.py", "--name"], cwd=_SDK_ROOT,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1], "eos-health")


if __name__ == "__main__":
    unittest.main()
