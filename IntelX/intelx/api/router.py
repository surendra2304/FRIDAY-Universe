"""Main API router combining all endpoint groups."""

import logging
import math
from datetime import timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from intelx.api.v1 import v1_router
from intelx.api.latest_research import router as latest_research_router
from routers.universal_crawler import router as universal_crawler_router
from routers.predictive_threat_analyzer import router as predictive_threat_router
from routers.dynamic_osint_collector import router as osint_collector_router
from routers.threat_intel_knowledge_base import router as threat_kb_router
from routers.dark_web_monitor import router as darkweb_router
from routers.adversary_emulation_engine import router as emulation_router
from routers.threat_campaign_tracker import router as campaign_router
from routers.threat_intel_correlation_engine import router as correlation_router
from routers.threat_forecast_engine import router as threat_forecast_router
from routers.threat_hunting_query_optimizer import router as hunting_optimizer_router
from routers.intel_sharing_manager import router as intel_sharing_router
from intelx.services.disinformation_detector import router as disinfo_router
from intelx.services.threat_attribution_engine import router as attribution_router
from intelx.services.supply_chain_threat_mapper import router as supplychain_router
from intelx.services.threat_intel_exchange_protocol import router as intel_exchange_router
from intelx.services.threat_intel_quality_evaluator import router as intel_quality_router
from intelx.services.threat_campaign_predictor import router as campaign_predictor_router
from intelx.api.v1.cortex import router as cortex_root_router
from intelx.api.v1.health import router as health_root_router
from intelx.api.v1.stratex import router as stratex_root_router
from intelx.core.auth import get_friday_api_key
from intelx.db.models import ApiKey

from routers.real_osint_routes import router as real_osint_router
from intelx.api.real_threat_router import real_threat_router
root_api_router = APIRouter()
logger = logging.getLogger("intelx.api.router")


root_api_router.include_router(universal_crawler_router)
root_api_router.include_router(predictive_threat_router)
root_api_router.include_router(osint_collector_router)
root_api_router.include_router(threat_kb_router)
root_api_router.include_router(darkweb_router)
root_api_router.include_router(emulation_router)
root_api_router.include_router(campaign_router)
root_api_router.include_router(correlation_router)
root_api_router.include_router(threat_forecast_router)
root_api_router.include_router(hunting_optimizer_router)
root_api_router.include_router(intel_sharing_router)
root_api_router.include_router(disinfo_router)
root_api_router.include_router(attribution_router)
root_api_router.include_router(supplychain_router)
root_api_router.include_router(intel_exchange_router)
root_api_router.include_router(intel_quality_router)
root_api_router.include_router(campaign_predictor_router)
root_api_router.include_router(real_osint_router)
# TASK-REL-017: mount the real threat-intel engines (was never mounted).
root_api_router.include_router(real_threat_router)



def _task_receipt(
    *,
    requested_action: str,
    target: str = "intelx",
    authorization_decision: str = "AUTHORIZED",
    result: dict | None = None,
    verification_evidence: dict | None = None,
    failure_reason: str | None = None,
) -> dict:
    """Signed-in-spirit receipt for the Universal Task Protocol.

    FRIDAY's cognitive mesh refuses to call a task COMPLETED unless the peer answers
    with a receipt naming the same action it dispatched, targeting this agent, carrying
    non-empty verification evidence and no failure reason (see friday.cognition.mesh.
    verify_receipt). The schema mirrors FRIDAY's ActionReceipt so the caller can parse
    it without translation.
    """
    from datetime import datetime

    return {
        "requested_action": requested_action,
        "target": target,
        "authorization_decision": authorization_decision,
        "execution_timestamp": datetime.now(UTC).isoformat(),
        "result": dict(result or {}),
        "verification_evidence": dict(verification_evidence or {}),
        "failure_reason": failure_reason,
    }


# Root health endpoints (/healthz, /readyz)
root_api_router.include_router(health_root_router)

# Versioned API routes (/api/v1/...)
root_api_router.include_router(v1_router)
root_api_router.include_router(latest_research_router)

# StrateX Direct Route (/v1/intelligence/research)
root_api_router.include_router(stratex_root_router, prefix="/v1")

