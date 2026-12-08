"""Regression test: _date_params must send start_date/end_date as YYYY-MM-DD."""

import importlib.util
import os
import sys
import unittest
from datetime import date, datetime

# Load modules directly to avoid __init__.py pulling optional deps.
_SDK = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "eos_health"))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_SDK, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_exc_mod = _load("eos_health.exceptions", "exceptions.py")
_client_mod = _load("eos_health.client", "client.py")

_date_params = _client_mod._date_params


class TestDateParams(unittest.TestCase):
    """The OpenAPI spec declares start_date/end_date as `format: date`."""

    def test_datetime_is_sent_as_date(self):
        params = _date_params(datetime(2026, 6, 1, 8, 30), datetime(2026, 6, 7, 23, 59, 59))
        self.assertEqual(params, {"start_date": "2026-06-01", "end_date": "2026-06-07"})

    def test_date_is_unchanged(self):
        params = _date_params(date(2026, 6, 1), date(2026, 6, 7))
        self.assertEqual(params, {"start_date": "2026-06-01", "end_date": "2026-06-07"})

    def test_string_is_unchanged(self):
        params = _date_params("2026-06-01", "2026-06-07")
        self.assertEqual(params, {"start_date": "2026-06-01", "end_date": "2026-06-07"})

    def test_omitted_dates_are_not_sent(self):
        self.assertEqual(_date_params(), {})


if __name__ == "__main__":
    unittest.main()
