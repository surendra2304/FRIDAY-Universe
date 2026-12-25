"""Read-only latest completed canonical research report, with stored source evidence.

This endpoint never executes research, fetches a URL, writes a research row,
or substitutes an older run when the latest one has no usable evidence.
"""
from __future__ import annotations

import asyncio
import ipaddress
import logging
import re
import time
from weakref import WeakSet
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlsplit

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from intelx.core.auth import get_friday_api_key
from intelx.core.citation_integrity import check_claim
from intelx.core.enums import EvidenceSupportType, RunOutcome, RunStatus
from intelx.db.models import ApiKey, Chunk, Claim, Document, Evidence, Finding, ResearchRun, Source

router = APIRouter()
logger = logging.getLogger(__name__)
MAX_REPORTS = 10
MAX_CLAIMS = 60
MAX_EVIDENCE_ROWS = 120
STALE_AFTER = timedelta(hours=24)
READ_DEADLINE_SECONDS = 5.0
READ_MAX_AGE_SECONDS = 15.0
# One active read and at most one detached stale read. A caller timeout
# never cancels checkout; the driver-owned task closes its own session.
_pending_report_read: asyncio.Task | None = None
_pending_report_started = 0.0
_detached_report_read: asyncio.Task | None = None
_abandoned_report_reads: WeakSet[asyncio.Task] = WeakSet()


@dataclass(frozen=True, slots=True)
class ReadPrincipal:
    name: str | None
    role: str
    key_id: str | None
    tenant_id: str | None


FRIDAY_CREATOR = "friday-delegation"


def _enum_value(value):
    return str(getattr(value, "value", value) or "").upper()


def _principal_denial(principal: ReadPrincipal) -> str | None:
    if principal.name != FRIDAY_CREATOR:
        return "principal_name_mismatch"
    if principal.role != "MEMBER":
        return "principal_role_not_member"
    if principal.tenant_id != "default":
        return "principal_tenant_mismatch"
    if not isinstance(principal.key_id, str) or not principal.key_id.strip():
        return "principal_id_missing"
    return None


def _deny(reason: str) -> HTTPException:
    # Stable server-only category; never log identity values, credential data,
    # query contents, report IDs or data about any other credential.
    logger.info("intelx_owner_read_receipt status=403 reason=%s", reason)
    return HTTPException(status_code=403, detail="Research identity unavailable")


def _contains_private_url_parameters(url) -> bool:
    """Reject credential-bearing query/fragment fields; a link is never fetched."""
    sensitive = {"token", "access_token", "refresh_token", "id_token", "api_key", "apikey",
                 "key", "auth", "authorization", "signature", "sig", "credential", "credentials",
                 "password", "passwd", "secret", "session", "sessionid", "session_id", "jwt",
                 "client_secret", "code", "sas", "access_key"}
    try:
        for part in (url.query, url.fragment):
            for key, _ in parse_qsl(part, keep_blank_values=True, max_num_fields=64):
                name = key.strip().lower().replace("-", "_")
                if name in sensitive or name.startswith(("x_amz_", "x_goog_", "oauth_", "awsaccesskeyid")):
                    return True
    except ValueError:
        return True
    return False


def _public_reference(value) -> bool:
    """Syntactic public reference gate; no DNS lookup or fetch is performed."""
    if (not isinstance(value, str) or not value or len(value) > 2048
            or any(ord(c) <= 32 or ord(c) == 127 for c in value)
            or any(c in value for c in ("\\", "<", ">"))):
        return False
    try:
        url = urlsplit(value)
        if (url.scheme not in {"http", "https"} or not url.hostname
                or url.username is not None or url.password is not None):
            return False
        # malformed port and credentials never surface
        _ = url.port
        if _contains_private_url_parameters(url):
            return False
        hostname = url.hostname.rstrip(".").lower()
        try:
            address = ipaddress.ip_address(hostname)
            return address.is_global and not address.is_multicast and not address.is_unspecified
        except ValueError:
            labels = hostname.split(".")
            # Reject alternate numeric IP spellings and local/private-looking
            # suffixes without pretending this syntactic check verifies DNS.
            return (len(labels) >= 2 and bool(re.fullmatch(r"[a-z][a-z0-9-]*", labels[-1]))
                    and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", x) for x in labels)
                    and labels[-1] not in {"local","localhost","internal","lan","home","test","invalid"}
                    and hostname != "home.arpa" and not hostname.endswith(".home.arpa"))
    except (ValueError, UnicodeError):
        return False


def _empty(reason: str, **extra) -> dict:
    return {
        "status": "no_evidence",
        "fresh_research": False,
        "run_id": None,
        "objective": None,
        "completed_at": None,
        "findings": [],
        "sources": [],
        "reasons": [reason],
        "truncated": False,
        **extra,
    }


