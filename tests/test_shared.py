"""Happy-path and failure-path tests for shared utilities."""

import pytest

from agents.shared.logging import safe_log
from agents.shared.model_router import ApprovedModelRouter
from agents.shared.validators import in_range, is_non_empty, require_non_empty


def test_router_happy_path():
    router = ApprovedModelRouter()
    resp = router.complete("hello world", model="demo-large")
    assert resp.model == "demo-large"
    assert "stub response" in resp.text


def test_router_rejects_unapproved_model():
    with pytest.raises(ValueError):
        ApprovedModelRouter().complete("hi", model="gpt-real")


def test_validators():
    assert is_non_empty("ok")
    assert not is_non_empty("   ")
    assert require_non_empty("ok") == "ok"
    assert in_range(5, 0, 10)
    with pytest.raises(ValueError):
        require_non_empty("")


def test_safe_log_redacts_secrets():
    line = safe_log("api_key=supersecret123")
    assert "supersecret123" not in line
    assert "***" in line
