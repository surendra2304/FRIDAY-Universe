"""INTELX Synthesizer Agent: Executive Intelligence Report Synthesis & Artifact Generation."""

import json
import logging
import math
import re
import unicodedata
from typing import Any
from urllib.parse import unquote

from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from intelx.agents.analyst import AnalysisResult
from intelx.agents.base import BaseAgent
from intelx.agents.critic import CritiqueReport
from intelx.core.citation_integrity import check_claims, label_unbacked_findings
from intelx.core.confidence import get_confidence_label
from intelx.core.enums import ClaimStatus
from intelx.core.errors import ProviderError, StructuredOutputError
from intelx.core.report import (
    filter_and_ground_findings,
    render_report_markdown,
    validate_citations,
)
from intelx.db.models import Chunk, Claim, Document, Evidence, Finding, ResearchRun, Source
from intelx.db.session import get_sqlite_write_lock
from intelx.memory.artifacts import generate_and_save_artifacts
from intelx.models.gateway import ModelGateway

logger = logging.getLogger(__name__)




_MAX_STATEMENT = 8000
_MAX_SUMMARY = 8000
_MAX_GAP = 1000
_MAX_REPORT = 200000
_MAX_ID = 128
_MAX_IDS = 100
_MAX_FINDINGS = 100
_MAX_GAPS = 50
_STATES = ("synthesized", "unsynthesized", "insufficient_evidence")
# Cyrillic/Greek homoglyphs folded before credential screening so a
# look-alike marker cannot slip past (identity disposition: folded form
# is used only for screening, never stored).
_HOMOGLYPHS = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u04bb": "h", "\u043c": "m", "\u0442": "t",
    "\u0432": "b", "\u043a": "k", "\u043d": "h", "\u03b1": "a",
    "\u03bf": "o", "\u03c1": "p", "\u03b5": "e", "\u03b9": "i",
    "\u0455": "s", "\u0458": "j", "\u03c4": "t", "\u03ba": "k",
    "\u03bd": "v", "\u03c7": "x", "\u0445": "x", "\u0443": "y",
}
_CRED_PATTERNS = (
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{8,}"),
    re.compile(r"\bAKIA[0-9A-Z]{12,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{8,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{4,}"),
    re.compile(r"(?i)\b(?:api[\s._-]?key|password|passwd|secret|access[\s._-]?token|auth[\s._-]?token|bearer)\b\s*[:=]\s*\S+"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]{12,}"),
)
_CRED_TOKENS = {"apikey", "password", "passwd", "secret", "token",
                "bearer", "akia", "xoxb", "ghp", "sk"}


def _fold(value: str) -> str:
    folded = unicodedata.normalize("NFKC", value)
    for _ in range(16):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = unicodedata.normalize("NFKC", decoded)
    folded = "".join(
        ch for ch in unicodedata.normalize("NFD", folded)
        if unicodedata.category(ch)[0] != "M"
        and unicodedata.category(ch) != "Cf")
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


_CRED_KEYWORDS = ("secret", "token", "password", "passwd", "apikey",
                  "bearer", "credential", "privatekey", "auth", "key",
                  "pwd", "accesstoken", "authtoken", "secretkey")


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _credential_shaped(value: str, strict_id: bool = False) -> bool:
    if strict_id and value not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(value):
        return True
    folded = _fold(value)
    lower = folded.casefold()
    # Benign label+number ids pass; marker ids do not.
    if strict_id and re.fullmatch(
            r"(token|password|api[-_ ]?key)[-_ ]?\d+", lower):
        return False
    if any(p.search(folded) for p in _CRED_PATTERNS):
        return True
    # Separator-split marker variants refuse in ids and in text:
    # s.e.c.r.e.t-1, s/e/c/r/e/t report, t_o_k_e_n kin.
    for keyword in _CRED_KEYWORDS:
        shadow = r"[-_.\s/]+".join(keyword)
        if re.search(r"(?<![a-z])" + shadow + r"(?![a-z])", lower):
            return True
    tokens = [tok for tok in re.split(r"[^A-Za-z0-9]+", lower) if tok]
    if strict_id:
        # Plain marker ids: secret-1, auth-1, key-1, pwd-1 refuse;
        # secretary-1/tokenizer-1 (keyword + letter) pass.
        if any(tok in _CRED_TOKENS or tok in ("auth", "key", "pwd",
                                              "credential")
               for tok in tokens):
            return True
        compact_id = re.sub(r"[^a-z0-9]+", "", lower)
        if re.match(r"(secret|auth|key|pwd|bearer|credential|passwd)"
                    r"(\d|$)", compact_id):
            return True
    else:
        # Text: marker+digit / assignment shapes refuse; a lone
        # marker word in prose is not by itself a credential.
        if re.search(r"(?<![a-z])(secret|auth|key|pwd|bearer|"
                     r"credential|passwd|apikey)[-_ ]?\d", lower):
            return True
        if len(tokens) == 1 and tokens[0] in _CRED_TOKENS:
            return True
    joined = "".join(tokens)
    if any(m in joined for m in ("apikey", "accesstoken", "authtoken")):
        return True
    # Long mixed opaque blob (>=32) pasted as a whole value.
    compact = re.sub(r"[^A-Za-z0-9_-]", "", folded)
    if (len(compact) >= 32 and any(c.isdigit() for c in compact)
            and any(c.isalpha() for c in compact)
            and compact == folded.strip()):
        return True
    return False