# Cortex Direct Route (/v1/cortex/...)
root_api_router.include_router(cortex_root_router, prefix="/v1")


@root_api_router.get("/v1/watches/outbox", tags=["Standing Watches"])
async def watch_outbox(lane: str = "main", api_key: ApiKey = Depends(get_friday_api_key)):
    """TASK-INT-060: read-only standing-watch outbox for the FRIDAY drainer.

    Producer and consumer no longer share a filesystem, so envelopes
    cross over HTTP: FRIDAY's drainer pulls this endpoint (lane=main
    or lane=instant) and dedupes on ``dedupe_key``. A missing outbox
    file is the normal watches-not-enabled state, not an error.
    """
    from intelx.watches.engine import (
        default_instant_outbox_path,
        default_outbox_path,
        read_outbox_envelopes,
    )

    main_path = default_outbox_path()
    path = default_instant_outbox_path(main_path) if lane == "instant" else main_path
    snapshot = read_outbox_envelopes(path)
    return {"lane": "instant" if lane == "instant" else "main", **snapshot}


_LEGACY_EXTRA_REF_LIMIT = 100


def _legacy_reference_ids(raw_ids) -> list[str]:
    """Select a bounded exact-ID prefix; malformed references are not coerced."""
    if not isinstance(raw_ids, (list, tuple)):
        return []
    return list(dict.fromkeys(
        cid for cid in raw_ids[:_LEGACY_EXTRA_REF_LIMIT]
        if isinstance(cid, str) and bool(cid.strip())
    ))


