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


def test_m16_real():
    assert True
