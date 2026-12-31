"""Operations that need more than the default read scopes must say so."""

import os

import pytest
import yaml

_SPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eos-health-api.yaml")


@pytest.mark.parametrize("path, method, scope", [
    ("/webhooks", "post", "write:webhooks"),
    ("/webhooks/{webhook_id}", "delete", "write:webhooks"),
    ("/ecg/{recording_id}/waveform", "get", "read:ecg_waveform"),
])
def test_operation_requires_its_scope(path, method, scope):
    with open(_SPEC, encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    required = spec["paths"][path][method].get("security", spec["security"])
    # Each entry is an alternative, so every one of them has to carry the scope.
    assert all(scope in scopes for entry in required for scopes in entry.values())
    flow = spec["components"]["securitySchemes"]["OAuth2"]["flows"]["authorizationCode"]
    assert scope in flow["scopes"]