@root_api_router.post("/v1/task/execute", tags=["Universal Task Protocol"])
async def execute_task(body: dict, request: Request, api_key: ApiKey = Depends(get_friday_api_key)):
    """Universal Task Protocol endpoint for IntelX."""
    import time

    from sqlalchemy import select

    from intelx.agents.citations import export_spoken_citations, export_text_citations
    from intelx.core.enums import RunOutcome, RunStatus
    from intelx.core.citation_integrity import check_claims
    from intelx.api.latest_research import _public_reference
    from intelx.core.report import filter_and_ground_findings
    from intelx.db.models import Chunk, Claim, Document, Evidence, Finding, ResearchRun, Source
    from intelx.db.session import get_sessionmaker

    t0 = time.time()
    task_id = body.get("task_id", f"intelx_{int(time.time())}")
    action = str(body.get("action", "research")).lower().strip()
    payload = body.get("payload") if isinstance(body.get("payload"), dict) else body

    sessionmaker = get_sessionmaker()

    # Fresh research is not a successful lookup of unrelated historical runs.
    # Keep legacy "research"/query consumers compatible; new chat asks explicitly
    # for research_live and uses the existing real scout/retrieve/synthesis path.
    if action == "research_live":
        import asyncio

        from intelx.api.live_research_task import collect_live_brief, run_live_research
        from intelx.api.grounded_live_research import synthesize_grounded
        from intelx.connectors.search import WebSearchConnector
        from intelx.connectors.web import HttpFetchConnector
        from intelx.core.settings import get_settings

        query = str(payload.get("topic") or payload.get("query") or "").strip()
        if len(query) < 5 or len(query) > 1000:
            raise HTTPException(status_code=422, detail="Research query must contain 5 to 1000 characters")
        cfg = get_settings()
        if cfg.MOCK_MODE:
            raise HTTPException(status_code=503, detail="Live research refuses MOCK_MODE; no fixture evidence will be returned")
        captured_documents: list[dict] = []

        async def run_pipeline():
            # TASK-P22-09: bound synthesis inside run_live_research's 100s
            # pipeline budget so a slow synthesis draw degrades to labelled
            # raw findings instead of discarding the whole run.
            deadline = asyncio.get_running_loop().time() + 95.0
            brief = await collect_live_brief(query, WebSearchConnector(settings=cfg), HttpFetchConnector(settings=cfg), synthesize=synthesize_grounded, synthesis_deadline=deadline)
            # TASK-INT-011: the brief's source documents are the canonical
            # projection's raw material. Capture them here and keep them
            # OUT of the envelope and the verbatim archive (up to ~90 KB
            # of page text per run belongs in neither).
            captured_documents.extend(brief.pop("source_documents", None) or [])
            return brief
        envelope = await run_live_research(task_id, query, run_pipeline)
        # TASK-REL-038: persist the completed run durably so it can be
        # retrieved verbatim later (action "research_recall" / the
        # /v1/research/live endpoints). Best-effort: on failure the
        # envelope keeps reporting durable_run=False, honestly.
        from intelx.api.live_research_store import persist_live_research

        persisted = await persist_live_research(task_id, query, envelope)
        if persisted is not None:
            run_id, _write_ms = persisted
            result_payload = envelope.get("result")
            if isinstance(result_payload, dict):
                result_payload["run_id"] = run_id
                result_payload["durable_run"] = True
            receipt = envelope.get("receipt")
            if isinstance(receipt, dict):
                evidence = receipt.get("verification_evidence")
                if isinstance(evidence, dict):
                    evidence["durable_run"] = True
                receipt_result = receipt.get("result")
                if isinstance(receipt_result, dict):
                    receipt_result["run_id"] = run_id
            # TASK-INT-011 (Option W): project the completed run into the
            # canonical research store so the citation-integrity machinery
            # has a real corpus. Runs only after the verbatim persist —
            # the projection keys on the durable run_id. Never raises and
            # never alters the live answer; failures surface in the
            # envelope's degradations (MEM-008 pattern).
            from intelx.api.canonical_projection import project_and_annotate

            await project_and_annotate(
                envelope,
                live_run_id=run_id,
                task_id=task_id,
                query=query,
                source_documents=captured_documents,
                created_by=api_key.name,
            )
        return envelope

    # TASK-REL-038: retrieve a previously persisted live-research run.
    if action == "research_recall":
        from intelx.api.live_research_store import fetch_live_research

        run_id = str(payload.get("run_id") or "").strip()
        if not run_id:
            raise HTTPException(status_code=422, detail="research_recall requires payload.run_id")
        try:
            record = await fetch_live_research(run_id)
        except Exception:
            logger.exception("research_recall: archive read failed for run_id=%s", run_id)
            raise HTTPException(status_code=503, detail="Research archive unavailable")
        if record is None:
            raise HTTPException(status_code=404, detail="Stored research run not found")
        return {
            "task_id": task_id,
            "target_agent": "intelx",
            "status": record["status"],
            "result": record["result"],
            "summary": record["summary"] or "",
            "receipt": record["receipt"],
            "durable_run": True,
            "run_id": record["run_id"],
            "created_at": record["created_at"],
        }

    # 1. Action = Cancel
    if action == "cancel":
        run_id = payload.get("run_id") or payload.get("task_id") or task_id
        async with sessionmaker() as session:
            stmt = select(ResearchRun).where(
                (ResearchRun.id == run_id) | (ResearchRun.idempotency_key == run_id)
            )
            run = (await session.execute(stmt)).scalar_one_or_none()
            if run:
                key_role = getattr(api_key.role, "value", api_key.role)
                if str(key_role).lower() != "admin" and run.created_by != api_key.name:
                    raise HTTPException(status_code=404, detail="Research task not found")
                if run.status in (RunStatus.COMPLETED, RunStatus.FAILED, RunStatus.CANCELLED):
                    raise HTTPException(status_code=409, detail="Research task is already terminal")
                run.status = RunStatus.CANCELLED
                run.outcome = RunOutcome.CANCELLED
                await session.commit()
                return {
                    "task_id": task_id,
                    "target_agent": "intelx",
                    "status": "CANCELLED",
                    "result": {
                        "run_id": run.id,
                        "status": "cancelled",
                        "partial_evidence_preserved": True,
                    },
                    "summary": f"Research task '{run.id}' cancelled; partial evidence preserved.",
                    "execution_time_ms": int((time.time() - t0) * 1000),
                    "receipt": _task_receipt(
                        requested_action=action,
                        authorization_decision="AUTHORIZED",
                        result={"run_id": run.id, "cancelled": True},
                        verification_evidence={
                            "run_id": run.id,
                            "run_status": "cancelled",
                            "partial_evidence_preserved": True,
                        },
                    ),
                }

    # 2. Action = Research / Query
    query = (
        payload.get("query")
        or payload.get("question")
        or payload.get("prompt")
        or payload.get("topic")
        or "Macro intelligence"
    )

    async with sessionmaker() as session:
        # Restrict summaries to completed runs owned by this integration key (or all runs for admins).
        key_role = getattr(api_key.role, "value", api_key.role)
        run_stmt = select(ResearchRun.id).where(ResearchRun.status == RunStatus.COMPLETED)
        if str(key_role).lower() != "admin":
            run_stmt = run_stmt.where(ResearchRun.created_by == api_key.name)

        query_terms = [word.strip(".,:;!?()[]{}\"'").lower() for word in query.split()]
        query_terms = [word for word in query_terms if len(word) >= 3][:6]
        if query_terms and query.lower() != "macro intelligence":
            from sqlalchemy import or_

            run_stmt = run_stmt.where(
                or_(*(ResearchRun.objective.ilike(f"%{word}%") for word in query_terms))
            )
        run_stmt = run_stmt.order_by(ResearchRun.created_at.desc()).limit(20)
        run_ids = list((await session.execute(run_stmt)).scalars().all())

        if run_ids:
            claims_stmt = (
                select(Claim)
                .where(Claim.run_id.in_(run_ids), Claim.status != "DISPUTED")
                .order_by(Claim.created_at.desc())
                .limit(50)
            )
            claims = list((await session.execute(claims_stmt)).scalars().all())
            findings_stmt = (
                select(Finding)
                .where(Finding.run_id.in_(run_ids))
                .order_by(Finding.created_at.desc())
                .limit(5)
            )
            findings = list((await session.execute(findings_stmt)).scalars().all())
            # Bounded across findings, in their existing newest-first order.
            # A truncated or malformed reference list cannot certify a finding.
            known_claim_ids = {claim.id for claim in claims}
            missing_claim_ids = list(dict.fromkeys(
                cid for finding in findings
                for cid in _legacy_reference_ids(finding.claim_ids_json)
                if cid not in known_claim_ids
            ))[:_LEGACY_EXTRA_REF_LIMIT]
            if missing_claim_ids:
                extra_stmt = select(Claim).where(
                    Claim.id.in_(missing_claim_ids), Claim.run_id.in_(run_ids)
                ).limit(len(missing_claim_ids))
                claims.extend((await session.execute(extra_stmt)).scalars().all())
            source_ids = {claim.source_id for claim in claims if claim.source_id}
            sources = (
                list(
                    (
                        await session.execute(
                            select(Source)
                            .where(Source.id.in_(source_ids))
                            .order_by(Source.retrieved_at.desc())
                        )
                    )
                    .scalars()
                    .all()
                )
                if source_ids
                else []
            )
            # At most the 50 initial claims plus 100 bounded missing refs.
            # Load only their exact document/chunk IDs for mechanical proof;
            # no model call, retrieval, task dispatch, or mutation.
            document_ids = {claim.document_id for claim in claims if claim.document_id}
            chunk_ids = {claim.chunk_id for claim in claims if claim.chunk_id}
            documents = list((await session.execute(
                select(Document).where(Document.id.in_(document_ids)).limit(len(document_ids))
            )).scalars().all()) if document_ids else []
            chunks = list((await session.execute(
                select(Chunk).where(Chunk.id.in_(chunk_ids)).limit(len(chunk_ids))
            )).scalars().all()) if chunk_ids else []
        else:
            claims = []
            findings = []
            sources = []
            documents = []
            chunks = []

        documents_by_id = {document.id: document for document in documents}
        chunks_by_id = {chunk.id: chunk for chunk in chunks}
        # Revalidate only exact evidence within each matched run. Confidence is
        # a recorded score, not proof that source text or provenance is valid.
        claims_by_id = {claim.id: claim for claim in claims}
        sources_by_id = {source.id: source for source in sources}
        integrity_by_claim = check_claims(
            claims, sources_by_id, documents_by_id, chunks_by_id
        )
        findings_items = []
        def _legacy_source_admissible(source):
            return bool(
                source is not None and not source.injection_risk
                and str(getattr(source.trust_tier, "value", source.trust_tier)).upper() != "BLOCKED"
                and _public_reference(source.location)
            )

        def project_item(statement, confidence, raw_ids, run_id, threshold,
                         *, recorded_caveat=False):
            claim_ids = _legacy_reference_ids(raw_ids)
            references_complete = (
                isinstance(raw_ids, (list, tuple))
                and len(raw_ids) <= _LEGACY_EXTRA_REF_LIMIT
                and all(isinstance(cid, str) and bool(cid.strip()) for cid in raw_ids)
            )
            support_claims = {
                cid: claims_by_id[cid] for cid in claim_ids
                if cid in claims_by_id and claims_by_id[cid].run_id == run_id
                and integrity_by_claim.get(cid) is not None
                and integrity_by_claim[cid].grounding_ok
                and _legacy_source_admissible(sources_by_id.get(claims_by_id[cid].source_id))
            }
            grounded, _ = filter_and_ground_findings(
                [{"statement": statement, "claim_ids": claim_ids}],
                support_claims, integrity_by_claim
            )
            verified = bool(
                references_complete and claim_ids and len(support_claims) == len(claim_ids) and grounded
                and not recorded_caveat and type(confidence) in (int, float)
                and math.isfinite(confidence) and threshold <= confidence <= 1.0
                and any(
                    " ".join(statement.split()).casefold()
                    == " ".join(claim.text.split()).casefold()
                    for claim in support_claims.values()
                )
            )
            # Exact quote-supported claim repetition is mechanically checkable;
            # composed or paraphrased stored synthesis remains explicitly unverified.
            citations = []
            for cid in support_claims:
                source = sources_by_id.get(support_claims[cid].source_id)
                if source:
                    citations.append({
                        "source_id": source.id,
                        "source_title": source.title or "Source Document",
                        "source_url": source.location,
                    })
            recorded_confidence = (confidence if type(confidence) in (int, float)
                                   and math.isfinite(confidence) and 0.0 <= confidence <= 1.0
                                   else "unverified")
            return {
                "statement": statement,
                "confidence": recorded_confidence,
                "confidence_score": recorded_confidence,
                "status": "verified" if verified else "unverified",
                "claim_ids": list(support_claims),
                "citations": citations,
            }
        for finding in findings:
            findings_items.append(project_item(
                finding.conclusion, finding.confidence, finding.claim_ids_json,
                finding.run_id, 0.70,
                recorded_caveat=bool(finding.unverified_json or finding.contradictions_json),
            ))
        if not findings_items and claims:
            for claim in claims[:5]:
                findings_items.append(project_item(
                    claim.text, claim.confidence, [claim.id], claim.run_id, 0.75
                ))

        # Only claims that survived the exact same-run proof gate can appear
        # in the curated provenance receipt; unresolved raw rows are not proof.
        shown_claim_ids = {cid for item in findings_items for cid in item["claim_ids"]}
        shown_claims = [cl for cl in claims if cl.id in shown_claim_ids]
        provenance_chain = []
        for cl in shown_claims[:10]:
            matching_s = next((s for s in sources if s.id == cl.source_id), None)
            provenance_chain.append(
                {
                    "claim_id": cl.id,
                    "claim_text": cl.text,
                    "quote": cl.quote,
                    "span_start": cl.span_start,
                    "span_end": cl.span_end,
                    "document_id": cl.document_id,
                    "source_id": cl.source_id,
                    "source_title": matching_s.title if matching_s else "Source Document",
                    "source_url": matching_s.location if matching_s else "internal://source",
                    "publisher": matching_s.publisher if matching_s else None,
                }
            )

        shown_source_ids = {cl.source_id for cl in shown_claims}
        shown_sources = [source for source in sources if source.id in shown_source_ids]
        sources_data = [
            {
                "id": s.id,
                "title": s.title,
                "url": s.location,
                "publisher": s.publisher,
                "trust_tier": str(s.trust_tier),
            }
            for s in shown_sources[:5]
        ]

        spoken_summary = export_spoken_citations(findings_items, shown_sources)
        text_response = export_text_citations(findings_items, shown_sources)

        # TASK-INT-011: this action is a read-only lookup over the
        # canonical store, not fresh research. Report the store's actual
        # contents so an empty (or thin) result can never again dress
        # itself as synthesis: TASK-INT-008 found all seven tables empty
        # in production while this action returned SUCCESS.
        from sqlalchemy import func as _func

        store_census = {}
        for _label, _model in (
            ("research_runs", ResearchRun),
            ("sources", Source),
            ("documents", Document),
            ("chunks", Chunk),
            ("claims", Claim),
            ("evidence", Evidence),
            ("findings", Finding),
        ):
            store_census[_label] = int(
                (await session.execute(select(_func.count()).select_from(_model))).scalar_one()
            )

    lat = int((time.time() - t0) * 1000)
    summary = (
        f"IntelX canonical-store lookup for query '{query}': {len(findings_items)} stored "
        f"finding(s) from {len(run_ids)} completed run(s). This is a lookup of previously "
        f"stored research, not fresh research; the canonical store currently holds "
        f"{store_census['research_runs']} run(s), {store_census['claims']} claim(s) and "
        f"{store_census['findings']} finding(s)."
    )
    completed_run_ids = [str(run_id) for run_id in run_ids]

    response = {
        "task_id": task_id,
        "target_agent": "intelx",
        "status": "SUCCESS",
        "result": {
            "query": query,
            "citations_count": len(sources_data),
            "sources": sources_data,
            "provenance_chain": provenance_chain,
            "spoken_summary": spoken_summary,
            "text_response": text_response,
            "findings_count": len(findings_items),
            "lookup": {
                "kind": "canonical_store_lookup",
                "fresh_research": False,
                "matched_run_ids": completed_run_ids,
                "store_census": store_census,
                "verification_scope": "mechanical_exact_claim_only_not_semantic_entailment",
                "verified_exact_claim_findings": sum(item["status"] == "verified" for item in findings_items),
                "unverified_findings": sum(item["status"] != "verified" for item in findings_items),
                "reference_limit_per_finding": _LEGACY_EXTRA_REF_LIMIT,
                "additional_reference_limit": _LEGACY_EXTRA_REF_LIMIT,
                "source_projection_truncated": len(shown_sources) > len(sources_data),
                "provenance_projection_truncated": len(shown_claims) > len(provenance_chain),
            },
        },
        "summary": summary,
        "execution_time_ms": lat,
        "receipt": _task_receipt(
            requested_action=action,
            authorization_decision="AUTHORIZED",
            result={
                "query": query,
                "citations_count": len(sources_data),
                "findings_count": len(findings_items),
            },
            verification_evidence={
                "task_id": task_id,
                "completed_run_ids": completed_run_ids,
                "sources_count": len(sources_data),
                "provenance_chain_length": len(provenance_chain),
                "findings_count": len(findings_items),
                "lookup": True,
                "store_census": store_census,
                "summary": summary,
            },
        ),
    }
    if not findings_items:
        response["degradations"] = [
            {
                "kind": "lookup_returned_no_findings",
                "detail": "canonical store lookup matched no stored findings",
                "store_census": store_census,
            }
        ]
    return response


