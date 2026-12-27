"""UTP-036: unsynthesized evidence is never presented as a verified answer."""
from types import SimpleNamespace

import pytest

from intelx.agents.synthesizer import DraftFinding, DraftReport, SynthesizerAgent
from intelx.core.errors import ProviderError
from intelx.models.gateway import ModelGateway
from intelx.models.types import Usage

SUPPORTED = "Fixture source dated 2026-12-01 reports 420 Wh/kg for the cell."
UNSUPPORTED = "A plausible but unsupported quote claims 999 Wh/kg for the cell."


def _claims():
    return [
        {"id": "c1", "text": SUPPORTED, "confidence": 0.9, "source_id": "src-2026-12-01"},
        {"id": "c2", "text": "Fixture source dated 2026-12-02 reports 160 Wh/kg.",
         "confidence": 0.8, "source_id": "src-2026-12-02"},
    ]


class MixedGateway(ModelGateway):
    async def complete(self, messages, **kwargs):
        draft = DraftReport(
            executive_answer="Synthesis answer.",
            key_findings=[
                DraftFinding(statement=SUPPORTED, confidence=0.9,
                             confidence_label="High", claim_ids=["c1"]),
                DraftFinding(statement=UNSUPPORTED, confidence=0.9,
                             confidence_label="High", claim_ids=["c-unsupported"]),
            ],
            gaps=[],
        )
        return SimpleNamespace(parsed=draft, text=draft.model_dump_json(),
                               usage=Usage(), provider="stub", model="stub")


class FailingGateway(ModelGateway):
    async def complete(self, messages, **kwargs):
        raise ProviderError("stub synthesis outage")


@pytest.mark.asyncio
async def test_unsupported_quote_excluded_from_verified_downstream():
    r = await SynthesizerAgent(gateway=MixedGateway()).execute(
        objective="cell energy density", claims=_claims())
    assert r.synthesis_state == "synthesized"
    assert [f.statement for f in r.findings] == [SUPPORTED]
    assert r.verified_claim_ids == ["c1"]
    assert len(r.raw_findings) == 2
    assert r.raw_findings[0]["source_ids"] == ["src-2026-12-01"]
    assert any(UNSUPPORTED in x["statement"] for x in r.unverified_findings)


@pytest.mark.asyncio
async def test_synthesis_failure_is_unsynthesized_receipt():
    f = await SynthesizerAgent(gateway=FailingGateway()).execute(
        objective="cell energy density", claims=_claims())
    assert f.synthesis_state == "unsynthesized"
    assert f.verified_claim_ids == []
    assert {tuple(x["source_ids"]) for x in f.raw_findings} == {
        ("src-2026-12-01",), ("src-2026-12-02",)}
    assert "Synthesis failed" in f.executive_summary
    assert f.overall_confidence_label == "Low"
    # Recovered attempt is a separate synthesized receipt.
    r = await SynthesizerAgent(gateway=MixedGateway()).execute(
        objective="cell energy density", claims=_claims())
    assert r.synthesis_state == "synthesized"
    assert f.synthesis_state == "unsynthesized"


def test_m16_draft_finding_validation():
    from intelx.agents.synthesizer import DraftFinding
    out = DraftFinding.model_validate({"statement": 123, "confidence": float("nan"),
                                       "claim_ids": "claim-1"})
    # Refused statement: no generic verified statement, ids dropped.
    assert out.statement == ""
    assert out.confidence == 0.05
    assert out.claim_ids == []
    out2 = DraftFinding.model_validate({"statement": "x", "confidence": 0.9,
                                        "claim_ids": ["a", " a ", "a"]})
    assert out2.claim_ids == ["a"]


def test_m16_claim_ids_bare_string():
    from intelx.agents.synthesizer import _normalize_claim_ids
    assert _normalize_claim_ids("abc") == ["abc"]
    assert _normalize_claim_ids([" a ", "a", 1]) == ["a"]


def test_m16_confidence_nan_not_maximum():
    out = DraftFinding.model_validate({"statement": "x", "confidence": float("inf"),
                                       "claim_ids": ["c1"]})
    assert out.confidence == 0.05


def test_m16_padded_claim_id_not_normalized():
    from intelx.agents.synthesizer import _normalize_claim_ids

    assert _normalize_claim_ids([" c1 ", "c2"]) == ["c2"]


def test_m16_padded_claim_id_not_normalized_in_draft():
    from intelx.agents.synthesizer import DraftFinding

    finding = DraftFinding.model_validate(
        {"statement": "Verified.", "claim_ids": [" claim-1 ", "claim-2"]})
    assert finding.claim_ids == ["claim-2"]


def test_m16_huge_confidence_typed():
    from intelx.agents.synthesizer import _safe_confidence

    assert _safe_confidence(10**400) == 0.05


def test_m16_akia_claim_id_dropped():
    from intelx.agents.synthesizer import _normalize_claim_ids

    assert _normalize_claim_ids(["AKIA1234567890ABCDEF", "claim-1"]) == ["claim-1"]


def test_m16_nonascii_claim_id_dropped():
    from intelx.agents.synthesizer import _normalize_claim_ids

    assert _normalize_claim_ids(["ｃ1", "c2"]) == ["c2"]


