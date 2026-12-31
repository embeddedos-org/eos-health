"""check_alerts() must use both ends of the normal temperature range."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from healthkey_desktop.health_monitor import HealthMonitor


class TemperatureAlertTest(unittest.TestCase):
    def alerts(self, temp):
        monitor = HealthMonitor()
        monitor.add_reading(hr=72, spo2=98, temp=temp)
        return [(a["type"], a["value"]) for a in monitor.check_alerts()]

    def test_below_range(self):
        self.assertEqual(self.alerts(33.0), [("low_temperature", 33.0)])

    def test_range_ends_are_normal(self):
        self.assertEqual(self.alerts(36.1), [])
        self.assertEqual(self.alerts(37.2), [])

    def test_above_range(self):
        self.assertEqual(self.alerts(38.5), [("fever", 38.5)])


if __name__ == "__main__":
    unittest.main()