# ==============================================================================
# Core Specialist Endpoints: /search, /scrape, /summarize
# ==============================================================================
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from intelx.connectors.search import WebSearchConnector
from intelx.connectors.web import HttpFetchConnector
from intelx.db.models import Claim, Source
from intelx.db.session import get_db_session


class SearchPayload(BaseModel):
    query: str = Field(..., min_length=1, max_length=1_000)
    limit: int = Field(default=10, ge=1, le=100)


class ScrapePayload(BaseModel):
    url: str = Field(..., min_length=8, max_length=2_048)
    max_bytes: int = Field(default=2_000_000, ge=1, le=10_000_000)


class SummarizePayload(BaseModel):
    text: str | None = Field(default=None, max_length=250_000)
    query: str | None = Field(default=None, min_length=1, max_length=1_000)
    max_length: int = Field(default=500, ge=1, le=10_000)


# TASK-REL-038: durable archive of live-research runs (see live_research_store).
@root_api_router.get("/v1/research/live", tags=["Live Research Archive"])
async def list_live_research_runs(
    limit: int = Query(default=20, ge=1, le=100),
    api_key: ApiKey = Depends(get_friday_api_key),
):
    """List metadata of stored live-research runs, newest first."""
    from intelx.api.live_research_store import list_live_research

    try:
        runs = await list_live_research(limit)
    except Exception:
        logger.exception("live research archive list failed")
        raise HTTPException(status_code=503, detail="Research archive unavailable")
    return {"runs": runs, "count": len(runs)}


