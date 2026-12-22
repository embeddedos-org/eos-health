"""Regression test: ecg.waveform() must return csv and edf downloads."""

import importlib.util
import os
import sys
import unittest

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

EosHealthClient = _client_mod.EosHealthClient


class FakeResponse:
    status_code = 200
    headers = {}

    def __init__(self, content):
        self.content = content

    def json(self):
        import json
        return json.loads(self.content)


class FakeRequests:
    def __init__(self, content):
        self.content = content
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return FakeResponse(self.content)


class TestEcgWaveformFormats(unittest.TestCase):
    def setUp(self):
        self._saved = (getattr(_client_mod, "requests", None), _client_mod.HAS_REQUESTS)
        _client_mod.HAS_REQUESTS = True

    def tearDown(self):
        _client_mod.requests, _client_mod.HAS_REQUESTS = self._saved

    def _waveform(self, content, *args):
        self.fake = _client_mod.requests = FakeRequests(content)
        return EosHealthClient(access_token="t").ecg.waveform("rec_1", *args)

    def test_csv_and_edf_return_the_raw_bytes(self):
        for fmt, body in (("csv", b"t,lead_i\n0,12\n"), ("edf", b"0       \xff\x00")):
            self.assertEqual(self._waveform(body, fmt), body)
            _, kwargs = self.fake.calls[0]
            self.assertEqual(kwargs["params"], {"format": fmt})
            self.assertNotEqual(kwargs["headers"]["Accept"], "application/json")

    def test_json_is_still_decoded(self):
        self.assertEqual(self._waveform(b'{"sample_rate": 500}'), {"sample_rate": 500})
        self.assertEqual(self.fake.calls[0][1]["headers"]["Accept"], "application/json")


if __name__ == "__main__":
    unittest.main()
