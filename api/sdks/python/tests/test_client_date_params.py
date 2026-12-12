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


class TestDateParamsReachTheRequest(unittest.TestCase):
    """The formatter is only useful if the request path actually uses it.

    These go through the public resource methods and assert what lands in the
    query string at the requests boundary, so a regression that stops calling
    _date_params -- or calls it and discards the result -- is caught here even
    though TestDateParams above would still pass.
    """

    def setUp(self):
        self._real_requests = _client_mod.requests
        self._real_has = _client_mod.HAS_REQUESTS
        self.sent = []

        outer = self

        class _FakeResponse:
            status_code = 200
            headers = {}

            @staticmethod
            def json():
                return {}

        class _FakeRequests:
            @staticmethod
            def get(url, headers=None, params=None, timeout=None):
                outer.sent.append((url, dict(params or {})))
                return _FakeResponse()

        _client_mod.requests = _FakeRequests
        _client_mod.HAS_REQUESTS = True

    def tearDown(self):
        _client_mod.requests = self._real_requests
        _client_mod.HAS_REQUESTS = self._real_has

    def _client(self):
        return _client_mod.EosHealthClient(access_token="eos_at_test")

    def test_datetime_reaches_the_query_string_as_a_date(self):
        client = self._client()
        client.sleep.get(datetime(2026, 6, 1, 8, 30), datetime(2026, 6, 7, 23, 59, 59))
        url, params = self.sent[-1]
        self.assertTrue(url.endswith("/sleep"), url)
        self.assertEqual(params["start_date"], "2026-06-01")
        self.assertEqual(params["end_date"], "2026-06-07")

    def test_every_date_filtered_resource_sends_plain_dates(self):
        """Each resource builds its params separately, so check them all."""
        client = self._client()
        start = datetime(2026, 6, 1, 8, 30)
        end = datetime(2026, 6, 7, 23, 59, 59)
        calls = [
            client.heart_rate.get, client.heart_rate.summary, client.hrv.get,
            client.spo2.get, client.ecg.get, client.blood_pressure.get,
            client.hba1c.get, client.glucose.get, client.biomarkers.get,
            client.sleep.get, client.activity.get, client.recovery.get,
            client.stress.get,
        ]
        for call in calls:
            with self.subTest(call=call.__qualname__):
                self.sent.clear()
                call(start, end)
                _, params = self.sent[-1]
                self.assertEqual(params["start_date"], "2026-06-01")
                self.assertEqual(params["end_date"], "2026-06-07")


if __name__ == "__main__":
    unittest.main()
