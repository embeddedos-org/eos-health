"""HealthMonitor must refuse readings no sensor can have measured on a person."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from healthkey_desktop.health_monitor import HealthMonitor


class ReadingRangeTest(unittest.TestCase):
    def test_impossible_readings_are_refused(self):
        for reading in ((0, 98, 36.6), (72, 0, 36.6), (72, 0.98, 36.6), (72, 150, 36.6),
                        (72, 98, 98.6), (float("nan"), 98, 36.6)):
            with self.subTest(reading=reading):
                monitor = HealthMonitor()
                with self.assertRaises(ValueError):
                    monitor.add_reading(*reading)
                self.assertIsNone(monitor.get_latest())

    def test_limits_are_accepted(self):
        monitor = HealthMonitor()
        monitor.add_reading(20, 50, 30.0)
        monitor.add_reading(300, 100, 45.0)
        self.assertEqual(len(monitor.get_history()), 2)


if __name__ == "__main__":
    unittest.main()