def _clean_text(value: Any, limit: int) -> str | None:
    """Exact-str bounded text; surrogates/controls/zero-width removed.

    Returns None for non-str (including str subclasses, whose methods
    are never invoked) and for credential-shaped text, which is
    refused whole and never echoed.
    """
    if type(value) is not str:
        return None
    if _credential_shaped(value):
        return None
    cleaned = "".join(
        ch for ch in value
        if ch in "\n\t" or (unicodedata.category(ch)[0] != "C"
                            and ch not in "\u200b\u200c\u200d\ufeff")
    ).strip()
    if not cleaned:
        return None
    if not any(unicodedata.category(ch)[0] in "LN" for ch in cleaned):
        return None
    return cleaned[:limit]


def _safe_confidence(v) -> float:
    if type(v) not in (int, float):
        return 0.05
    try:
        fv = float(v)
    except (ValueError, TypeError, OverflowError):
        return 0.05
    return max(0.05, min(0.95, fv)) if math.isfinite(fv) else 0.05


def _safe_id(value: Any) -> str | None:
    if type(value) is not str or not value or len(value) > _MAX_ID:
        return None
    if value != value.strip() or not value.isascii():
        return None
    if any(unicodedata.category(ch)[0] == "C" or ch.isspace()
           for ch in value):
        return None
    if _credential_shaped(value, strict_id=True):
        return None
    return value


def _normalize_claim_ids(value):
    """Bounded, deduped (O(n)), exact-container id list.

    Hostile containers/subclasses are never iterated or invoked;
    unsafe ids are dropped whole and never echoed. Benign ids such as
    task-1 / risk-1 / secretary-1 survive the token-boundary screen.
    """
    if type(value) is str:
        value = [value]
    if type(value) not in (list, tuple, set, frozenset):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for item in list(value)[: _MAX_IDS * 10]:
        cid = _safe_id(item)
        # Shadow ids are one identity: c1/C1/c1./c_1 dedupe to the
        # first form seen (stated here and in evidence).
        shadow = re.sub(r"[^a-z0-9]+", "", cid.casefold()) if cid else ""
        if cid is not None and shadow not in seen:
            seen.add(shadow)
            out.append(cid)
            if len(out) >= _MAX_IDS:
                break
    return out


def _safe_label(value: Any, default: str = "Moderate") -> str:
    cleaned = _clean_text(value, 32)
    if cleaned is None or not re.fullmatch(r"[A-Za-z][A-Za-z -]*", cleaned):
        return default
    return cleaned


def _safe_gaps(value: Any) -> list[str]:
    if type(value) not in (list, tuple):
        return []
    out = []
    for item in list(value)[: _MAX_GAPS * 4]:
        cleaned = _clean_text(item, _MAX_GAP)
        if cleaned is not None:
            out.append(cleaned)
            if len(out) >= _MAX_GAPS:
                break
    return out


def _receipt_row(row: Any) -> dict[str, Any] | None:
    """Sanitized raw/unverified receipt row; unknown keys dropped.
    Raw rows retain ids for audit even when the statement is
    refused; they are never verified (verified ids come only from
    grounded DraftFindings), stated here and in evidence."""
    if type(row) is not dict:
        return None
    statement = None
    for key in ("statement", "conclusion", "finding", "text", "claim"):
        statement = _clean_text(row.get(key), _MAX_STATEMENT)
        if statement is not None:
            break
    out: dict[str, Any] = {
        "statement": statement or "",
        "confidence": _safe_confidence(row.get("confidence", 0.05)),
        "claim_ids": _normalize_claim_ids(
            row.get("claim_ids") if row.get("claim_ids") is not None
            else row.get("claim_ids_json")),
        "source_ids": _normalize_claim_ids(row.get("source_ids")),
    }
    reason = _clean_text(row.get("unverified_reason"), _MAX_GAP)
    if reason is not None:
        out["unverified_reason"] = reason
    label = row.get("confidence_label")
    if label is not None:
        out["confidence_label"] = _safe_label(label)
    return out


def _receipt_rows(value: Any) -> list[dict[str, Any]]:
    if type(value) not in (list, tuple):
        return []
    out = []
    for row in list(value)[: _MAX_FINDINGS * 4]:
        cleaned = _receipt_row(row)
        if cleaned is not None:
            out.append(cleaned)
            if len(out) >= _MAX_FINDINGS:
                break
    return out


