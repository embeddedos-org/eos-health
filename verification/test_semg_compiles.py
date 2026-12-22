#!/usr/bin/env python3
"""semg_algorithm.c must declare its static functions before it calls them."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import host_c  # noqa: E402

HARNESS = r"""
int main(void) { semg_algorithm_init(); printf("ok\n"); return 0; }
"""


class SemgCompilesTest(unittest.TestCase):
    def test_compiles_without_prototypes_from_the_header(self):
        out = host_c.run("semg_algorithm.c", HARNESS, semg_prototypes=False)
        self.assertEqual(out, ["ok"])


if __name__ == "__main__":
    unittest.main()
