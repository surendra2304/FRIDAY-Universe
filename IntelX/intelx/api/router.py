"""Main API router combining all endpoint groups."""

import logging
from datetime import timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from intelx.api.v1 import v1_router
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


def _lookup_claim_ids(value) -> list[str]:
    """Stored citation references must be an explicit list of claim IDs."""
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        return []
    return list(dict.fromkeys(value))


def _lookup_citable_sources(sources):
    # A repeated source ID must identify the same location. Conflicting
    # adapter rows cannot establish a verified citation even if both URLs
    # look valid. Identical retries remain harmless.
    by_id = {}
    conflicts = set()
    for source in sources:
        if not isinstance(source.location, str) or not source.location.strip():
            continue
        key = str(source.id)
        prior = by_id.get(key)
        if prior is not None and prior.location != source.location:
            conflicts.add(key)
        else:
            by_id[key] = source
    return {key: source for key, source in by_id.items() if key not in conflicts}


def _lookup_citable_claims(claims):
    """Deduplicate identical claim rows; withhold ambiguous claim identities."""
    by_id = {}
    fingerprints = {}
    conflicts = set()
    for claim in claims:
        key = str(claim.id)
        fingerprint = (
            str(getattr(claim.status, "value", claim.status)).upper(),
            str(claim.source_id), str(claim.document_id), str(getattr(claim, "run_id", None)),
            claim.text, claim.quote, claim.span_start, claim.span_end,
            getattr(claim, "confidence", None),
        )
        if key in fingerprints and fingerprints[key] != fingerprint:
            conflicts.add(key)
        else:
            fingerprints[key] = fingerprint
            by_id.setdefault(key, claim)
    return {
        key: claim for key, claim in by_id.items()
        if key not in conflicts and fingerprints[key][0] == "ACTIVE"
        and isinstance(claim.text, str) and bool(claim.text.strip())
    }


def _lookup_findings_with_citations(findings, claims, sources):
    """Pair stored conclusions only with active claims and resolvable citations."""
    claims_by_id = _lookup_citable_claims(claims)
    sources_by_id = _lookup_citable_sources(sources)

    def usable_statement(statement, confidence):
        return (
            isinstance(statement, str)
            and bool(statement.strip())
            and isinstance(confidence, (int, float))
            and not isinstance(confidence, bool)
            and 0.0 <= confidence <= 1.0
        )

    def make_item(statement, confidence, claim_ids, threshold):
        citations = {}
        cited_claim_ids = []
        fully_sourced = bool(claim_ids)
        for claim_id in claim_ids:
            claim = claims_by_id.get(str(claim_id))
            source = sources_by_id.get(str(claim.source_id)) if claim else None
            if source is None:
                fully_sourced = False
                continue
            cited_claim_ids.append(str(claim_id))
            citations[str(source.id)] = {
                "source_id": source.id,
                "source_title": source.title or "Source Document",
                "source_url": source.location,
            }
        return {
            "statement": statement,
            "confidence": confidence,
            "confidence_score": confidence,
            "status": "verified" if fully_sourced and confidence >= threshold else "inference",
            "claim_ids": cited_claim_ids,
            "citations": list(citations.values()),
        }

    if findings:
        return [
            make_item(f.conclusion, f.confidence, _lookup_claim_ids(f.claim_ids_json), 0.70)
            for f in findings
            if usable_statement(f.conclusion, f.confidence)
        ]
    return [
        make_item(c.text, c.confidence, [c.id], 0.75)
        for c in claims_by_id.values()
        if usable_statement(c.text, c.confidence)
    ][:5]