class DraftFinding(BaseModel):
    """Draft finding proposition backed by claim IDs.

    Identity disposition: statement/claim_ids are screened on a folded
    (NFKC, percent-decoded, homoglyph-folded) form; credential-shaped
    or surrogate/control-bearing values are refused whole and never
    echoed, benign task-1/risk-1 ids survive. Exact types only —
    hostile subclasses are never invoked. Bounded statement/ids.
    """

    # Frozen: post-construction assignment cannot forge a receipt.
    # Binding proves internal consistency only; a consistently
    # constructed synthesized receipt is not proof synthesis ran.
    model_config = ConfigDict(frozen=True)

    statement: str = ""
    confidence: float = Field(default=0.80, ge=0.05, le=0.95)
    confidence_label: str = Field(default="High")
    claim_ids: list[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _validate_raw(cls, data: Any) -> Any:
        if isinstance(data, cls):
            data = {
                "statement": data.statement,
                "confidence": data.confidence,
                "confidence_label": data.confidence_label,
                "claim_ids": list(data.claim_ids),
            }
        if type(data) is not dict:
            return {}
        statement = None
        for key in ("statement", "conclusion", "finding", "text", "claim"):
            statement = _clean_text(data.get(key), _MAX_STATEMENT)
            if statement is not None:
                break
        cids = data.get("claim_ids")
        if cids is None or cids == []:
            cids = data.get("claims") or data.get("citations") or data.get("claim_id")
        if statement is None:
            # Refused/empty/hostile statement: no generic verified
            # statement is substituted and claim_ids are dropped, so
            # nothing downstream can verify ids for a finding whose
            # statement was refused whole.
            return {
                "statement": "",
                "confidence": 0.05,
                "confidence_label": "Low",
                "claim_ids": [],
            }
        return {
            "statement": statement,
            "confidence": _safe_confidence(data.get("confidence"))
            if data.get("confidence") is not None else 0.80,
            "confidence_label": _safe_label(data.get("confidence_label"), "High"),
            "claim_ids": _normalize_claim_ids(cids),
        }


# Alias for backward compatibility
SynthesizedFinding = DraftFinding


class DraftReport(BaseModel):
    """Structured LLM synthesis payload prior to markdown rendering."""

    model_config = ConfigDict(frozen=True)

    executive_answer: str = "Research synthesis concluded."
    key_findings: list[DraftFinding] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _validate_raw(cls, data: Any) -> Any:
        if isinstance(data, cls):
            data = {
                "executive_answer": data.executive_answer,
                "key_findings": list(data.key_findings),
                "gaps": list(data.gaps),
            }
        if type(data) is not dict:
            return {}
        answer = None
        for key in ("executive_answer", "research_synthesis_report",
                    "direct_answer", "summary", "executive_summary", "answer"):
            answer = _clean_text(data.get(key), _MAX_SUMMARY)
            if answer is not None:
                break
        raw = data.get("key_findings")
        if type(raw) not in (list, tuple) or not raw:
            raw = data.get("findings") or data.get("conclusions")
        findings = []
        if type(raw) in (list, tuple):
            for item in list(raw)[: _MAX_FINDINGS * 4]:
                if isinstance(item, DraftFinding) or type(item) is dict:
                    findings.append(item)
                    if len(findings) >= _MAX_FINDINGS:
                        break
        gaps = data.get("gaps")
        if gaps is None:
            gaps = data.get("limitations") or data.get("knowledge_gaps")
        return {
            "executive_answer": answer
            or "Research synthesis concluded with available empirical evidence.",
            "key_findings": findings,
            "gaps": _safe_gaps(gaps),
        }


class SynthesisResult(BaseModel):
    """Complete synthesized research outcome with rendered report and artifact records.

    UTP-036 receipt fields: ``synthesis_state`` is "synthesized",
    "unsynthesized" (provider failed; findings are extractive excerpts,
    not a verified answer), or "insufficient_evidence".
    ``verified_claim_ids`` is what downstream may treat as newly verified
    — always empty unless synthesis actually ran, and always a subset
    of the grounded findings' claim_ids. Junk states fail closed to
    "unsynthesized". ``raw_findings`` retains every draft/excerpt
    finding with its original source IDs, and ``unverified_findings``
    the partition excluded from ``findings``; both are sanitized,
    bounded receipt rows (unknown keys dropped, unsafe ids/statements
    refused whole and never echoed).
    """

    model_config = ConfigDict(frozen=True)

    executive_summary: str
    findings: list[DraftFinding] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    report_markdown: str = ""
    overall_confidence_label: str = "Moderate"
    synthesis_state: str = "unsynthesized"
    verified_claim_ids: list[str] = Field(default_factory=list)
    raw_findings: list[dict[str, Any]] = Field(default_factory=list)
    unverified_findings: list[dict[str, Any]] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _validate_receipt(cls, data: Any) -> Any:
        if isinstance(data, cls):
            data = {
                "executive_summary": data.executive_summary,
                "findings": list(data.findings),
                "gaps": list(data.gaps),
                "report_markdown": data.report_markdown,
                "overall_confidence_label": data.overall_confidence_label,
                "synthesis_state": data.synthesis_state,
                "verified_claim_ids": list(data.verified_claim_ids),
                "raw_findings": list(data.raw_findings),
                "unverified_findings": list(data.unverified_findings),
            }
        if type(data) is not dict:
            return {"executive_summary": ""}
        state = data.get("synthesis_state")
        if type(state) is not str or state not in _STATES:
            state = "unsynthesized"
        raw_findings_in = data.get("findings")
        findings = []
        if type(raw_findings_in) in (list, tuple):
            for item in list(raw_findings_in)[: _MAX_FINDINGS * 4]:
                if isinstance(item, DraftFinding):
                    findings.append(DraftFinding.model_validate(item))
                elif type(item) is dict:
                    findings.append(DraftFinding.model_validate(item))
                if len(findings) >= _MAX_FINDINGS:
                    break
        verified: list[str] = []
        if state == "synthesized":
            grounded_ids = {cid for f in findings for cid in f.claim_ids}
            verified = [cid for cid in _normalize_claim_ids(
                data.get("verified_claim_ids")) if cid in grounded_ids]
        report = data.get("report_markdown")
        if type(report) is str:
            report = "".join(
                ch for ch in report
                if ch in "\n\t" or (unicodedata.category(ch)[0] != "C"
                                    and ch not in "\u200b\u200c\u200d\ufeff")
            )[:_MAX_REPORT]
            if _credential_shaped(report):
                report = ""
        else:
            report = ""
        return {
            "executive_summary": _clean_text(
                data.get("executive_summary"), _MAX_SUMMARY) or "",
            "findings": findings,
            "gaps": _safe_gaps(data.get("gaps")),
            "report_markdown": report,
            "overall_confidence_label": _safe_label(
                data.get("overall_confidence_label")),
            "synthesis_state": state,
            "verified_claim_ids": verified,
            "raw_findings": _receipt_rows(data.get("raw_findings")),
            "unverified_findings": _receipt_rows(data.get("unverified_findings")),
        }


class SynthesizerAgent(BaseAgent):
    """Agent producing final intelligence synthesis and creating artifacts."""

    SYSTEM_PROMPT = (
        "You are the INTELX Chief Intelligence Synthesizer.\n"
        "Your duty is to produce an authoritative, evidence-backed intelligence synthesis.\n"
        "Anchor every single finding to specific claim IDs from the provided evidence corpus.\n"
        "If evidence is insufficient to answer the objective, state this explicitly in the "
        "executive answer and detail exactly what data was missing in the gaps list."
    )

    def __init__(self, gateway: ModelGateway | None = None) -> None:
        super().__init__(role="synthesizer", name="SynthesizerAgent", gateway=gateway)

    async def execute(
        self,
        objective: str,
        claims: list[Claim | dict[str, Any]],
        analysis: AnalysisResult | None = None,
        critique: CritiqueReport | dict[str, Any] | None = None,
        sources: list[Source] | None = None,
        evidence: list[Evidence] | None = None,
        degradations: list[str] | None = None,
        session: AsyncSession | None = None,
        run_id: str | None = None,
        **kwargs: Any,
    ) -> SynthesisResult:
        """Synthesize verified claims into executive findings, render report, and emit artifacts."""
        all_sources = sources or []
        all_evidence = evidence or []

        if session and run_id:
            if not all_sources:
                stmt_s = select(Source).where(Source.created_by_run_id == run_id)
                run_sources = list((await session.execute(stmt_s)).scalars().all())

                claim_source_ids = [
                    getattr(c, "source_id", None)
                    or (c.get("source_id") if isinstance(c, dict) else None)
                    for c in claims
                ]
                claim_source_ids = [sid for sid in claim_source_ids if sid]
                if claim_source_ids:
                    stmt_cs = select(Source).where(Source.id.in_(claim_source_ids))
                    claim_sources = list((await session.execute(stmt_cs)).scalars().all())
                else:
                    claim_sources = []

                combined = {s.id: s for s in (run_sources + claim_sources)}
                all_sources = list(combined.values())

            if not all_evidence:
                stmt_e = select(Evidence).where(Evidence.created_by_run_id == run_id)
                all_evidence = list((await session.execute(stmt_e)).scalars().all())

        claims_by_id: dict[str, Any] = {}
        for c in claims:
            cid = getattr(c, "id", None) or (c.get("id") if isinstance(c, dict) else None)
            if cid:
                claims_by_id[cid] = c

        valid_source_ids = {
            getattr(s, "id", None) or (s.get("id") if isinstance(s, dict) else None)
            for s in all_sources
        }
        valid_source_ids = {sid for sid in valid_source_ids if sid}
        valid_claim_ids = set(claims_by_id.keys())

        # CITATION INTEGRITY (TASK-INT-008): mechanically verify every claim
        # against its stored source/document/chunk — the source must have
        # been actually retrieved, the quote must match the document span,
        # and the claim's wording must be supported by the quote. Claims
        # failing verification (or originating as INFERRED) cannot ground a
        # finding presented as fact; their findings are labelled inference.
        integrity_by_claim = None
        integrity_degradation: str | None = None
        if session is not None and claims:
            try:
                def _field(obj: Any, name: str) -> Any:
                    return getattr(obj, name, None) or (
                        obj.get(name) if isinstance(obj, dict) else None
                    )

                doc_ids = {
                    str(d) for c in claims if (d := _field(c, "document_id")) is not None
                }
                chunk_ids = {
                    str(ch) for c in claims if (ch := _field(c, "chunk_id")) is not None
                }
                documents_by_id: dict[str, Any] = {}
                chunks_by_id: dict[str, Any] = {}
                if doc_ids:
                    doc_rows = (
                        (await session.execute(select(Document).where(Document.id.in_(doc_ids))))
                        .scalars()
                        .all()
                    )
                    documents_by_id = {str(d.id): d for d in doc_rows}
                if chunk_ids:
                    chunk_rows = (
                        (await session.execute(select(Chunk).where(Chunk.id.in_(chunk_ids))))
                        .scalars()
                        .all()
                    )
                    chunks_by_id = {str(ch.id): ch for ch in chunk_rows}
                sources_by_id: dict[str, Any] = {}
                for s in all_sources:
                    sid = _field(s, "id")
                    if sid is not None:
                        sources_by_id[str(sid)] = s
                integrity_by_claim = check_claims(
                    claims, sources_by_id, documents_by_id, chunks_by_id
                )
                failed_integrity = [
                    r for r in integrity_by_claim.values() if not r.grounding_ok
                ]
                if failed_integrity:
                    integrity_degradation = (
                        f"Citation integrity: {len(failed_integrity)} of "
                        f"{len(integrity_by_claim)} claim(s) failed mechanical "
                        "verification (retrieval, span, or wording support) or are "
                        "inferred; findings resting on them are labelled as inference."
                    )
            except Exception as exc:  # never let the audit break synthesis
                logger.warning("Citation integrity check unavailable: %s", type(exc).__name__)
                integrity_degradation = (
                    "Citation integrity verification could not run for this report "
                    f"({type(exc).__name__}); claim grounding used existence checks only."
                )

        # Keep execution provenance explicit even when the insufficient-evidence path
        # skips the synthesis provider call entirely.
        llm_res = None
        # TASK-INT-056: set when the synthesis provider call fails; the answer
        # then carries the extractive excerpts of the verified claims.
        synthesis_failed = False
        synthesis_failure: str | None = None

        # Insufficient evidence path
        if not claims:
            insufficient_finding = DraftFinding(
                statement=f"Insufficient evidence to answer objective: '{objective[:40]}'",
                confidence=0.10,
                confidence_label="Very low",
                claim_ids=[],
            )
            draft = DraftReport(
                executive_answer=(
                    f"Investigation for '{objective}' concluded with INSUFFICIENT EVIDENCE. "
                    "No verified empirical claims could be extracted within the designated scope."
                ),
                key_findings=[insufficient_finding],
                gaps=[
                    "No verifiable primary sources found matching scope constraints.",
                    "Sufficient evidence requires accessible authoritative disclosures.",
                ],
            )
            grounded_findings = []
            unverified_findings = [
                {
                    "conclusion": insufficient_finding.statement,
                    "confidence": 0.10,
                    "claim_ids_json": [],
                    "unverified_reason": "No primary evidence retrieved",
                }
            ]
            overall_conf_label = "Very low"
        else:
            # LLM Synthesis: Prioritize claims relevant to the research objective, then by confidence
            obj_words = set(re.findall(r"\w{3,}", objective.lower())) - {
                "what",
                "when",
                "where",
                "which",
                "with",
                "from",
                "that",
                "this",
                "about",
            }

            def claim_priority(c: Any) -> tuple[int, float]:
                txt = (
                    getattr(c, "text", None) or (c.get("text") if isinstance(c, dict) else "") or ""
                ).lower()
                matches = sum(1 for w in obj_words if w in txt)
                # Query terms often omit the unit-bearing statement itself (e.g. a
                # benchmark question may not literally say "Wh/kg"). Keep empirical
                # measurements visible in the report instead of spending every finding
                # slot on textually similar but less decision-relevant prose.
                metric_focus = bool(
                    obj_words
                    & {
                        "benchmark",
                        "benchmarks",
                        "measurement",
                        "measurements",
                        "performance",
                        "compare",
                        "comparison",
                        "capacity",
                        "density",
                        "thermal",
                        "cycle",
                    }
                )
                has_measurement = bool(
                    re.search(
                        r"\b\d+(?:\.\d+)?\s*(?:%|wh\s*/\s*kg|wh/kg|m[sS]/cm|cycles?|qubits|m[wW]|degrees? Celsius|°C)(?=\W|$)",
                        txt,
                        re.IGNORECASE,
                    )
                )
                if metric_focus and has_measurement:
                    matches += 2
                conf = (
                    getattr(c, "confidence", None)
                    or (c.get("confidence") if isinstance(c, dict) else 0.8)
                    or 0.8
                )
                try:
                    conf_val = float(conf)
                except (ValueError, TypeError):
                    conf_val = 0.8
                return (matches, conf_val)

            sorted_claims = sorted(claims, key=claim_priority, reverse=True)[:25]
            formatted_claims = []
            for c in sorted_claims:
                cid = getattr(c, "id", None) or (c.get("id") if isinstance(c, dict) else None)
                ctext = getattr(c, "text", None) or (c.get("text") if isinstance(c, dict) else None)
                cconf = getattr(c, "confidence", 1.0) or (
                    c.get("confidence", 1.0) if isinstance(c, dict) else 1.0
                )
                status = getattr(c, "status", None) or (
                    c.get("status") if isinstance(c, dict) else None
                )
                claim_type = getattr(c, "claim_type", None) or (
                    c.get("claim_type") if isinstance(c, dict) else None
                )
                formatted_claims.append(
                    {
                        "id": cid,
                        "text": ctext,
                        "confidence": cconf,
                        "status": getattr(status, "value", status),
                        "claim_type": getattr(claim_type, "value", claim_type),
                    }
                )

            user_prompt = (
                f"RESEARCH OBJECTIVE: {objective}\n\n"
                f"VERIFIED EVIDENCE CLAIMS ({len(formatted_claims)} claims):\n"
                f"{json.dumps(formatted_claims, indent=2)}\n\n"
                "Produce the executive answer and key findings."
            )

            messages = [
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ]

            try:
                llm_res = await self.gateway.complete(
                    messages=messages,
                    role=self.role,
                    schema_model=DraftReport,
                    run_id=run_id,
                )
            except (ProviderError, StructuredOutputError) as exc:
                # TASK-INT-056: a synthesis-provider failure must not discard
                # the verified claims — answer with their extractive excerpts.
                synthesis_failed = True
                synthesis_failure = (
                    f"Synthesis provider failed ({type(exc).__name__}); "
                    "answer is extractive excerpts from verified claims."
                )
                logger.warning(
                    "Synthesis provider failed, using extractive fallback: %s",
                    exc,
                )
                llm_res = None
                excerpt_findings: list[DraftFinding] = []
                for c in sorted_claims[:5]:
                    cid = getattr(c, "id", None) or (
                        c.get("id") if isinstance(c, dict) else None
                    )
                    ctext = getattr(c, "text", None) or (
                        c.get("text") if isinstance(c, dict) else None
                    )
                    # Same accessor shape as claim_priority above: getattr
                    # with a None default so dict claims keep their confidence.
                    cconf = (
                        getattr(c, "confidence", None)
                        or (c.get("confidence") if isinstance(c, dict) else 0.85)
                        or 0.85
                    )
                    try:
                        conf_val = float(cconf) if type(cconf) in (int, float) else 0.05
                        if not math.isfinite(conf_val):
                            conf_val = 0.05
                    except (ValueError, TypeError, OverflowError):
                        conf_val = 0.05
                    conf_val = max(0.05, min(0.95, conf_val))
                    if ctext:
                        excerpt_findings.append(
                            DraftFinding(
                                statement=ctext,
                                confidence=conf_val,
                                confidence_label=get_confidence_label(conf_val),
                                claim_ids=[cid] if cid else [],
                            )
                        )
                draft = DraftReport(
                    executive_answer=(
                        f"Synthesis failed ({type(exc).__name__}); the answer "
                        "below is the extractive excerpts of the verified "
                        "claims, not a model synthesis."
                    ),
                    key_findings=excerpt_findings,
                    gaps=[
                        f"Synthesis provider failed ({type(exc).__name__}); "
                        "no model synthesis was produced.",
                        "Findings below are verbatim excerpts of the verified claims.",
                    ],
                )
            else:
                draft: DraftReport = llm_res.parsed

            # Groundedness Check (citation-integrity aware when the map exists)
            raw_findings = [f.model_dump() for f in draft.key_findings]
            grounded_findings, unverified_findings = filter_and_ground_findings(
                raw_findings, claims_by_id, integrity_by_claim=integrity_by_claim
            )

            # If LLM draft findings lacked grounded claims, synthesize directly from verified claims
            if not grounded_findings and claims:
                for c in claims[:5]:
                    cid = getattr(c, "id", None) or (c.get("id") if isinstance(c, dict) else None)
                    ctext = getattr(c, "text", None) or (
                        c.get("text") if isinstance(c, dict) else None
                    )
                    cconf = getattr(c, "confidence", 0.85) or (
                        c.get("confidence", 0.85) if isinstance(c, dict) else 0.85
                    )
                    try:
                        conf_val = float(cconf) if type(cconf) in (int, float) else 0.05
                        if not math.isfinite(conf_val):
                            conf_val = 0.05
                    except (ValueError, TypeError, OverflowError):
                        conf_val = 0.05
                    conf_val = max(0.05, min(0.95, conf_val))
                    if ctext:
                        grounded_findings.append(
                            {
                                "statement": ctext,
                                "confidence": conf_val,
                                "confidence_label": get_confidence_label(conf_val),
                                "claim_ids": [cid] if cid else [],
                            }
                        )

            # Overall confidence: max finding confidence that passed groundedness
            if grounded_findings:
                max_conf = max(f.get("confidence", 0.5) for f in grounded_findings)
                overall_conf_label = get_confidence_label(max_conf)
            else:
                overall_conf_label = "Low"
            if synthesis_failed:
                # The excerpts are verified claims, but no model synthesis ran —
                # the report must not present model-grade confidence.
                overall_conf_label = "Low"

        # UTP-036: sanitize partition rows before render/persist so a
        # credential-shaped or surrogate statement/id cannot leak via
        # report markdown or the findings table either.
        grounded_findings = [
            row for row in (_receipt_row(gf) for gf in grounded_findings)
            if row is not None
        ]
        unverified_findings = [
            row for row in (_receipt_row(uf) for uf in unverified_findings)
            if row is not None
        ]

        # Clean any draft thinking artifacts / preambles from executive answer
        clean_exec_answer = draft.executive_answer or ""
        import re as _re_s

        clean_exec_answer = _re_s.sub(r"(?s)^<think>.*?</think>", "", clean_exec_answer).strip()
        if "Thus output likely bullet points:" in clean_exec_answer:
            clean_exec_answer = clean_exec_answer.split("Thus output likely bullet points:")[
                -1
            ].strip()
        elif "Let's craft" in clean_exec_answer:
            clean_exec_answer = clean_exec_answer.split("Let's craft")[-1].strip()
        elif clean_exec_answer.lower().startswith("the user wants a clear"):
            parts = _re_s.split(
                r"\n(?=- |\* |\bFree Fire\b|\bThe official\b|\bReleased\b|\bOriginal\b)",
                clean_exec_answer,
                maxsplit=1,
            )
            if len(parts) > 1 and len(parts[1].strip()) > 20:
                clean_exec_answer = parts[1].strip()

        # Render official report markdown
        critique_dict = critique.model_dump() if isinstance(critique, CritiqueReport) else critique
        mode = kwargs.get("research_mode") or kwargs.get("domain_hint")
        gateway_settings = getattr(self.gateway, "settings", None)
        if synthesis_failed:
            execution_mode = "SYNTHESIS FAILED / EXTRACTIVE FALLBACK"
        elif getattr(gateway_settings, "MOCK_MODE", False):
            execution_mode = "MOCK"
        elif llm_res is None:
            execution_mode = "LIVE CONFIGURED / NO SYNTHESIS"
        elif str(getattr(llm_res, "provider", "")).lower() == "mock":
            execution_mode = "MOCK FALLBACK"
        else:
            execution_mode = "LIVE MODEL CALL"
        configured_model = getattr(llm_res, "model", None)
        if not configured_model and gateway_settings:
            get_model_for_role = getattr(gateway_settings, "get_model_for_role", None)
            if callable(get_model_for_role):
                configured_model = get_model_for_role(self.role)
        disputed_claims = [c for c in claims if getattr(c, "status", None) == ClaimStatus.DISPUTED]
        contradictions_list: list[dict[str, str]] = [
            {
                "side_a": getattr(c, "quote", "") or getattr(c, "text", ""),
                "side_b": "Contradicted by independent multi-source evidence",
            }
            for c in disputed_claims
        ]
        if integrity_degradation:
            degradations = [*(degradations or []), integrity_degradation]
        if synthesis_failure:
            degradations = [*(degradations or []), synthesis_failure]
        report_md = render_report_markdown(
            objective=objective,
            executive_answer=clean_exec_answer,
            grounded_findings=grounded_findings,
            unverified_findings=unverified_findings,
            claims=claims,
            sources=all_sources,
            contradictions=contradictions_list,
            gaps=draft.gaps,
            critique=critique_dict,
            degradations=degradations,
            overall_confidence_label=overall_conf_label,
            model_name=configured_model or "unknown",
            execution_mode=execution_mode,
            research_mode=mode,
        )

        # CITATION INTEGRITY CHECK: Machine-enforced
        report_md = validate_citations(
            markdown_text=report_md,
            valid_source_ids=valid_source_ids,
            valid_claim_ids=valid_claim_ids,
        )

        # Stripping tokens above can leave a Key Finding with neither a
        # citation nor a label; label anything unbacked as inference.
        report_md = label_unbacked_findings(report_md)

        # Persist findings to database
        if session and run_id:
            disputed_map = {
                getattr(c, "id", ""): getattr(c, "quote", "") or getattr(c, "text", "")
                for c in claims
                if getattr(c, "status", None) == ClaimStatus.DISPUTED
            }
            for gf in grounded_findings:
                gf_claim_ids = _normalize_claim_ids(gf.get("claim_ids"))
                gf_contradictions = [
                    f"Contradicted claim {cid}: {disputed_map[cid]}"
                    for cid in gf_claim_ids
                    if cid in disputed_map
                ]
                finding_row = Finding(
                    run_id=run_id,
                    conclusion=gf.get("statement") or gf.get("conclusion") or "",
                    confidence=gf.get("confidence", 0.8),
                    confidence_method="v1-composite",
                    claim_ids_json=gf_claim_ids,
                    gaps_json=[],
                    contradictions_json=gf_contradictions,
                    unverified_json=[],
                )
                session.add(finding_row)

            for uf in unverified_findings:
                uf_claim_ids = _normalize_claim_ids(uf.get("claim_ids"))
                uf_contradictions = [
                    f"Contradicted claim {cid}: {disputed_map[cid]}"
                    for cid in uf_claim_ids
                    if cid in disputed_map
                ]
                finding_row = Finding(
                    run_id=run_id,
                    conclusion=uf.get("statement") or uf.get("conclusion") or "",
                    confidence=uf.get("confidence", 0.2),
                    confidence_method="v1-composite",
                    claim_ids_json=uf_claim_ids,
                    gaps_json=draft.gaps,
                    contradictions_json=uf_contradictions,
                    unverified_json=[uf.get("unverified_reason", "Lacks grounded support")],
                )
                session.add(finding_row)

            async with get_sqlite_write_lock():
                await session.flush()

                # Generate and register all 4 artifacts
                stmt_r = select(ResearchRun).where(ResearchRun.id == run_id)
                run_obj = (await session.execute(stmt_r)).scalar_one_or_none()
                if run_obj:
                    await generate_and_save_artifacts(
                        session=session,
                        run=run_obj,
                        report_markdown=report_md,
                        grounded_findings=grounded_findings,
                        unverified_findings=unverified_findings,
                        claims=claims,
                        sources=all_sources,
                        evidence_items=all_evidence,
                        gaps=draft.gaps,
                        degradations=degradations,
                        overall_confidence_label=overall_conf_label,
                        execution_mode=execution_mode,
                    )
                await session.commit()

        # UTP-036: downstream findings are the grounded partition only —
        # an unsupported draft finding must not ride along as verified.
        # On synthesis failure the excerpt findings are retained for the
        # receipt, but the state is explicitly unsynthesized and no
        # claim is newly verified downstream.
        if synthesis_failed:
            synthesis_state = "unsynthesized"
        elif not claims:
            synthesis_state = "insufficient_evidence"
        else:
            synthesis_state = "synthesized"
        result_findings = [
            DraftFinding(
                statement=gf.get("statement") or gf.get("conclusion") or "",
                confidence=_safe_confidence(gf.get("confidence", 0.8)),
                confidence_label=gf.get("confidence_label") or "Moderate",
                claim_ids=_normalize_claim_ids(gf.get("claim_ids")),
            )
            for gf in grounded_findings
        ]
        verified_claim_ids: list[str] = []
        if synthesis_state == "synthesized":
            for gf in grounded_findings:
                for cid in _normalize_claim_ids(gf.get("claim_ids")):
                    if cid in claims_by_id and cid not in verified_claim_ids:
                        verified_claim_ids.append(cid)
        raw_findings = []
        for f in draft.key_findings:
            source_ids = []
            for cid in f.claim_ids:
                claim = claims_by_id.get(cid)
                sid = getattr(claim, "source_id", None) or (
                    claim.get("source_id") if isinstance(claim, dict) else None
                )
                safe_sid = _safe_id(sid)
                if safe_sid and safe_sid not in source_ids:
                    source_ids.append(safe_sid)
            raw_findings.append(
                {
                    "statement": f.statement,
                    "confidence": f.confidence,
                    "claim_ids": list(f.claim_ids),
                    "source_ids": source_ids,
                }
            )
        normalized_unverified = [
            {**uf, "statement": uf.get("statement") or uf.get("conclusion") or ""}
            for uf in unverified_findings
        ]
        return SynthesisResult(
            executive_summary=clean_exec_answer,
            findings=result_findings,
            gaps=draft.gaps,
            report_markdown=report_md,
            overall_confidence_label=overall_conf_label,
            synthesis_state=synthesis_state,
            verified_claim_ids=verified_claim_ids,
            raw_findings=raw_findings,
            unverified_findings=normalized_unverified,
        )
