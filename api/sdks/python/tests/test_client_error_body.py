"""Regression test: a non-object JSON error body must still raise EosHealthError."""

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
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body
        self.headers = {}

    def json(self):
        return self._body


class TestNonObjectErrorBody(unittest.TestCase):
    def setUp(self):
        self.client = object.__new__(EosHealthClient)
        self.client._rate_limit_remaining = None
        self.client._rate_limit_reset = None

    def test_non_object_json_error_body_raises_sdk_error(self):
        for body in (None, ["upstream", "failed"], "Bad Gateway", 0):
            with self.subTest(body=body):
                with self.assertRaises(EosHealthError) as ctx:
                    self.client._handle_response(FakeResponse(502, body))
                self.assertEqual(str(ctx.exception), "API error 502: ")

    def test_object_error_body_keeps_its_message(self):
        with self.assertRaises(EosHealthError) as ctx:
            self.client._handle_response(FakeResponse(500, {"message": "boom"}))
        self.assertEqual(str(ctx.exception), "API error 500: boom")


if __name__ == "__main__":
    unittest.main()