@root_api_router.post("/v1/task/execute", tags=["Universal Task Protocol"])
async def execute_task(body: dict, request: Request, api_key: ApiKey = Depends(get_friday_api_key)):
    """Universal Task Protocol endpoint for IntelX."""
    import time

    from sqlalchemy import select

    from intelx.agents.citations import export_spoken_citations, export_text_citations
    from intelx.core.enums import ClaimStatus, RunOutcome, RunStatus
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
    query_fields = ("query", "question", "prompt", "topic")
    query_field = next((field for field in query_fields if field in payload), None)
    if query_field is None:
        # The legacy no-query request intentionally lists recent scoped runs.
        query, query_terms = "Macro intelligence", []
    else:
        query = payload[query_field]
        if not isinstance(query, str) or len(query) > 1_000:
            raise HTTPException(422, "Research query must be text of at most 1000 characters")
        query = query.strip()
        words = (word.strip(".,:;!?()[]{}\\\"'") for word in query.split())
        query_terms = [word for word in words if any(char.isalnum() for char in word)][:6]
        if not query_terms:
            raise HTTPException(422, "Research query must contain a letter or number")

    async with sessionmaker() as session:
        # Restrict summaries to completed runs owned by this integration key (or all runs for admins).
        key_role = getattr(api_key.role, "value", api_key.role)
        run_stmt = select(ResearchRun.id).where(ResearchRun.status == RunStatus.COMPLETED)
        is_admin = str(key_role).lower() == "admin"
        if not is_admin:
            run_stmt = run_stmt.where(ResearchRun.created_by == api_key.name)

        if query_terms:
            from sqlalchemy import or_

            run_stmt = run_stmt.where(
                or_(*(ResearchRun.objective.icontains(word, autoescape=True) for word in query_terms))
            )
        run_stmt = run_stmt.order_by(ResearchRun.created_at.desc()).limit(20)
        run_ids = list((await session.execute(run_stmt)).scalars().all())

        if run_ids:
            claims_stmt = (
                select(Claim)
                .where(Claim.run_id.in_(run_ids), Claim.status == ClaimStatus.ACTIVE)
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
            needed_claim_ids = {
                claim_id for finding in findings for claim_id in _lookup_claim_ids(finding.claim_ids_json)
            }
            known_claim_ids = {claim.id for claim in claims}
            missing_claim_ids = needed_claim_ids - known_claim_ids
            if missing_claim_ids:
                extra_stmt = select(Claim).where(
                    Claim.id.in_(missing_claim_ids), Claim.run_id.in_(run_ids),
                    Claim.status == ClaimStatus.ACTIVE,
                )
                claims.extend((await session.execute(extra_stmt)).scalars().all())
            source_ids = {claim.source_id for claim in claims}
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
        else:
            claims = []
            findings = []
            sources = []

        findings_items = _lookup_findings_with_citations(findings, claims, sources)
        cited_source_ids = {
            str(citation["source_id"]) for finding in findings_items for citation in finding["citations"]
        }

        cited_claim_ids = {
            claim_id for item in findings_items for claim_id in item["claim_ids"]
        }
        cited_sources_by_id = {
            key: source for key, source in _lookup_citable_sources(sources).items()
            if key in cited_source_ids
        }
        provenance_chain = []
        for cl in [claim for key, claim in _lookup_citable_claims(claims).items()
                   if key in cited_claim_ids][:10]:
            matching_s = cited_sources_by_id.get(str(cl.source_id))
            if matching_s is None:
                continue
            provenance_chain.append(
                {
                    "claim_id": cl.id,
                    "claim_text": cl.text,
                    "quote": cl.quote,
                    "span_start": cl.span_start,
                    "span_end": cl.span_end,
                    "document_id": cl.document_id,
                    "source_id": matching_s.id,
                    "source_title": matching_s.title or "Source Document",
                    "source_url": matching_s.location,
                    "publisher": matching_s.publisher,
                }
            )

        sources_data = [
            {
                "id": s.id,
                "title": s.title,
                "url": s.location,
                "publisher": s.publisher,
                "trust_tier": str(s.trust_tier),
            }
            for s in cited_sources_by_id.values()
        ]

        cited_sources = list(cited_sources_by_id.values())
        spoken_summary = export_spoken_citations(findings_items, cited_sources)
        text_response = export_text_citations(findings_items, cited_sources)

        # TASK-INT-011: this action is a read-only lookup over the
        # canonical store, not fresh research. Report the store's actual
        # contents so an empty (or thin) result can never again dress
        # itself as synthesis: TASK-INT-008 found all seven tables empty
        # in production while this action returned SUCCESS.
        store_census = {}
        if is_admin:
            from sqlalchemy import func as _func

            for label, model in (
                ("research_runs", ResearchRun),
                ("sources", Source),
                ("documents", Document),
                ("chunks", Chunk),
                ("claims", Claim),
                ("evidence", Evidence),
                ("findings", Finding),
            ):
                store_census[label] = int(
                    (await session.execute(select(_func.count()).select_from(model))).scalar_one()
                )

    lat = int((time.time() - t0) * 1000)
    summary = (
        f"IntelX canonical-store lookup for query '{query}': {len(findings_items)} stored "
        f"finding(s) from {len(run_ids)} completed run(s). This is a lookup of previously "
        "stored research, not fresh research."
    )
    if is_admin:
        summary += (
            f" The canonical store currently holds {store_census['research_runs']} run(s), "
            f"{store_census['claims']} claim(s) and {store_census['findings']} finding(s)."
        )
    census_fields = {
        "store_census": store_census,
        "store_census_scope": "global_admin" if is_admin else "not_exposed",
    }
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
                "query_mode": "keyword_match" if query_terms else "recent_scoped_runs",
                "fresh_research": False,
                "matched_run_ids": completed_run_ids,
                **census_fields,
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
                **census_fields,
                "summary": summary,
            },
        ),
    }
    if not findings_items:
        response["degradations"] = [
            {
                "kind": "lookup_returned_no_findings",
                "detail": "canonical store lookup matched no stored findings",
                **census_fields,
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
