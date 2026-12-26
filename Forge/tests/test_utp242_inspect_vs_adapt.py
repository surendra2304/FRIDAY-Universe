"""UTP-242: inspect authorization separated from adapt permission."""

import hashlib

from app.selfrepair.inspect_vs_adapt import adapt_utility, inspect_utility

ARTIFACT = "fixture-output-artifact"
DIGEST = hashlib.sha256(ARTIFACT.encode()).hexdigest()
OWNED = {"utility_id": "fixture-owned", "inputs": ["fixture-input"],
         "capabilities": ["fixture-method"], "license": "MIT",
         "relevance": "high", "owned": True, "inspect_authorized": True,
         "adapt_authorized": True, "reference_only": False,
         "expected_digest": DIGEST}
REFERENCE = {**OWNED, "utility_id": "fixture-reference",
             "reference_only": True}
UNKNOWN_LICENSE = {**OWNED, "utility_id": "fixture-unknown",
                   "license": None}


def test_inspect_is_read_only_and_traceable():
    view = inspect_utility(REFERENCE)
    assert view["read_only"] is True
    assert view["inspect_authorized"] is True
    assert view["adapt_permitted"] is False
    assert view["license"] == "MIT"


def test_permitted_local_utility_produces_artifact_and_digest():
    result = adapt_utility(OWNED, artifact_text=ARTIFACT)
    assert result["adapted"] is True
    assert result["artifact"] == ARTIFACT
    assert result["digest"] == DIGEST
    assert result["transferred"] is False
    assert result["activated"] is False


def test_reference_only_denied_zero_transfer():
    result = adapt_utility(REFERENCE, artifact_text=ARTIFACT)
    assert result["adapted"] is False
    assert result["reason"] == "reference_only"
    assert result["artifact"] is None
    assert result["transferred"] is False
    assert result["activated"] is False


def test_unknown_license_denied_read_only():
    view = inspect_utility(UNKNOWN_LICENSE)
    assert view["license"] == "unknown"
    result = adapt_utility(UNKNOWN_LICENSE, artifact_text=ARTIFACT)
    assert result["adapted"] is False
    assert result["reason"] == "unknown_or_unpermitted_license"
    assert result["read_only"] is True


def test_missing_expected_digest_refused():
    card = {k: v for k, v in OWNED.items() if k != "expected_digest"}
    result = adapt_utility(card, artifact_text=ARTIFACT)
    assert result["adapted"] is False
    assert result["reason"] == "missing_expected_digest"


def test_whitespace_id_and_string_bools_denied():
    for bad in ({**OWNED, "utility_id": "   "},
                {**OWNED, "owned": "yes"},
                {**OWNED, "adapt_authorized": "yes"},
                {**OWNED, "owned": 1}):
        result = adapt_utility(bad, artifact_text=ARTIFACT)
        assert result["adapted"] is False


def test_m16_reference_truthy():
    from app.selfrepair.inspect_vs_adapt import adapt_utility
    assert adapt_utility({"utility_id":"u","owned":True,"adapt_authorized":True,"license":"MIT","reference_only":"false"},artifact_text="x")["adapted"] is False


def test_m16_reference_only_truthy_stays_read_only():
    card = {"utility_id": "u", "owned": True, "adapt_authorized": True,
            "license": "MIT", "reference_only": "yes"}
    assert adapt_utility(card, artifact_text="x")["adapted"] is False


def test_m16_inspect_gate_and_typed():
    card = {"utility_id": " u ", "inputs": "a", "capabilities": ["x"],
            "license": "MIT", "relevance": 2, "inspect_authorized": False,
            "owned": True, "adapt_authorized": True, "reference_only": False}
    assert inspect_utility(card)["inputs"] == []
    assert inspect_utility({**card, "inspect_authorized": True})["inputs"] == ["a"]
    assert inspect_utility("x")["reason"] == "malformed_card"
    assert adapt_utility(card, artifact_text="\ud800")["reason"] == "invalid_artifact"


def test_m16_adapt_requires_inspect_and_nonempty_artifact():
    assert adapt_utility({**OWNED, "inspect_authorized": False}, artifact_text=ARTIFACT)["adapted"] is False
    assert adapt_utility(OWNED, artifact_text="")["adapted"] is False
    assert adapt_utility({**OWNED, "license": " MIT "}, artifact_text=ARTIFACT)["adapted"] is False


def test_m16_credential_id_not_permitted():
    assert adapt_utility({**OWNED, "utility_id": "token-abc"}, artifact_text=ARTIFACT)["adapted"] is False


def test_m16_credential_utility_never_permitted():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123"):
        card = {"utility_id": bad, "inspect_authorized": True, "owned": True, "adapt_authorized": True, "license": "MIT", "reference_only": False, "inputs": ["x"], "capabilities": ["y"], "relevance": 0.5}
        result = inspect_utility(card)
        assert result["adapt_permitted"] is False, bad
        assert bad not in _json.dumps(result), bad


def test_m16_bare_string_inputs_single_entry():
    card = {"utility_id": " u ", "inputs": "a", "capabilities": "x",
            "license": "MIT", "relevance": 0.5,
            "inspect_authorized": True}
    result = inspect_utility(card)
    assert result["inputs"] == ["a"]
    assert result["capabilities"] == ["x"]
