#!/usr/bin/env python3
"""MAG-001 scope in verification/static_analysis.py must not depend on the
name of the folder the repository is checked out into."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import static_analysis as sa  # noqa: E402

CODE = "void f(void) {\n    uint32_t uuid = 0x1234ABCD;\n}\n"


class MagicNumberScopeTest(unittest.TestCase):
    def mag_files(self, rel_paths):
        """Analyse files under <tmp>/eos-health/firmware; return names flagged MAG-001."""
        sa.ISSUES.clear()
        with tempfile.TemporaryDirectory() as tmp:
            fw_root = Path(tmp) / "eos-health" / "firmware"
            with mock.patch.object(sa, "FIRMWARE_ROOT", fw_root):
                for rel in rel_paths:
                    p = fw_root / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(CODE, encoding="utf-8")
                    sa.analyze_file(p)
        return sorted(i["file"] for i in sa.ISSUES if i["rule"] == "MAG-001")

    def test_shared_non_algorithm_file_not_flagged(self):
        self.assertEqual(self.mag_files(["shared/ble-stack/ble_manager.c"]), [])

    def test_algorithm_and_device_files_still_flagged(self):
        flagged = self.mag_files(["shared/health-algorithms/spo2.c",
                                  "health-ring/src/main.c",
                                  "shared/power/power_manager.c"])
        self.assertEqual(flagged, ["main.c", "spo2.c"])


if __name__ == "__main__":
    unittest.main()
