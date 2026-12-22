"""HEALTH-RING must not present default blood-pressure constants as calibrated."""

import os
import re
import unittest

FIRMWARE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "firmware")


def read(*parts):
    with open(os.path.join(FIRMWARE, *parts), encoding="utf-8") as f:
        return f.read()


class RingBpCalibrationTest(unittest.TestCase):
    def test_defaults_are_not_marked_valid(self):
        ring = read("health-ring", "src", "main", "main.c")
        algorithm = read("shared", "health-algorithms", "blood-pressure", "bp_algorithm.c")
        defaults = {k.lower(): float(v) for k, v in re.findall(
            r"DEFAULT_([ABC]_[SD]) = (-?[\d.e]+)f", algorithm)}
        self.assertEqual(len(defaults), 6)

        for block in re.findall(r"bp_calibration_t \w+ = \{(.*?)\};", ring, re.S):
            given = {k: float(v) for k, v in re.findall(r"\.([abc]_[sd]) = (-?[\d.e]+)f", block)}
            self.assertFalse("valid = true" in block and given == defaults,
                             "the population defaults are passed as a user calibration")
        self.assertIn("bp_algorithm_init(", ring)


if __name__ == "__main__":
    unittest.main()