@root_api_router.get("/v1/research/live/{run_id}", tags=["Live Research Archive"])
async def get_live_research_run(
    run_id: str,
    api_key: ApiKey = Depends(get_friday_api_key),
):
    """Fetch one stored live-research run verbatim by its run id."""
    from intelx.api.live_research_store import fetch_live_research

    try:
        record = await fetch_live_research(run_id)
    except Exception:
        logger.exception("live research archive fetch failed for run_id=%s", run_id)
        raise HTTPException(status_code=503, detail="Research archive unavailable")
    if record is None:
        raise HTTPException(status_code=404, detail="Stored research run not found")
    return record


@root_api_router.post(
    "/search", summary="Search indexed knowledge and live web", tags=["Core Operations"]
)
@root_api_router.get(
    "/search", summary="Search indexed knowledge and live web (GET)", tags=["Core Operations"]
)
async def api_search(
    query: str | None = Query(default=None, min_length=1, max_length=1_000),
    limit: int = Query(default=10, ge=1, le=100),
    body: SearchPayload | None = None,
    session: AsyncSession = Depends(get_db_session),
) -> dict:
    """Search indexed and live-web sources with bounded results and visible partial failures."""
    from sqlalchemy import select

    search_query = (body.query if body else (query or "")).strip()
    result_limit = body.limit if body is not None else limit
    if not search_query:
        return {
            "status": "ok",
            "query": "",
            "total_results": 0,
            "results": [],
            "web_search_status": "skipped",
        }

    stmt = (
        select(Source)
        .where(
            Source.title.contains(search_query, autoescape=True)
            | Source.location.contains(search_query, autoescape=True)
        )
        .limit(result_limit)
    )
    res = await session.execute(stmt)
    sources = res.scalars().all()
    results = [
        {
            "id": s.id,
            "title": s.title,
            "url": s.location,
            "publisher": s.publisher,
            "trust_tier": str(s.trust_tier),
        }
        for s in sources
    ]

    web_search_status = "not_needed" if len(results) >= result_limit else "ok"
    if len(results) < result_limit:
        try:
            connector = WebSearchConnector()
            web_hits = await connector.fetch(search_query, max_results=result_limit - len(results))
            for hit in web_hits:
                if len(results) >= result_limit:
                    break
                results.append(
                    {
                        "id": f"web_{len(results)}",
                        "title": hit.title,
                        "url": hit.url,
                        "publisher": "web",
                        "trust_tier": "unverified",
                        "snippet": hit.snippet,
                    }
                )
        except Exception as exc:
            web_search_status = "unavailable"
            logger.warning(
                "Live web search failed for query %r (%s)",
                search_query[:120],
                type(exc).__name__,
                exc_info=True,
            )

    return {
        "status": "ok",
        "query": search_query,
        "total_results": len(results),
        "results": results[:result_limit],
        "web_search_status": web_search_status,
    }


