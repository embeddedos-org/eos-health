"""Every script command in the flashing walkthrough must exist and accept its flags."""

import re
import shlex
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WALKTHROUGH = Path(__file__).with_name("PRODUCTION_FLASHING_WALKTHROUGH.md")


def documented_commands():
    """Yield (script path, arguments) for each repository script in a bash block."""
    text = WALKTHROUGH.read_text(encoding="utf-8")
    for block in re.findall(r"```bash\n(.*?)```", text, re.S):
        cwd = ROOT
        for line in block.replace("\\\n", " ").splitlines():
            words = shlex.split(line.lstrip("$ "))
            if not words:
                continue
            if words[0] == "cd":
                cwd = ROOT / words[1].split("eos-health/", 1)[1]
            elif words[0] == "python3":
                yield ROOT / words[1], words[2:]
            elif words[0].startswith("./"):
                yield cwd / words[0], words[1:]


class WalkthroughCommandsTest(unittest.TestCase):
    def test_scripts_exist_and_accept_the_documented_flags(self):
        commands = list(documented_commands())
        self.assertGreaterEqual(len(commands), 5)
        for script, args in commands:
            with self.subTest(script=script.name, args=args):
                self.assertTrue(script.is_file(), f"{script} does not exist")
                source = script.read_text(encoding="utf-8")
                if script.suffix == ".sh":
                    # flash_all_devices.sh takes positional arguments only.
                    accepted = set()
                else:
                    accepted = set(re.findall(r'add_argument\(\s*"(--[\w-]+)"', source))
                unknown = {a for a in args if a.startswith("--")} - accepted
                self.assertEqual(unknown, set())


if __name__ == "__main__":
    unittest.main()