def test_forged_receipt_state_fails_closed():
    from intelx.agents.synthesizer import SynthesisResult

    junk = SynthesisResult(executive_summary="x", synthesis_state="verified-ish",
                           verified_claim_ids=["c1"])
    assert junk.synthesis_state == "unsynthesized"
    assert junk.verified_claim_ids == []
    unsynth = SynthesisResult(executive_summary="x", synthesis_state="unsynthesized",
                              verified_claim_ids=["c1"])
    assert unsynth.verified_claim_ids == []
    ghost = SynthesisResult(executive_summary="x", synthesis_state="synthesized",
                            verified_claim_ids=["ghost"])
    assert ghost.verified_claim_ids == []
    ok = SynthesisResult(
        executive_summary="x", synthesis_state="synthesized",
        findings=[{"statement": SUPPORTED, "confidence": 0.9,
                   "confidence_label": "High", "claim_ids": ["c1"]}],
        verified_claim_ids=["c1", "ghost"])
    assert ok.verified_claim_ids == ["c1"]


def test_raw_receipt_rows_sanitized_and_bounded():
    from intelx.agents.synthesizer import SynthesisResult

    secret = "sk-" + "proj-" + "a" * 24
    r = SynthesisResult(
        executive_summary="x",
        raw_findings=[{"statement": "api_key=" + "s" * 24,
                       "claim_ids": [secret, "task-1"],
                       "source_ids": ["ghp_" + "b" * 24, "src-1"],
                       "extra": secret}],
        unverified_findings=[{"statement": "bad\ud800statement",
                              "claim_ids": ["c\ud8001", "risk-1"],
                              "source_ids": ["s\ud8001"]}])
    assert secret not in r.model_dump_json()
    assert r.raw_findings[0]["claim_ids"] == ["task-1"]
    assert r.raw_findings[0]["source_ids"] == ["src-1"]
    assert "extra" not in r.raw_findings[0]
    assert "\ud800" not in r.unverified_findings[0]["statement"]
    assert r.unverified_findings[0]["claim_ids"] == ["risk-1"]
    assert r.unverified_findings[0]["source_ids"] == []


def test_draft_finding_direct_construction_screened():
    secret = "password=" + "h" * 16
    out = DraftFinding(statement=secret, confidence=0.9,
                       claim_ids=["sk-" + "c" * 24, "secretary-1"])
    assert secret not in out.model_dump_json()
    assert out.statement == ""
    assert out.claim_ids == []
    surrogate = DraftFinding(statement="bad\ud800x", claim_ids=["c1"])
    assert "\ud800" not in surrogate.statement


def test_hostile_subclasses_never_invoked():
    from intelx.agents.synthesizer import _normalize_claim_ids

    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("caller text")

    class HostileList(list):
        def __iter__(self):
            raise RuntimeError("caller text")

    out = DraftFinding.model_validate(
        {"statement": HostileStr("x"), "claim_ids": HostileList(["c1"])})
    assert out.statement == ""
    assert out.claim_ids == []
    assert _normalize_claim_ids(HostileList(["c1"])) == []


def test_bounds_and_benign_ids():
    from intelx.agents.synthesizer import _normalize_claim_ids

    out = DraftFinding(statement="x" * 100000,
                       claim_ids=[f"c{i}" for i in range(20000)])
    assert len(out.statement) <= 8000
    assert len(out.claim_ids) <= 100
    assert _normalize_claim_ids(
        ["task-1", "risk-1", "secretary-1", "tokenizer-1"]) == [
        "task-1", "risk-1", "secretary-1", "tokenizer-1"]
    fullwidth = "ｓｋ－ｐｒｏｊ－" + "a" * 24
    assert _normalize_claim_ids([fullwidth, "c1"]) == ["c1"]


def test_m16_separator_credential_and_benign_ids():
    from intelx.agents.synthesizer import (
        DraftFinding, SynthesisResult, _normalize_claim_ids)
    assert _normalize_claim_ids(
        ["s.e.c.r.e.t-1", "secret-1", "auth-1", "key-1",
         "token-1", "password-1", "api-key-1", "secretary-1"]) == [
        "token-1", "password-1", "api-key-1", "secretary-1"]
    opaque38 = "a1" * 19
    assert _normalize_claim_ids([opaque38, "c1"]) == ["c1"]
    for bad in ("s.e.c.r.e.t report", "secret-1 finding"):
        out = DraftFinding(statement=bad, claim_ids=["c1"])
        assert out.statement == "" and out.claim_ids == []
    r = SynthesisResult(
        executive_summary="s.e.c.r.e.t summary",
        synthesis_state="synthesized",
        findings=[{"statement": "s.e.c.r.e.t finding",
                   "claim_ids": ["c1"]}],
        verified_claim_ids=["c1"],
        gaps=["s.e.c.r.e.t gap", "\u0301\u0301", "real gap"],
        report_markdown="s.e.c.r.e.t report")
    assert r.executive_summary == ""
    assert r.verified_claim_ids == []
    assert r.gaps == ["real gap"]
    assert r.report_markdown == ""


def test_m16_shadow_ids_and_frozen_receipt():
    import pytest as _pytest
    from intelx.agents.synthesizer import (
        DraftFinding, SynthesisResult, _normalize_claim_ids)
    assert _normalize_claim_ids(["c1", "C1", "c1.", "c_1", "c2"]) == [
        "c1", "c2"]
    f = DraftFinding(statement="Supported.", claim_ids=["c1"])
    with _pytest.raises(Exception):
        f.statement = "Forged."
    r = SynthesisResult(executive_summary="x",
                        synthesis_state="unsynthesized")
    with _pytest.raises(Exception):
        r.synthesis_state = "synthesized"


def test_muse11_residual_variants():
    from intelx.agents.synthesizer import _credential_shaped
    for bad in ("akia123", "aiza123", "sk-ab1"):
        assert _credential_shaped(bad, strict_id=True) is True
    assert _credential_shaped("secretary-1", strict_id=True) is False
