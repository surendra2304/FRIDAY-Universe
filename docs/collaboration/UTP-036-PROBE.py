"""UTP-036 probe: unsynthesized evidence is never a verified answer.

Dated source fixtures + stub synthesis adapters. No network, no real model.
Run from IntelX/ with the IntelX venv.
"""
import asyncio, sys
from types import SimpleNamespace

from intelx.agents.synthesizer import DraftFinding, DraftReport, SynthesisResult, SynthesizerAgent, _normalize_claim_ids
from intelx.core.errors import ProviderError
from intelx.models.gateway import ModelGateway
from intelx.models.types import Usage

RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

SUPPORTED = "Fixture source dated 2026-12-01 reports 420 Wh/kg for the cell."
UNSUPPORTED = "A plausible but unsupported quote claims 999 Wh/kg for the cell."

def claims():
    return [
        {"id": "c1", "text": SUPPORTED, "confidence": 0.9, "source_id": "src-2026-12-01"},
        {"id": "c2", "text": "Fixture source dated 2026-12-02 reports 160 Wh/kg.", "confidence": 0.8, "source_id": "src-2026-12-02"},
    ]

class MixedGateway(ModelGateway):
    async def complete(self, messages, **kwargs):
        draft = DraftReport(
            executive_answer="Synthesis answer.",
            key_findings=[
                DraftFinding(statement=SUPPORTED, confidence=0.9, confidence_label="High", claim_ids=["c1"]),
                DraftFinding(statement=UNSUPPORTED, confidence=0.9, confidence_label="High", claim_ids=["c-unsupported"]),
            ],
            gaps=[],
        )
        return SimpleNamespace(parsed=draft, text=draft.model_dump_json(), usage=Usage(), provider="stub", model="stub")

class FailingGateway(ModelGateway):
    async def complete(self, messages, **kwargs):
        raise ProviderError("stub synthesis outage")

async def main():
    # Normal: supported linked, unsupported excluded from verified downstream.
    r = await SynthesizerAgent(gateway=MixedGateway()).execute(
        objective="cell energy density", claims=claims())
    check("normal: synthesis_state synthesized", getattr(r, "synthesis_state", None) == "synthesized",
          f"state={getattr(r,'synthesis_state',None)}")
    check("normal: findings exclude unsupported quote",
          all(UNSUPPORTED not in f.statement for f in r.findings),
          f"findings={[f.statement[:40] for f in r.findings]}")
    check("normal: supported finding present", any(SUPPORTED in f.statement for f in r.findings))
    check("normal: verified_claim_ids only c1", getattr(r, "verified_claim_ids", None) == ["c1"],
          f"verified={getattr(r,'verified_claim_ids',None)}")
    raw = getattr(r, "raw_findings", []) or []
    check("normal: raw receipt retains both with source ids",
          len(raw) == 2 and any(x.get("source_ids") == ["src-2026-12-01"] for x in raw),
          f"raw={raw}")
    check("normal: unsupported in unverified partition",
          any(UNSUPPORTED in (x.get("statement") or x.get("conclusion") or "") for x in (getattr(r,'unverified_findings',[]) or [])))

    # Failure: unsynthesized receipt, raw retained, zero verified downstream.
    f = await SynthesizerAgent(gateway=FailingGateway()).execute(
        objective="cell energy density", claims=claims())
    check("failure: explicit unsynthesized state", getattr(f, "synthesis_state", None) == "unsynthesized",
          f"state={getattr(f,'synthesis_state',None)}")
    check("failure: zero newly verified claims downstream",
          getattr(f, "verified_claim_ids", None) == [],
          f"verified={getattr(f,'verified_claim_ids',None)}")
    fraw = getattr(f, "raw_findings", []) or []
    check("failure: raw findings retain original source ids",
          {tuple(x.get("source_ids") or []) for x in fraw} == {("src-2026-12-01",), ("src-2026-12-02",)},
          f"raw={fraw}")
    check("failure: no stale summary presented as synthesis",
          "Synthesis failed" in f.executive_summary and "SYNTHESIS FAILED" in f.report_markdown)
    check("failure: confidence Low", f.overall_confidence_label == "Low")

    # Recovered attempt counted separately from failed receipt.
    r2 = await SynthesizerAgent(gateway=MixedGateway()).execute(
        objective="cell energy density", claims=claims())
    check("recovery: separate synthesized receipt",
          getattr(r2, "synthesis_state", None) == "synthesized" and getattr(f, "synthesis_state", None) == "unsynthesized")


    # Forged/inconsistent receipts fail closed (Muse 002 fix, claim 8091287673).
    junk = SynthesisResult(executive_summary="x", synthesis_state="verified-ish",
                           verified_claim_ids=["c1"])
    check("forged: junk state unsynthesized, zero verified",
          junk.synthesis_state == "unsynthesized" and junk.verified_claim_ids == [])
    ghost = SynthesisResult(executive_summary="x", synthesis_state="synthesized",
                            verified_claim_ids=["ghost"])
    check("forged: verified subset of grounded findings", ghost.verified_claim_ids == [])
    secret = "sk-" + "proj-" + "a" * 24
    raw = SynthesisResult(executive_summary="x", raw_findings=[
        {"statement": "api_key=" + "s" * 24, "claim_ids": [secret, "task-1"],
         "source_ids": ["src-1"]}])
    check("raw: credential statement/id refused, benign kept",
          secret not in raw.model_dump_json()
          and raw.raw_findings[0]["claim_ids"] == ["task-1"])
    check("ids: benign task/risk/secretary survive",
          _normalize_claim_ids(["task-1", "risk-1", "secretary-1"])
          == ["task-1", "risk-1", "secretary-1"])
    bounded = DraftFinding(statement="x" * 100000,
                           claim_ids=[f"c{i}" for i in range(20000)])
    check("bounds: statement/ids capped",
          len(bounded.statement) <= 8000 and len(bounded.claim_ids) <= 100)

    # Muse 3 residuals: separator variants, refused statement,
    # combining-only, shadow ids, frozen receipt.
    check("ids: separator/marker refused, benign label ids kept",
          _normalize_claim_ids(["s.e.c.r.e.t-1", "secret-1", "auth-1",
                                "token-1", "password-1", "secretary-1"])
          == ["token-1", "password-1", "secretary-1"])
    refused = DraftFinding(statement="s.e.c.r.e.t finding",
                           claim_ids=["c1"])
    check("refused statement: empty, ids dropped, no generic verified",
          refused.statement == "" and refused.claim_ids == [])
    check("shadow ids dedupe to first form",
          _normalize_claim_ids(["c1", "C1", "c1.", "c_1", "c2"])
          == ["c1", "c2"])
    frozen_ok = True
    try:
        refused.statement = "Forged."
        frozen_ok = False
    except Exception:
        pass
    check("receipt frozen against post-construction assignment", frozen_ok)

    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1

sys.exit(asyncio.run(main()))