def _utc_stamp(value):
    if not isinstance(value, datetime):
        return None
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


async def read_latest_report(session: AsyncSession, api_key: ReadPrincipal, limit: int = 10, *, now=None) -> dict:
    """Read only canonical reports attributable to the dedicated FRIDAY key."""
    query = select(ResearchRun).where(
        ResearchRun.status == RunStatus.COMPLETED,
        ResearchRun.completed_at.is_not(None),
    )
    if (reason := _principal_denial(api_key)) is not None:
        raise _deny(reason)
    # Historical rows carry only creator name, not an immutable key ID or tenant.
    # If two credentials (including revoked historical keys) ever shared that
    # name, ownership cannot be inferred safely. Never choose one arbitrarily.
    creators = list((await session.execute(
        select(ApiKey.id, ApiKey.role, ApiKey.tenant_id, ApiKey.is_active, ApiKey.revoked)
        .where(ApiKey.name == FRIDAY_CREATOR).limit(2)
    )).all())
    if len(creators) != 1:
        raise _deny("creator_mapping_unconfirmed")
    if creators[0][0] != api_key.key_id:
        raise _deny("creator_key_mismatch")
    if _enum_value(creators[0][1]) != "MEMBER" or creators[0][2] != "default":
        raise _deny("creator_role_or_tenant_changed")
    if creators[0][3] is not True or creators[0][4] is not False:
        raise _deny("creator_activity_changed")
    query = query.where(ResearchRun.created_by == FRIDAY_CREATOR)
    query = query.order_by(ResearchRun.completed_at.desc(), ResearchRun.id.desc()).limit(1)
    run = (await session.execute(query)).scalars().first()
    if run is None:
        return _empty("no_completed_report")

    completed_at = _utc_stamp(run.completed_at)
    current = _utc_stamp(now) if now is not None else datetime.now(timezone.utc)
    created_at = _utc_stamp(run.created_at)
    started_at = _utc_stamp(run.started_at) if run.started_at is not None else None
    if (completed_at is None or current is None or completed_at > current
            or created_at is None or created_at > completed_at
            or (run.started_at is not None and (started_at is None or not created_at <= started_at <= completed_at))):
        return _empty("invalid_completion_timestamp", run_id=run.id)
    stale = current - completed_at > STALE_AFTER
    metadata = {
        "run_id": run.id,
        "objective": str(run.objective or "")[:4000],
        "completed_at": completed_at.isoformat(),
        "stale": stale,
        "age_seconds": int((current - completed_at).total_seconds()),
        "outcome": _enum_value(run.outcome),
    }

    # COMPLETED records execution state, not a substantiated answer. A run
    # that ended with contradiction/insufficient evidence (or no outcome)
    # must not become an "ok" report merely because some claims have spans.
    # Preserve the newest run's identity and outcome, never borrow an older
    # answer or start new research.
    if metadata["outcome"] != RunOutcome.ANSWERED.value:
        return _empty("latest_completed_run_did_not_answer", **metadata)

    reports = list((await session.execute(
        select(Finding).where(Finding.run_id == run.id)
        .order_by(Finding.created_at.desc(), Finding.id.desc()).limit(MAX_REPORTS + 1)
    )).scalars().all())
    truncated = len(reports) > MAX_REPORTS
    claim_to_reports: dict[str, list[str]] = {}
    report_stamps = {}
    temporal_rejection = False
    causal_rejection = False
    reference_rejection = False
    for report in reports[:MAX_REPORTS]:
        report_stamp = _utc_stamp(report.created_at)
        if report_stamp is None or report_stamp > completed_at:
            temporal_rejection = True
            continue
        if report_stamp < created_at:
            causal_rejection = True
            continue
        report_stamps[report.id] = report_stamp
        claim_ids = report.claim_ids_json
        if not isinstance(claim_ids, list):
            reference_rejection = True
            continue
        # A malformed/long stored collection may not widen the read.
        if len(claim_ids) > MAX_CLAIMS:
            truncated = True
        # Repeated claim IDs in one finding are one report association,
        # not additional independent report provenance.
        report_claim_ids = set()
        for claim_id in claim_ids[:MAX_CLAIMS]:
            if not isinstance(claim_id, str) or not claim_id.strip() or len(claim_id) > 36:
                reference_rejection = True
                continue
            if claim_id in report_claim_ids:
                continue
            report_claim_ids.add(claim_id)
            if claim_id not in claim_to_reports and len(claim_to_reports) >= MAX_CLAIMS:
                truncated = True
                continue
            claim_to_reports.setdefault(claim_id, []).append(report.id)

    if not claim_to_reports:
        reason = ("latest_report_has_no_precompletion_evidence" if temporal_rejection else
                  "latest_report_has_no_causally_consistent_evidence" if causal_rejection else
                  "latest_report_has_no_verified_source_references" if reference_rejection else
                  "latest_report_has_no_stored_claims")
        return _empty(reason, **metadata, truncated=truncated)

    # The selected claim, source, document, chunk and supporting evidence
    # must link to the SAME canonical run and to each other.
    rows = list((await session.execute(
        select(Claim, Source, Document, Chunk, Evidence).select_from(Claim)
        .join(Source, Source.id == Claim.source_id)
        .join(Document, Document.id == Claim.document_id)
        .join(Chunk, Chunk.id == Claim.chunk_id)
        .join(Evidence, Evidence.claim_id == Claim.id)
        .where(
            Claim.run_id == run.id,
            Claim.id.in_(list(claim_to_reports)),
            Evidence.created_by_run_id == run.id,
            Evidence.support_type == EvidenceSupportType.SUPPORTS,
            Evidence.source_id == Claim.source_id,
            Evidence.document_id == Claim.document_id,
            Evidence.chunk_id == Claim.chunk_id,
            Evidence.span_start == Claim.span_start,
            Evidence.span_end == Claim.span_end,
        )
        .order_by(Claim.created_at.desc(), Claim.id.desc(), Evidence.created_at.asc(), Evidence.id.asc())
        .limit(MAX_EVIDENCE_ROWS + 1)
    )).all())
    if len(rows) > MAX_EVIDENCE_ROWS:
        truncated = True
    findings = []
    sources = {}
    seen_claims = set()
    for claim, source, document, chunk, evidence in rows[:MAX_EVIDENCE_ROWS]:
        if claim.id in seen_claims:
            continue
        # A completed run cannot be substantiated by evidence created or
        # retrieved after its terminal timestamp. Earlier deduplicated
        # sources remain valid; no live fetch or revalidation is implied.
        stamps = tuple(_utc_stamp(value) for value in (
            source.retrieved_at, document.created_at, claim.created_at, evidence.created_at,
        ))
        if any(stamp is None or stamp > completed_at for stamp in stamps):
            temporal_rejection = True
            continue
        # Canonical projection creates source/document, then claim, supporting
        # evidence, and finally finding. Reused source/document rows may predate
        # the run, but a run-specific claim cannot precede its run or document,
        # and its evidence cannot predate the claim or support an earlier report.
        source_stamp, document_stamp, claim_stamp, evidence_stamp = stamps
        if not (source_stamp <= document_stamp <= claim_stamp <= evidence_stamp
                and created_at <= claim_stamp):
            causal_rejection = True
            continue
        report_ids = [
            report_id for report_id in claim_to_reports[claim.id]
            if evidence_stamp <= report_stamps[report_id]
        ]
        if len(report_ids) < len(claim_to_reports[claim.id]):
            causal_rejection = True
        if not report_ids:
            continue
        if not _public_reference(source.location) or source.injection_risk or _enum_value(source.trust_tier) == "BLOCKED":
            continue
        if evidence.quote != claim.quote:
            continue
        integrity = check_claim(claim, source, document, chunk)
        # A sourced inference is permitted when its stored evidence is intact,
        # but it is never relabelled as an independently verified fact.
        if not (integrity.exists and integrity.retrieved and integrity.span_verified
                and integrity.wording_supported and integrity.status_ok):
            continue
        if not (0 <= chunk.start_char < chunk.end_char <= len(document.text)
                and chunk.text == document.text[chunk.start_char:chunk.end_char]):
            continue
        if _enum_value(claim.origin) not in {"EXTRACTED", "INFERRED"}:
            continue
        seen_claims.add(claim.id)
        if len(findings) >= limit:
            truncated = True
            continue
        ref = {"id": source.id, "title": (str(source.title or "").strip()[:300] or "Source"), "url": source.location,
               "trust_tier": _enum_value(source.trust_tier)}
        sources[source.id] = ref
        findings.append({
            "claim_id": claim.id,
            "report_ids": report_ids,
            "statement": claim.text[:1500],
            "statement_truncated": len(claim.text) > 1500,
            "status": ("stored_inference" if integrity.is_inference else
                       "source_excerpt" if claim.text.strip() == claim.quote.strip() else "stored_extracted_claim"),
            "citation_status": "stored_span_verified",
            "citations": [{
                "source_id": source.id,
                "title": ref["title"],
                "url": ref["url"],
                "quote": evidence.quote[:1200],
                "quote_truncated": len(evidence.quote) > 1200,
            }],
        })

    if not findings:
        reason = ("latest_report_has_no_precompletion_evidence" if temporal_rejection else
                  "latest_report_has_no_causally_consistent_evidence" if causal_rejection else
                  "latest_report_has_no_verified_source_references")
        return _empty(reason, **metadata, truncated=truncated)
    return {
        "status": "stale" if stale else "ok",
        "fresh_research": False,
        **metadata,
        "findings": findings,
        "sources": list(sources.values()),
        "reasons": (["stored_report_older_than_24h"] if stale else [])
        + (["some_stored_claims_have_no_verified_source_references"]
           if reference_rejection or len(seen_claims) < len(claim_to_reports) else [])
        + (["some_stored_evidence_has_invalid_or_postcompletion_timestamp"] if temporal_rejection else [])
        + (["some_stored_evidence_has_inconsistent_causal_order"] if causal_rejection else []),
        "truncated": truncated,
    }


