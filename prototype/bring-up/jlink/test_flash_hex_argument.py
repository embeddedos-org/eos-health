"""A firmware path that does not exist is an error, not another build."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "flash_all_devices.sh"


@unittest.skipUnless(shutil.which("bash"), "bash not available")
class FlashScriptTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        script = self.root / "prototype" / "bring-up" / "jlink" / "flash_all_devices.sh"
        script.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, script)
        self.script = script
        self.calls = self.root / "nrfjprog.log"
        self.stubs = self.root / "stubs"
        self.stubs.mkdir()
        self.stub("nrfjprog", 'echo "$@" >> "$NRFJPROG_LOG"')
        self.stub("JLinkExe", "cat >/dev/null")
        self.stub("bluetoothctl", "echo EOS-HEALTH")
        self.stub("timeout", 'shift; exec "$@"')
        self.stub("sleep", ":")

    def stub(self, name, body):
        path = self.stubs / name
        path.write_text(f"#!/bin/bash\n{body}\n", encoding="utf-8")
        path.chmod(0o755)

    def hex_file(self, relative):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(":00000001FF\n", encoding="utf-8")
        return path

    def flash(self, *args):
        env = {**os.environ, "PATH": f"{self.stubs}{os.pathsep}{os.environ['PATH']}",
               "NRFJPROG_LOG": str(self.calls)}
        result = subprocess.run(["bash", str(self.script), *map(str, args)], env=env,
                                capture_output=True, text=True, encoding="utf-8")
        calls = self.calls.read_text(encoding="utf-8") if self.calls.exists() else ""
        return result.returncode, result.stdout + result.stderr, calls

    def test_wrong_path_is_refused_before_the_erase(self):
        self.hex_file("firmware/build/health-ring-v0.9.0.hex")
        code, out, calls = self.flash("health-ring", self.root / "health-ring-v1.0.0.hex")
        self.assertEqual(code, 1, out)
        self.assertIn("Firmware file not found", out)
        self.assertEqual(calls, "")

    def test_latest_build_is_used_when_no_path_is_given(self):
        self.hex_file("firmware/build/health-ring-v0.9.0.hex")
        self.hex_file("firmware/build/health-ring-v0.10.0.hex")
        code, out, calls = self.flash("health-ring")
        self.assertEqual(code, 0, out)
        self.assertIn("health-ring-v0.10.0.hex", calls)
        self.assertNotIn("health-ring-v0.9.0.hex", calls)


if __name__ == "__main__":
    unittest.main()
