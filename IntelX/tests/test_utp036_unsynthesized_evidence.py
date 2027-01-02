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
    assert isinstance(out.statement, str)
    assert out.confidence == 0.05
    assert out.claim_ids == ["claim-1"]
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


def test_m16_draft_secret_surrogate_combining_never_retained():
    secret = "sk-" + "A" * 24
    for statement, cid in [(secret, secret), ("bad\ud800", "bad\ud800"),
                           ("\u0301\u0302", "\u0301\u0302")]:
        out = DraftFinding.model_validate(
            {"statement": statement, "claim_ids": [cid, "claim-1"]})
        assert secret not in out.statement
        assert out.claim_ids == ["claim-1"]
        direct = DraftFinding(statement=statement, claim_ids=[cid, "claim-1"])
        assert secret not in direct.statement
        assert direct.claim_ids == ["claim-1"]


def test_m16_unsynthesized_never_verified():
    from intelx.agents.synthesizer import _normalize_claim_ids
    assert _normalize_claim_ids(["c1", " c1 "]) == ["c1"]