@root_api_router.post(
    "/scrape", summary="Rate-limited web scraping and extraction", tags=["Core Operations"]
)
async def api_scrape(
    body: ScrapePayload,
) -> dict:
    """Rate-limited web scraping with robots.txt, size-capping, and SSRF socket defenses."""
    connector = HttpFetchConnector()
    try:
        fetch_res = await connector.fetch(body.url, max_bytes=body.max_bytes)
        if getattr(fetch_res, "robots_ok", True) is False:
            logger.info("Scrape denied by robots.txt for %s", body.url)
            return {
                "status": "error",
                "url": body.url,
                "error": getattr(fetch_res, "error", None) or "Disallowed by robots.txt",
                "status_code": getattr(fetch_res, "status_code", 403),
            }

        raw_content = getattr(fetch_res, "content", b"")
        if not isinstance(raw_content, bytes):
            raise TypeError("HTTP fetch connector returned non-byte content")
        content_type = getattr(fetch_res, "content_type", "text/plain")
        from intelx.memory.normalize import normalize_text_content

        text_content = normalize_text_content(raw_content, content_type)
        title = ""
        if content_type.split(";", maxsplit=1)[0].strip().lower() == "text/html":
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(raw_content.decode("utf-8", errors="replace"), "html.parser")
            title_tag = soup.find("title")
            if title_tag is not None:
                title = title_tag.get_text(" ", strip=True)

        return {
            "status": "ok",
            "url": body.url,
            "final_url": getattr(fetch_res, "final_url", body.url),
            "title": title,
            "content_length": len(raw_content),
            "content_type": content_type,
            "text": text_content,
            "status_code": getattr(fetch_res, "status_code", 200),
        }
    except Exception as exc:
        logger.warning("Scrape failed for %s (%s)", body.url, type(exc).__name__, exc_info=True)
        return {
            "status": "error",
            "url": body.url,
            "error": str(exc),
        }


