#!/usr/bin/env python3
"""Runs flash_all_devices.sh under bash with stub J-Link / nRF / BlueZ tools."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "flash_all_devices.sh"
BASH = shutil.which("bash")


def _bash(cmd):
    return subprocess.run([BASH, "-c", cmd], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


@unittest.skipUnless(BASH, "bash not available")
class BleAdvertisementCheckTest(unittest.TestCase):
    """bluetoothctl "scan on" never exits by itself, so timeout always ends it."""

    def run_flash(self, advert_line):
        real_timeout = _bash("command -v timeout").stdout.strip()
        if not real_timeout:
            self.skipTest("timeout not available")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / "prototype" / "bring-up" / "jlink" / "flash_all_devices.sh"
            script.parent.mkdir(parents=True)
            # LF endings, whatever the checkout's autocrlf setting.
            script.write_bytes(SCRIPT.read_bytes().replace(b"\r\n", b"\n"))
            hex_file = root / "health-ring.hex"
            hex_file.write_text(":00000001FF\n")
            stubs = root / "stubs"
            stubs.mkdir()
            tools = {
                "nrfjprog": "echo nrfjprog \"$@\"",
                "JLinkExe": "cat >/dev/null",
                # Print the advertisement (if any), then keep scanning like the real tool.
                "bluetoothctl": f"echo '{advert_line}'; exec sleep 30",
                # Same exit status (124) as the real timeout, but 1 s instead of 10 s.
                "timeout": f"shift; exec '{real_timeout}' 1 \"$@\"",
            }
            for name, body in tools.items():
                (stubs / name).write_text(f"#!/bin/bash\n{body}\n", newline="\n")
            # Build PATH from $PWD: a "C:/..." entry would split at the colon.
            cmd = (f"cd '{root.as_posix()}' && chmod +x stubs/* && "
                   "PATH=\"$PWD/stubs:$PATH\" bash prototype/bring-up/jlink/flash_all_devices.sh "
                   "health-ring \"$PWD/health-ring.hex\" EOS-RING-001")
            return _bash(cmd)

    def test_device_seen_flash_completes_and_reports_advertising(self):
        result = self.run_flash("[NEW] Device AA:BB:CC:DD:EE:FF EOS-HEALTH-RING")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Device advertising:", result.stdout)
        self.assertIn("health-ring FLASH COMPLETE", result.stdout)

    def test_device_not_seen_warns_but_still_completes(self):
        result = self.run_flash("[NEW] Device 11:22:33:44:55:66 SomeHeadphones")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("BLE advertisement not detected", result.stdout)
        self.assertIn("health-ring FLASH COMPLETE", result.stdout)



class Bash32CompatibilityTest(unittest.TestCase):
    """macOS ships bash 3.2 as /bin/bash; CI runs bash 5 and would not notice.

    The script died at `declare -A DEVICE_MCU` on a Mac. Scan for bash-4-only
    syntax so a regression fails here rather than at a developer's bench.
    """

    BASH4_ONLY = {
        "declare -A": "associative arrays",
        "local -A": "associative arrays",
        "mapfile": "mapfile/readarray",
        "readarray": "mapfile/readarray",
        "${!": "indirect expansion or array key listing (bash 3.2 has only ${!name})",
        ",,}": "lower-case expansion",
        "^^}": "upper-case expansion",
        "|&": "pipe stderr shorthand",
    }

    def test_no_bash4_only_syntax(self):
        found = []
        for n, line in enumerate(SCRIPT.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#", 1)[0] if not line.lstrip().startswith("#!") else ""
            for token, what in self.BASH4_ONLY.items():
                if token in code:
                    found.append(f"line {n}: {what}: {line.strip()}")
        self.assertEqual(found, [], "bash-4-only syntax in flash_all_devices.sh")


if __name__ == "__main__":
    unittest.main()