async def _read_report_in_own_session(api_key: ReadPrincipal, limit: int) -> dict:
    from intelx.db.session import get_sessionmaker

    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        return await read_latest_report(session, api_key, limit)


def _report_read_finished(task: asyncio.Task) -> None:
    global _pending_report_read, _pending_report_started, _detached_report_read
    if _pending_report_read is task:
        _pending_report_read = None
        _pending_report_started = 0.0
    if _detached_report_read is task:
        _detached_report_read = None
    # Consume exceptions from a read whose caller already timed out. No
    # raw error details are logged or returned to any subsequent identity.
    if not task.cancelled():
        task.exception()


def _unavailable(reason: str) -> HTTPException:
    return HTTPException(status_code=503, detail={
        "status": "unavailable",
        "fresh_research": False,
        "reason": reason,
    })


@router.get("/v1/research/latest", tags=["Live Research Archive"])
async def latest_research_report(
    limit: int = Query(default=10, ge=1, le=20),
    api_key: ApiKey = Depends(get_friday_api_key),
):
    """Bound the caller wait without cancelling a possibly unsafe Oracle checkout."""
    global _pending_report_read, _pending_report_started, _detached_report_read
    principal = ReadPrincipal(name=api_key.name, role=_enum_value(api_key.role),
                              key_id=api_key.id, tenant_id=api_key.tenant_id)
    if (reason := _principal_denial(principal)) is not None:
        raise _deny(reason)
    if api_key.is_active is not True or api_key.revoked is not False:
        raise _deny("principal_inactive_or_revoked")
    if _detached_report_read is not None and _detached_report_read.done():
        _detached_report_read = None
    if _pending_report_read is not None and not _pending_report_read.done():
        if _pending_report_read.get_loop() is not asyncio.get_running_loop():
            raise _unavailable("canonical_store_read_in_progress")
        stale = (READ_MAX_AGE_SECONDS > 0 and
                 time.monotonic() - _pending_report_started >= READ_MAX_AGE_SECONDS)
        if not stale or _detached_report_read is not None:
            raise _unavailable("canonical_store_read_in_progress")
        # Never attach another principal to a pending result. One stale driver
        # call may be detached; the replacement owns an independent session.
        _abandoned_report_reads.add(_pending_report_read)
        _detached_report_read = _pending_report_read
        _pending_report_read = None
        _pending_report_started = 0.0
    task = asyncio.create_task(_read_report_in_own_session(principal, limit))
    _pending_report_read = task
    _pending_report_started = time.monotonic()
    started = _pending_report_started
    task.add_done_callback(_report_read_finished)
    # Unlike wait_for(task), this never cancels an unfinished checkout.
    done, _ = await asyncio.wait({task}, timeout=READ_DEADLINE_SECONDS)
    if not done:
        raise _unavailable("canonical_store_read_deadline")
    if (task in _abandoned_report_reads or (READ_MAX_AGE_SECONDS > 0
            and time.monotonic() - started >= READ_MAX_AGE_SECONDS)):
        raise _unavailable("canonical_store_stale_read")
    try:
        result = task.result()
        result_status = result.get("status")
        if result_status in {"ok", "stale", "no_evidence"}:
            # The test-only and production report contracts have no raw data in this receipt.
            logger.info("intelx_owner_read_receipt status=200 outcome=%s findings=%d sources=%d",
                        result_status, len(result.get("findings", [])), len(result.get("sources", [])))
        return result
    except HTTPException as exc:
        # Keep only the exact known owner-mapping denial. Internal adapters
        # may raise arbitrary HTTPException payloads; never expose them.
        if exc.status_code == 403 and exc.detail == "Research identity unavailable":
            raise HTTPException(403, "Research identity unavailable") from None
        logger.warning("latest canonical research read unavailable")
        raise _unavailable("canonical_store_unavailable") from None
    except Exception:
        logger.warning("latest canonical research read unavailable")
        raise _unavailable("canonical_store_unavailable") from None