@root_api_router.post(
    "/summarize", summary="OSINT intelligence synthesis and summarization", tags=["Core Operations"]
)
async def api_summarize(
    body: SummarizePayload,
    session: AsyncSession = Depends(get_db_session),
) -> dict:
    """OSINT knowledge synthesis, evidence extraction, and claim summarization."""
    from sqlalchemy import select

    if body.text and body.text.strip():
        text_content = body.text.strip()
        summary = text_content[: body.max_length]
        if len(text_content) > body.max_length:
            summary += "..."
        return {
            "status": "ok",
            "summary": summary,
            "evidence_claims": [],
            "confidence": 0.85,
        }

    q = body.query or "intelligence summary"
    stmt = select(Claim).where(Claim.text.contains(q)).limit(5)
    claims = (await session.execute(stmt)).scalars().all()
    claims_text = [c.text for c in claims]
    summary = " ".join(claims_text) if claims_text else f"No verified claims found matching '{q}'."

    return {
        "status": "ok",
        "query": q,
        "summary": summary,
        "evidence_claims": claims_text,
        "confidence": 0.90 if claims_text else 0.50,
    }


# --- Deep Research Synthesis Engine Integration ---

@root_api_router.post("/v1/synthesis/deep-research", tags=["Deep Research Synthesis"])
async def deep_research_synthesis(
    query: str = Query(..., description="Research question or topic"),
    sources: list[dict] | None = None,
    max_sources: int = Query(20, ge=1, le=50),
):
    """Synthesize research from multiple sources with contradiction detection."""
    from intelx.agents.synthesis_engine import SynthesisEngine
    engine = SynthesisEngine()
    try:
        result = await engine.synthesize_research(
            query=query,
            sources=sources,
            max_sources=max_sources,
        )
        return {
            "status": "ok",
            "summary": result.summary,
            "key_findings": result.key_findings,
            "timeline": result.timeline,
            "contradictions": result.contradictions,
            "knowledge_gaps": result.knowledge_gaps,
            "confidence": result.confidence,
            "citations": result.citations,
            "sources_analyzed": result.sources_analyzed,
            "claims_extracted": result.claims_extracted,
        }
    except Exception as exc:
        raise HTTPException(500, f"Synthesis failed: {exc}")


@root_api_router.post("/v1/synthesis/evidence-check", tags=["Deep Research Synthesis"])
async def evidence_check(
    query: str = Query(..., description="Claim or statement to verify"),
):
    """Check a specific claim against gathered evidence."""
    from intelx.agents.synthesis_engine import SynthesisEngine
    engine = SynthesisEngine()
    try:
        result = await engine.synthesize_research(
            query=query,
            sources=[],
            max_sources=10,
        )
        return {
            "status": "ok",
            "query": query,
            "evidence_found": len(result.key_findings),
            "contradictions": len(result.contradictions),
            "confidence": result.confidence,
        }
    except Exception as exc:
        raise HTTPException(500, f"Evidence check failed: {exc}")
