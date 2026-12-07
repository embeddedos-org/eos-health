"""Regression test: _handle_response must surface the JSON error message."""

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
EosHealthError = _exc_mod.EosHealthError


class FakeResponse:
    """Minimal stand-in for requests.Response."""

    def __init__(self, status_code, body=None, headers=None):
        self.status_code = status_code
        self._body = body
        self.headers = headers or {}

    def json(self):
        if self._body is None:
            raise ValueError("No JSON body")
        return self._body


class TestHandleResponse(unittest.TestCase):
    def setUp(self):
        self.client = object.__new__(EosHealthClient)
        self.client._rate_limit_remaining = None
        self.client._rate_limit_reset = None

    def test_error_with_json_body_includes_message(self):
        resp = FakeResponse(502, {"message": "gateway timeout"})
        with self.assertRaises(EosHealthError) as ctx:
            self.client._handle_response(resp)
        self.assertIn("gateway timeout", str(ctx.exception))

    def test_error_without_json_body_does_not_crash(self):
        resp = FakeResponse(500, body=None)
        with self.assertRaises(EosHealthError) as ctx:
            self.client._handle_response(resp)
        self.assertIn("500", str(ctx.exception))

    def test_error_message_not_swallowed(self):
        """Before the fix, except Exception swallowed the EosHealthError
        raised after a successful json() call, losing the message."""
        resp = FakeResponse(503, {"message": "service unavailable"})
        with self.assertRaises(EosHealthError) as ctx:
            self.client._handle_response(resp)
        self.assertIn("service unavailable", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
