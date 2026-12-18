"""Regression test: the documented `from eos_health import EosHealthClient` must work."""

import os
import subprocess
import sys
import unittest

_SDK_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


class TestPackageImport(unittest.TestCase):
    def test_quick_start_import(self):
        # Fresh interpreter, so other tests' sys.modules entries cannot hide a failure.
        code = ("import sys; sys.path.insert(0, sys.argv[1]); "
                "import eos_health; "
                "from eos_health import EosHealthClient, EosHealthError; "
                "missing = [n for n in eos_health.__all__ if not hasattr(eos_health, n)]; "
                "assert not missing, missing")
        result = subprocess.run([sys.executable, "-c", code, _SDK_ROOT],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
