"""UTP-110: prompt budget enforced, provenance retained."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from intelx.agents.prompt_budget import (
    build_synthesis_prompt, synthesis_receipt)

SHORT = [{"text": "alpha fact", "source": "src-a"}]
CITED = [{"text": "alpha fact", "source": "src-a"},
         {"text": "beta fact", "source": "src-b"}]


def test_short_and_near_limit_accepted_with_provenance():
    r = build_synthesis_prompt(SHORT, configured_limit=100,
                               required_citation="src-a")
    assert r["status"] == "accepted" and r["length"] <= 100
    assert r["provenance"] == ["src-a"]
    assert r["supported_claims_linked"] is True
    assert "[src-a]" in r["prompt"]
    near = build_synthesis_prompt(CITED, configured_limit=r["length"] + 20,
                                  required_citation="src-b")
    assert near["status"] == "accepted"
    assert near["provenance"] == ["src-a", "src-b"]


def test_oversized_typed_limited_no_silent_drop():
    big = [{"text": "x" * 500, "source": "src-a"}]
    r = build_synthesis_prompt(big, configured_limit=100,
                               required_citation="src-a")
    assert r["status"] == "limited"
    assert r["reason"] == "oversized_for_limit"
    assert r["prompt"] is None and r["length"] > 100


def test_unknown_limit_and_missing_citation_limited():
    r = build_synthesis_prompt(SHORT, configured_limit=None)
    assert r["status"] == "limited"
    assert r["reason"] == "unknown_or_invalid_limit"
    r = build_synthesis_prompt(SHORT, configured_limit=100,
                               required_citation="src-required")
    assert r["status"] == "limited"
    assert r["reason"] == "required_citation_missing"


def test_missing_provenance_and_failed_synthesis_typed():
    r = build_synthesis_prompt([{"text": "orphan", "source": ""}],
                               configured_limit=100)
    assert r["status"] == "limited"
    ok = build_synthesis_prompt(CITED, configured_limit=200,
                                required_citation="src-a")
    failed = synthesis_receipt(ok, synthesis_ok=False)
    assert failed["status"] == "synthesis_failed"
    assert failed["supported_claims_linked"] is False
    done = synthesis_receipt(ok, synthesis_ok=True)
    assert done["status"] == "complete"
    assert done["provenance"] == ["src-a", "src-b"]


def test_whitespace_only_text_or_source_limited():
    for row in ({"text": " ", "source": "src-a"},
                {"text": "alpha", "source": " "},
                {"text": " ", "source": " "}):
        r = build_synthesis_prompt([row], configured_limit=100)
        assert r["status"] == "limited"
        assert r["reason"] == "missing_text_or_provenance"
        assert r["prompt"] is None


def test_empty_excerpts_typed_limited_no_evidence():
    r = build_synthesis_prompt([], configured_limit=100)
    assert r["status"] == "limited"
    assert r["reason"] == "no_evidence_excerpts"
    assert r["prompt"] is None and r["provenance"] == []


def test_non_mapping_row_typed_limited_no_crash():
    for row in ("alpha", None, 42, ["text", "src"]):
        r = build_synthesis_prompt([row], configured_limit=100)
        assert r["status"] == "limited"
        assert r["reason"] == "malformed_excerpt_row"
        assert r["prompt"] is None


def test_nonstring_text_or_source_limited_no_coercion():
    for row in ({"text": 123, "source": "src-a"},
                {"text": "alpha", "source": ["src-a"]}):
        r = build_synthesis_prompt([row], configured_limit=100)
        assert r["status"] == "limited" and r["prompt"] is None


def test_synthesis_ok_must_be_bool_and_excerpts_iterable():
    from intelx.agents.prompt_budget import synthesis_receipt
    result = build_synthesis_prompt(
        [{"text": "alpha", "source": "src-a"}], configured_limit=100)
    for bad in ("false", "true", 1, 0, 10**400, float("nan"),
                float("inf"), [0], {"ok": False}):
        receipt = synthesis_receipt(result, synthesis_ok=bad)
        assert receipt["status"] == "limited"
    assert synthesis_receipt(result, synthesis_ok=True)["status"] == "complete"
    assert synthesis_receipt(result, synthesis_ok=False)["status"] == "synthesis_failed"
    bad_excerpts = build_synthesis_prompt(123, configured_limit=100)
    assert bad_excerpts["status"] == "limited"


def test_whitespace_required_citation_limited():
    for citation in ("", "   ", " s "):
        result = build_synthesis_prompt(
            [{"text": "alpha", "source": "src-a"}],
            configured_limit=100, required_citation=citation)
        if citation.strip() == "s":
            assert result["status"] == "limited"
        else:
            assert result["status"] == "limited"


def test_surrogate_and_control_refused_never_echoed():
    for row in ({"text": "a\ud800b", "source": "src-a"},
                {"text": "alpha", "source": "src\udfff"},
                {"text": "alpha\x00", "source": "src-a"},
                {"text": "alpha", "source": "src\u200b-a"}):
        r = build_synthesis_prompt([row], configured_limit=100)
        assert r["status"] == "limited" and r["prompt"] is None
        assert r["provenance"] == []


def test_url_userinfo_and_credential_shaped_refused():
    cred = "sk-" + "a" * 30
    rows = [
        {"text": "alpha", "source": "https://user:pass@example.com/x"},
        {"text": "alpha", "source": "https://example.com/x?api_key=abc"},
        {"text": "key " + cred, "source": "src-a"},
        {"text": "alpha", "source": cred},
        {"text": "s k - " + "a" * 30, "source": "src-a"},
    ]
    for row in rows:
        r = build_synthesis_prompt([row], configured_limit=500)
        assert r["status"] == "limited" and r["prompt"] is None
        assert cred not in str(r) and "pass" not in str(r)
    benign = build_synthesis_prompt(
        [{"text": "secretary report", "source": "secretary-1"}],
        configured_limit=100)
    assert benign["status"] == "accepted"


def test_limit_and_inputs_bounded():
    for limit in (10**400, 200001, True, 1.5):
        r = build_synthesis_prompt(SHORT, configured_limit=limit)
        assert r["status"] == "limited"
        assert r["reason"] == "unknown_or_invalid_limit"
    r = build_synthesis_prompt(
        [{"text": "x" * 1000000, "source": "src-a"}],
        configured_limit=200000)
    assert r["status"] == "limited" and r["prompt"] is None
    r = build_synthesis_prompt(SHORT * 101, configured_limit=100000)
    assert r["status"] == "limited" and r["reason"] == "too_many_excerpts"


def test_duplicate_provenance_flagged_and_deduplicated():
    r = build_synthesis_prompt(
        [{"text": "alpha", "source": "src-a"},
         {"text": "alpha", "source": "src-a"},
         {"text": "beta", "source": "src-a"}],
        configured_limit=200)
    assert r["status"] == "accepted"
    assert r["provenance"] == ["src-a"]
    assert r["duplicates_removed"] == 1
    assert r["duplicate_sources"] == ["src-a"]
    assert r["prompt"].count("alpha") == 1 and "beta" in r["prompt"]


def test_hostile_containers_fail_closed_without_echo():
    class Hostile(dict):
        def get(self, key, default=None):
            raise RuntimeError("boom-secret-text")

    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("strip-secret")

    def gen():
        yield {"text": "alpha", "source": "src-a"}
        raise RuntimeError("gen-secret")

    for excerpts in ([Hostile(text="alpha", source="src-a")],
                     [{"text": HostileStr("alpha"), "source": "src-a"}],
                     gen()):
        r = build_synthesis_prompt(excerpts, configured_limit=100)
        assert r["status"] == "limited" and r["prompt"] is None
        assert "secret" not in str(r)


def test_forged_or_mutated_receipt_never_completes():
    forged = {"status": "accepted", "provenance": ["fake"],
              "supported_claims_linked": True}
    assert synthesis_receipt(forged, synthesis_ok=True)["status"] == "limited"
    ok = build_synthesis_prompt(CITED, configured_limit=200)
    ok["provenance"].append("evil")
    receipt = synthesis_receipt(ok, synthesis_ok=True)
    assert receipt["status"] == "limited"
    assert receipt["reason"] == "unbound_result"
    assert receipt["provenance"] == []


def test_extra_fields_and_padded_source_refused():
    for row in ({"text": "alpha", "source": "src-a", "extra": 1},
                {"text": "alpha", "source": " src-a "},
                {"text": "alpha", "source": "ｓｒｃ-a"}):
        r = build_synthesis_prompt([row], configured_limit=100)
        assert r["status"] == "limited" and r["prompt"] is None


def test_generator_input_accepted_when_well_formed():
    r = build_synthesis_prompt(iter(CITED), configured_limit=200,
                               required_citation="src-b")
    assert r["status"] == "accepted"
    assert synthesis_receipt(r, synthesis_ok=True)["status"] == "complete"


def test_m16_percent_credential_never_in_prompt():
    import json as _json
    for bad in ("sk%2Dlive_abc123xyz", "api%5Fkey%3Dabc123", "token%3Dabc123"):
        result = build_synthesis_prompt([{"text": bad, "source": "src-a"}], configured_limit=5000)
        assert result["status"] == "limited", bad
        assert bad not in _json.dumps(result), bad


def test_m16_benign_secretary_accepted():
    from intelx.agents.prompt_budget import build_synthesis_prompt
    result = build_synthesis_prompt([{"text": "secretary report", "source": "secretary-1"}], configured_limit=2000)
    assert result["status"] != "limited", result


def test_m16_max_configured_limit_callable():
    r = build_synthesis_prompt(
        [{"text": "x" * 1000000, "source": "src-a"}],
        configured_limit=200000)
    assert r["status"] == "limited" and r["prompt"] is None


def test_m16_homoglyph_secret_auth_key_never_echoed():
    import json as _json
    for bad in ("s\u0435cret-1", "auth-1", "key-1"):
        for row in ({"text": bad, "source": "src-a"}, {"text": "alpha", "source": bad}, {"text": "alpha", "source": "https://example.com/" + bad}):
            result = build_synthesis_prompt([row], configured_limit=5000)
            assert result["status"] == "limited", row
            assert bad not in _json.dumps(result), row


def test_muse11_residual_variants_hostile():
    for bad in ("akia123","aiza123","sk-ab1"):
        out=build_synthesis_prompt([{"text":"hello","source":bad}],configured_limit=1000)
        assert out["status"]=="limited" and bad not in str(out)
    assert build_synthesis_prompt([{"text":"hello","source":"secretary-1"}],configured_limit=1000)["status"]=="accepted"
    def hostile():
        yield {"text":"hello","source":"src-1"}
        raise KeyboardInterrupt
    assert build_synthesis_prompt(hostile(),configured_limit=1000)["status"]=="limited"
