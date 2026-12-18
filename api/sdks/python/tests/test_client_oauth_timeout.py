"""Regression test: from_oauth must not wait forever on the token endpoint."""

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
    text = ""

    def json(self):
        return {"access_token": "eos_at_test"}


class FakeRequests:
    """Records the keyword arguments of each POST instead of sending it."""

    def __init__(self):
        self.post_kwargs = []

    def post(self, url, **kwargs):
        self.post_kwargs.append(kwargs)
        return FakeResponse()


class TestFromOAuthTimeout(unittest.TestCase):
    def setUp(self):
        self.fake = FakeRequests()
        self._saved = (getattr(_client_mod, "requests", None), _client_mod.HAS_REQUESTS)
        _client_mod.requests = self.fake
        _client_mod.HAS_REQUESTS = True

    def tearDown(self):
        _client_mod.requests, _client_mod.HAS_REQUESTS = self._saved

    def _exchange(self, **kwargs):
        return EosHealthClient.from_oauth(
            client_id="cid", client_secret="secret",
            redirect_uri="https://example.test/cb", code="auth_code", **kwargs)

    def test_token_exchange_uses_callers_timeout(self):
        client = self._exchange(timeout=5)
        self.assertEqual(self.fake.post_kwargs[0].get("timeout"), 5)
        self.assertEqual(client.timeout, 5)

    def test_token_exchange_has_default_timeout(self):
        client = self._exchange()
        self.assertEqual(self.fake.post_kwargs[0].get("timeout"), 30)
        self.assertEqual(client.timeout, 30)


if __name__ == "__main__":
    unittest.main()
