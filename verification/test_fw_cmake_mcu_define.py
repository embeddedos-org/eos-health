"""The firmware build defines the MCU macro of the selected device."""

import os
import shutil
import subprocess
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAKELISTS = os.path.join(REPO, "firmware", "build-system", "CMakeLists.txt")


def definitions(device, tier):
    """Run the device selection and compile definitions without a toolchain."""
    with open(CMAKELISTS, encoding="utf-8") as f:
        text = f.read()
    select = text[text.index("# ─── Device-specific"):text.index("# ─── Compiler flags")]
    defines = text[text.index("# ─── Compile definitions"):text.index("# ─── Include paths")]
    script = ("function(add_compile_definitions)\n  message(\"defs=${ARGN}\")\nendfunction()\n"
              + select + defines)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "defs.cmake")
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        run = subprocess.run(["cmake", f"-DEOS_DEVICE={device}", f"-DEOS_RING_TIER={tier}",
                              f"-DEOS_LAB_TIER={tier}", "-P", path],
                             capture_output=True, text=True)
    line = next(l for l in run.stderr.splitlines() if l.startswith("defs="))
    return line[len("defs="):].split(";")


@unittest.skipUnless(shutil.which("cmake"), "cmake not installed")
class McuDefineTest(unittest.TestCase):
    def test_base_tier_is_nrf52833(self):
        for device in ("health-ring", "health-lab"):
            defs = definitions(device, "base")
            self.assertIn("NRF52833_XXAA", defs)
            self.assertNotIn("NRF52840_XXAA", defs)

    def test_other_builds_are_nrf52840(self):
        for device, tier in (("health-ring", "ultra"), ("health-key-ultra", "ultra")):
            defs = definitions(device, tier)
            self.assertIn("NRF52840_XXAA", defs)
            self.assertNotIn("NRF52833_XXAA", defs)


if __name__ == "__main__":
    unittest.main()
