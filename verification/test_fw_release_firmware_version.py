"""The version given to eos_release.py is the one compiled into the firmware."""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_SYSTEM = os.path.join(REPO, "firmware", "build-system")
sys.path.insert(0, BUILD_SYSTEM)

with contextlib.redirect_stdout(io.StringIO()):
    import eos_release  # noqa: E402  (prints a warning if cryptography is absent)


def cmake_version_parts(*args):
    """Run the version section of CMakeLists.txt; return (exit code, output)."""
    with open(os.path.join(BUILD_SYSTEM, "CMakeLists.txt"), encoding="utf-8") as f:
        text = f.read()
    section = text[text.index("# Firmware version"):text.index("# Build type")]
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "version.cmake"
        script.write_text(section + "message(\"parts=${EOS_FW_VERSION_MAJOR},"
                          "${EOS_FW_VERSION_MINOR},${EOS_FW_VERSION_PATCH}\")\n")
        run = subprocess.run(["cmake", *args, "-P", str(script)], capture_output=True, text=True)
    return run.returncode, run.stderr


class ReleaseVersionTest(unittest.TestCase):
    def test_release_tool_passes_the_version(self):
        failed = unittest.mock.Mock(returncode=1, stderr="stop after configure")
        with tempfile.TemporaryDirectory() as tmp, \
             unittest.mock.patch.object(eos_release, "BUILD_DIR", Path(tmp)), \
             unittest.mock.patch.object(eos_release.subprocess, "run", return_value=failed) as run, \
             contextlib.redirect_stdout(io.StringIO()):
            eos_release.build_firmware("health-ring", "ultra", "2.1.0")
        self.assertIn("-DEOS_FW_VERSION=2.1.0", run.call_args_list[0][0][0])

    @unittest.skipUnless(shutil.which("cmake"), "cmake not installed")
    def test_cmake_uses_the_version(self):
        self.assertIn("parts=2,1,30", cmake_version_parts("-DEOS_FW_VERSION=2.1.30")[1])
        self.assertIn("parts=1,0,0", cmake_version_parts()[1])

    @unittest.skipUnless(shutil.which("cmake"), "cmake not installed")
    def test_cmake_refuses_a_malformed_version(self):
        self.assertNotEqual(cmake_version_parts("-DEOS_FW_VERSION=2.1")[0], 0)


if __name__ == "__main__":
    unittest.main()
