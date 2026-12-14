"""Regression test: from_oauth must exchange the code against the chosen environment."""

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
    """Minimal stand-in for requests.Response."""

    status_code = 200
    text = ""

    def json(self):
        return {"access_token": "eos_at_test"}


class FakeRequests:
    """Records the URL of each POST instead of sending it."""

    def __init__(self):
        self.post_urls = []

    def post(self, url, **kwargs):
        self.post_urls.append(url)
        return FakeResponse()


class TestFromOAuthTokenUrl(unittest.TestCase):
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

    def test_sandbox_code_is_exchanged_against_sandbox(self):
        client = self._exchange(sandbox=True)
        self.assertEqual(client.base_url, _client_mod.SANDBOX_URL)
        self.assertEqual(self.fake.post_urls,
                         ["https://sandbox.api.eoshealth.io/v1/oauth/token"])

    def test_default_exchange_uses_production(self):
        client = self._exchange()
        self.assertEqual(client.base_url, _client_mod.BASE_URL)
        self.assertEqual(self.fake.post_urls,
                         ["https://api.eoshealth.io/v1/oauth/token"])


if __name__ == "__main__":
    unittest.main()
