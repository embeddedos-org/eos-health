""""all" does not write one image and serial to four products."""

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

    def test_firmware_or_serial_with_all_is_refused(self):
        for args in ((self.hex_file("health-ring.hex"),), ("", "EOS-RNG-TEST-0001")):
            with self.subTest(args=args):
                code, out, calls = self.flash("all", *args)
                self.assertEqual(code, 1, out)
                self.assertIn("'all' takes no firmware file or serial number", out)
                self.assertEqual(calls, "")

    def test_all_flashes_each_product_with_its_own_build(self):
        devices = ("health-key-ultra", "health-band-neuro", "health-ring", "health-lab")
        for device in devices:
            self.hex_file(f"firmware/build/{device}-v1.0.0.hex")
        code, out, calls = self.flash("all")
        self.assertEqual(code, 0, out)
        for device in devices:
            self.assertIn(f"{device}-v1.0.0.hex", calls)


if __name__ == "__main__":
    unittest.main()
