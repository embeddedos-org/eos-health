"""A failed SoftDevice or bootloader write stops the flash script."""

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

    def check_component(self, hex_path, message):
        self.hex_file(hex_path)
        app = self.hex_file("app.hex")
        self.stub("nrfjprog", 'echo "$@" >> "$NRFJPROG_LOG"\n'
                  f'case "$*" in *{Path(hex_path).name}*) echo "ERROR: write failed"; exit 1;; esac')
        code, out, calls = self.flash("health-ring", app, "EOS-RNG-TEST-0001")
        self.assertEqual(code, 1, out)
        self.assertIn(message, out)
        self.assertNotIn("FLASH COMPLETE", out)
        self.assertNotIn("app.hex", calls)

    def test_failed_softdevice_write(self):
        self.check_component("firmware/softdevice/s140_nrf52_7.3.0_softdevice.hex",
                             "SoftDevice flash failed")

    def test_failed_bootloader_write(self):
        self.check_component("firmware/bootloader/mcuboot_health-ring.hex",
                             "Bootloader flash failed")

    def test_missing_components_are_still_tolerated(self):
        code, out, _ = self.flash("health-ring", self.hex_file("app.hex"), "EOS-RNG-TEST-0001")
        self.assertEqual(code, 0, out)
        self.assertIn("SoftDevice not found", out)
        self.assertIn("FLASH COMPLETE", out)


if __name__ == "__main__":
    unittest.main()
