"""The SBOM's web backend versions must match apps/web/pnpm-lock.yaml."""

import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SBOM = ROOT / "regulatory" / "sbom" / "CYCLONEDX_SBOM.json"
LOCK = ROOT / "apps" / "web" / "pnpm-lock.yaml"


def locked_versions():
    """Direct dependency name -> resolved version, from the lockfile's importers."""
    text = LOCK.read_text(encoding="utf-8")
    importers = text[text.index("\nimporters:"):text.index("\npackages:")]
    found = re.findall(
        r"\n      '?([^\s':]+)'?:\n        specifier: \S+\n        version: ([^\s(]+)",
        importers)
    return dict(found)


class SbomWebVersionsTest(unittest.TestCase):
    def test_cloud_backend_components_match_the_lockfile(self):
        locked = locked_versions()
        components = [c for c in json.loads(SBOM.read_text(encoding="utf-8"))["components"]
                      if "cloud-backend" in c.get("devices", [])]
        self.assertTrue(components)
        for component in components:
            with self.subTest(component=component["name"]):
                self.assertIn("purl", component)
                name, version = unquote(component["purl"])[len("pkg:npm/"):].rsplit("@", 1)
                self.assertEqual(version, locked.get(name))
                self.assertEqual(component["version"], version)


if __name__ == "__main__":
    unittest.main()
