"""Regression test: biomarkers.get must send a single analyte name whole."""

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


class TestBiomarkersAnalytes(unittest.TestCase):
    def setUp(self):
        self.calls = []
        client = object.__new__(_client_mod.EosHealthClient)
        client._get = lambda path, params: self.calls.append((path, params))
        self.biomarkers = _client_mod.BiomarkersResource(client)

    def test_single_analyte_string_is_one_value(self):
        self.biomarkers.get(analytes="glucose")
        self.assertEqual(self.calls, [("/biomarkers", {"analytes": "glucose"})])

    def test_list_is_comma_joined(self):
        self.biomarkers.get(analytes=["glucose", "lactate"])
        self.assertEqual(self.calls, [("/biomarkers", {"analytes": "glucose,lactate"})])

    def test_no_analytes_sends_no_parameter(self):
        self.biomarkers.get()
        self.assertEqual(self.calls, [("/biomarkers", {})])


if __name__ == "__main__":
    unittest.main()
