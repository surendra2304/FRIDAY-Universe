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
    assert adapt_utility(OWNED, artifact_text="\ud800")["reason"] == "invalid_artifact"


def test_m16_adapt_requires_inspect_and_nonempty_artifact():
    assert adapt_utility({**OWNED, "inspect_authorized": False}, artifact_text=ARTIFACT)["adapted"] is False
    assert adapt_utility(OWNED, artifact_text="")["adapted"] is False
    assert adapt_utility({**OWNED, "license": " MIT "}, artifact_text=ARTIFACT)["adapted"] is False


def test_m16_credential_id_not_permitted():
    assert adapt_utility({**OWNED, "utility_id": "token-abc"}, artifact_text=ARTIFACT)["adapted"] is False


def test_credential_shaped_identities_never_echoed_or_adapted():
    secrets = ["***REDACTED***",
               "***REDACTED***",
               "AKIAIOSFODNN7EXAMPLE", "xoxb-1234567890-abcdefghij",
               "Bearer abcdefghijklmnopqrst",
               "-----BEGIN PRIVATE KEY-----",
               "https://user:passw0rd@example.com/x",
               "t\u043eken-abc123", "\uff54\uff4f\uff4b\uff45\uff4e-abc123",
               "AIzaSyA-abcdefghijklmnopqrstuvwxyz0123"]
    for s in secrets:
        view = inspect_utility({**OWNED, "utility_id": s, "inputs": [s],
                                "capabilities": [s], "license": s})
        assert s not in str(view)
        assert view["utility_id"] is None and view["inputs"] == []
        assert view["license"] == "unknown"
        result = adapt_utility({**OWNED, "utility_id": s},
                               artifact_text=ARTIFACT)
        assert result["adapted"] is False and s not in str(result)


def test_hostile_values_never_raise_or_echo():
    class EvilFloat(float):
        def __float__(self):
            raise RuntimeError("leak-float")

    class EvilStr(str):
        def strip(self):
            raise RuntimeError("leak-strip")

    class EvilBool:
        def __bool__(self):
            raise RuntimeError("leak-bool")

    assert inspect_utility({**OWNED, "relevance": EvilFloat(0.5)})["relevance"] is None
    assert adapt_utility({**OWNED, "license": ["MIT"]},
                         artifact_text=ARTIFACT)["adapted"] is False
    assert inspect_utility({**OWNED, "license": ["MIT"]})["adapt_permitted"] is False
    r = adapt_utility({**OWNED, "expected_digest": EvilStr(DIGEST)},
                      artifact_text=ARTIFACT)
    assert r["adapted"] is False and r["reason"] == "invalid_expected_digest"
    r = adapt_utility({**OWNED, "reference_only": EvilBool()},
                      artifact_text=ARTIFACT)
    assert r["adapted"] is False


def test_control_zerowidth_nfd_identities_refused():
    for bad in ("a\x00b", "a\u200bc", "cafe\u0301"):
        view = inspect_utility({**OWNED, "utility_id": bad})
        assert view["utility_id"] is None
        assert adapt_utility({**OWNED, "utility_id": bad},
                             artifact_text=ARTIFACT)["adapted"] is False


def test_digest_format_exact_and_credential_artifact_refused():
    for bad in (DIGEST.upper(), " " + DIGEST, "a" * 100000, DIGEST[:-1]):
        r = adapt_utility({**OWNED, "expected_digest": bad},
                          artifact_text=ARTIFACT)
        assert r["adapted"] is False
        assert r["reason"] == "invalid_expected_digest"
    secret_art = "***REDACTED***"
    card = {**OWNED,
            "expected_digest": hashlib.sha256(secret_art.encode()).hexdigest()}
    r = adapt_utility(card, artifact_text=secret_art)
    assert r["adapted"] is False and secret_art not in str(r)


def test_m16_non_ascii_artifact_rejected():
    assert adapt_utility(OWNED, artifact_text="caf\u00e9")["reason"] == "invalid_artifact"


def test_m16_credential_separator_variants_refused_never_echoed():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "pass word=x", "api+key=x", "bearer.x", "github-pat-x", "api key: x", "xoxb_x", "eyJabc.def", "api.key.x", "s\u043a_live_x"):
        card = dict(OWNED, utility_id=bad, inputs=[bad])
        view = inspect_utility(card)
        result = adapt_utility(card, artifact_text=ARTIFACT)
        assert view["utility_id"] is None, bad
        assert result["adapted"] is False, bad
        assert bad not in _json.dumps(view), bad
        assert bad not in _json.dumps(result), bad


def test_m16_combining_only_identity_refused():
    card = dict(OWNED, utility_id="\u0301\u0302")
    assert inspect_utility(card)["utility_id"] is None
    assert adapt_utility(card, artifact_text=ARTIFACT)["adapted"] is False


def test_muse11_residual_variants():
    from app.selfrepair.inspect_vs_adapt import _credential_shaped
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","akia123","aiza123","sk-ab1","xoxb.123"):
        assert _credential_shaped(bad)
    assert not _credential_shaped("secretary-1")


def test_m16_plural_credential_identity_refused():
    for name in ("keys-1", "auths-1", "s-e-c-r-e-t-s-1"):
        card = {**OWNED, "utility_id": name}
        view = inspect_utility(card)
        assert name not in str(view)
        assert adapt_utility(card, artifact_text=ARTIFACT)["adapted"] is False
