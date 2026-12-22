"""The /oauth/token request schema must accept both grants it lists."""

import os

import jsonschema
import yaml

_SPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eos-health-api.yaml")


def _load():
    with open(_SPEC, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _errors(body):
    content = _load()["paths"]["/oauth/token"]["post"]["requestBody"]["content"]
    schema = content["application/x-www-form-urlencoded"]["schema"]
    return list(jsonschema.Draft202012Validator(schema).iter_errors(body))


CLIENT = {"client_id": "cid", "client_secret": "secret"}


def test_refresh_token_request_is_valid_without_a_code():
    assert not _errors({**CLIENT, "grant_type": "refresh_token", "refresh_token": "rt"})


def test_refresh_token_request_needs_the_refresh_token():
    assert _errors({**CLIENT, "grant_type": "refresh_token"})


def test_authorization_code_request_still_needs_code_and_redirect_uri():
    full = {**CLIENT, "grant_type": "authorization_code", "code": "c",
            "redirect_uri": "https://example.test/cb"}
    assert not _errors(full)
    for name in ("code", "redirect_uri"):
        assert _errors({k: v for k, v in full.items() if k != name})
