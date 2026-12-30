"""TASK-INT-008: mechanical citation-integrity checks and the pipeline fix.

Covers the three verification levels — citation (a) exists, (b) was actually
retrieved, (c) supports the claim's wording — plus the synthesizer partition
behaviour: findings without a mechanically verified claim must be labelled
as inference, never presented as fact.
"""

from datetime import datetime, timezone

import pytest

from intelx.core.citation_integrity import (
    audit_finding,
    check_claim,
    check_claims,
    label_unbacked_findings,
)
from intelx.core.report import filter_and_ground_findings

QUOTE = "Acme Corp reported revenue of 250 million dollars in 2024"
DOC_TEXT = QUOTE + ", up from 200 million in 2023. The board approved a dividend."


def make_corpus():
    source = {"id": "src-1", "retrieved_at": "2026-11-15T00:00:00Z", "title": "Acme filing"}
    document = {"id": "doc-1", "source_id": "src-1", "text": DOC_TEXT}
    chunk = {
        "id": "chk-1",
        "document_id": "doc-1",
        "start_char": 0,
        "end_char": len(QUOTE),
        "text": QUOTE,
    }
    claim = {
        "id": "clm-1",
        "source_id": "src-1",
        "document_id": "doc-1",
        "chunk_id": "chk-1",
        "text": QUOTE,
        "quote": QUOTE,
        "span_start": 0,
        "span_end": len(QUOTE),
        "origin": "EXTRACTED",
        "status": "ACTIVE",
    }
    return claim, source, document, chunk


def corpus_maps(claim, source, document, chunk):
    return (
        {claim["id"]: claim},
        {source["id"]: source},
        {document["id"]: document},
        {chunk["id"]: chunk},
    )


# --- (a)/(b)/(c): the claim-level checks ------------------------------------


def test_clean_claim_is_grounding_ok():
    claim, source, document, chunk = make_corpus()
    result = check_claim(claim, source, document, chunk)
    assert result.exists and result.retrieved and result.span_verified
    assert result.wording_supported and not result.is_inference and result.status_ok
    assert result.grounding_ok and result.failures == ()


def test_missing_source_fails_exists():
    claim, source, document, chunk = make_corpus()
    result = check_claim(claim, None, document, chunk)
    assert not result.exists and not result.grounding_ok


def test_source_without_retrieval_timestamp_fails_retrieved():
    claim, source, document, chunk = make_corpus()
    source = {**source, "retrieved_at": None}
    result = check_claim(claim, source, document, chunk)
    assert not result.retrieved and not result.grounding_ok


@pytest.mark.parametrize("stamp", ["", "invalid", "2026-01-01",
    "2026-01-01T00:00:00", False, 123, "2027-01-01T00:00:00Z",
    datetime(2027, 1, 1, tzinfo=timezone.utc)])
def test_invalid_or_future_source_timestamp_never_grounds(stamp):
    claim, source, document, chunk = make_corpus()
    source["retrieved_at"] = stamp
    now = datetime(2026, 12, 24, tzinfo=timezone.utc)
    result = check_claim(claim, source, document, chunk, now=now)
    assert result.exists and result.span_verified and result.wording_supported
    assert not result.retrieved and not result.grounding_ok
    assert "source retrieval timestamp" in " ".join(result.failures)


@pytest.mark.parametrize("stamp", [
    "2026-12-23T23:30:00Z", "2026-12-24T05:00:00+05:30",
    datetime(2026, 12, 23, 23, 30),
    datetime(2026, 12, 23, 23, 30, tzinfo=timezone.utc)])
def test_retrieval_timestamp_accepts_recorded_utc_instant(stamp):
    claim, source, document, chunk = make_corpus()
    source["retrieved_at"] = stamp
    result = check_claim(claim, source, document, chunk,
                         now=datetime(2026, 12, 24, tzinfo=timezone.utc))
    assert result.retrieved and result.grounding_ok


def test_invalid_timestamp_cannot_promote_finding():
    claim, source, document, chunk = make_corpus()
    source["retrieved_at"] = "fabricated timestamp"
    by_claim, by_source, by_doc, by_chunk = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], by_source, by_doc, by_chunk)
    result = audit_finding({"text": QUOTE, "claim_ids": [claim["id"]]}, by_claim, integrity)
    assert result.verdict != "grounded"


def test_unfaithful_chunk_fails_retrieved():
    claim, source, document, chunk = make_corpus()
    chunk = {**chunk, "text": "tampered chunk text"}
    result = check_claim(claim, source, document, chunk)
    assert not result.retrieved and not result.grounding_ok


def test_quote_not_matching_span_fails_span():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "quote": "Acme Corp reported revenue of 999 million dollars in 2024"}
    result = check_claim(claim, source, document, chunk)
    assert not result.span_verified and not result.grounding_ok


def test_number_absent_from_quote_fails_wording():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "text": "Acme Corp reported revenue of 500 million dollars in 2024"}
    result = check_claim(claim, source, document, chunk)
    assert result.span_verified  # the quote itself is genuine
    assert not result.wording_supported and not result.grounding_ok


def test_drifted_wording_fails_wording():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "text": "The company faces imminent bankruptcy amid collapsing demand"}
    result = check_claim(claim, source, document, chunk)
    assert not result.wording_supported and not result.grounding_ok


def test_inferred_origin_never_grounds():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "origin": "INFERRED"}
    result = check_claim(claim, source, document, chunk)
    assert result.is_inference and result.span_verified
    assert not result.grounding_ok


def test_disputed_status_never_grounds():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "status": "DISPUTED"}
    result = check_claim(claim, source, document, chunk)
    assert not result.status_ok and not result.grounding_ok


def test_document_from_another_source_fails_exists():
    claim, source, document, chunk = make_corpus()
    document = {**document, "source_id": "src-other"}
    result = check_claim(claim, source, document, chunk)
    assert not result.exists and not result.grounding_ok


# --- finding-level audit -----------------------------------------------------


def test_audit_finding_grounded_by_verified_claim():
    claim, source, document, chunk = make_corpus()
    claims_by_id, sources, documents, chunks = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], sources, documents, chunks)
    support = audit_finding({"claim_ids": ["clm-1"]}, claims_by_id, integrity)
    assert support.verdict == "grounded"


def test_audit_finding_inference_only():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "origin": "INFERRED"}
    claims_by_id, sources, documents, chunks = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], sources, documents, chunks)
    support = audit_finding({"claim_ids": ["clm-1"]}, claims_by_id, integrity)
    assert support.verdict == "inference_only"


def test_audit_finding_unsupported_without_claims():
    support = audit_finding({"claim_ids": []}, {}, {})
    assert support.verdict == "unsupported"


# --- the pipeline fix: integrity-aware partition -----------------------------


def test_partition_moves_span_broken_finding_to_unverified():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "quote": "fabricated quote text"}
    claims_by_id, sources, documents, chunks = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], sources, documents, chunks)
    findings = [{"statement": "Acme revenue was 250 million.", "claim_ids": ["clm-1"]}]
    grounded, unverified = filter_and_ground_findings(
        findings, claims_by_id, integrity_by_claim=integrity
    )
    assert grounded == []
    assert len(unverified) == 1
    assert "Citation integrity check failed" in unverified[0]["unverified_reason"]


def test_partition_moves_inference_only_finding_to_unverified():
    claim, source, document, chunk = make_corpus()
    claim = {**claim, "origin": "INFERRED"}
    claims_by_id, sources, documents, chunks = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], sources, documents, chunks)
    findings = [{"statement": "Acme revenue was 250 million.", "claim_ids": ["clm-1"]}]
    grounded, unverified = filter_and_ground_findings(
        findings, claims_by_id, integrity_by_claim=integrity
    )
    assert grounded == []
    assert "inferred" in unverified[0]["unverified_reason"]


def test_partition_keeps_finding_with_one_verified_claim():
    claim, source, document, chunk = make_corpus()
    bad = {**claim, "id": "clm-2", "quote": "fabricated"}
    claims = [claim, bad]
    claims_by_id = {c["id"]: c for c in claims}
    integrity = check_claims(claims, {source["id"]: source}, {document["id"]: document}, {chunk["id"]: chunk})
    findings = [{"statement": "Acme revenue was 250 million.", "claim_ids": ["clm-2", "clm-1"]}]
    grounded, unverified = filter_and_ground_findings(
        findings, claims_by_id, integrity_by_claim=integrity
    )
    assert len(grounded) == 1 and unverified == []


def test_partition_legacy_behaviour_without_integrity_map():
    claim, source, document, chunk = make_corpus()
    claims_by_id, *_ = corpus_maps(claim, source, document, chunk)
    findings = [{"statement": "Acme revenue was 250 million.", "claim_ids": ["clm-1"]}]
    grounded, unverified = filter_and_ground_findings(findings, claims_by_id)
    assert len(grounded) == 1 and unverified == []


# --- the post-render labelling safety net ------------------------------------

REPORT = """# Research Report: Acme

## Key Findings
- Acme revenue was 250 million dollars in 2024 [Confidence: High] [C:clm-1] [S:src-1]
- Acme will surely double revenue next year [Confidence: High]
- [Inference] Acme might expand abroad [Confidence: Low]
- No verifiable key findings established within the given scope.

## Evidence Map
- A bullet outside the findings section without citations
"""


def test_label_unbacked_findings():
    labelled = label_unbacked_findings(REPORT)
    assert "- [Inference] Acme will surely double revenue next year" in labelled
    # Cited, already-labelled, placeholder and other-section lines untouched.
    assert "- Acme revenue was 250 million dollars in 2024 [Confidence: High] [C:clm-1]" in labelled
    assert "- [Inference] Acme might expand abroad" in labelled
    assert "- No verifiable key findings established" in labelled
    assert "- A bullet outside the findings section without citations" in labelled
    assert labelled.count("[Inference]") == 2


# Report-rendering evidence contract: no synthetic provider, research or storage.
@pytest.mark.parametrize("mode", [None, "SECURITY_RESEARCH", "MARKET_RESEARCH",
                                  "COMPETITIVE_RESEARCH", "TECHNICAL_RESEARCH"])
def test_report_empty_evidence_does_not_assert_consensus_or_success(mode):
    from intelx.core.enums import ResearchMode
    from intelx.core.report import render_report_markdown

    selected = getattr(ResearchMode, mode) if mode else None
    report = render_report_markdown("Synthetic topic", "No source result",
                                    [], [], [], [], research_mode=selected)
    for expected in (
        "No verifiable key findings", "No external sources ingested",
        "consensus is not established", "methodological adequacy is unverified",
        "successful completion is unverified", "coverage has not been established",
        "confidence: Unverified",
    ):
        assert expected in report
    if mode:
        assert "No separate evidence-grounded domain assessment" in report


def test_report_renderer_caller_contract_preserves_verified_citations():
    from intelx.core.enums import ResearchMode
    from intelx.core.report import render_report_markdown, validate_citations

    claim, source, document, chunk = make_corpus()
    claim["confidence"] = 0.60
    claims, sources, docs, chunks = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], sources, docs, chunks)
    finding = {"statement": QUOTE, "claim_ids": [claim["id"]], "confidence_label": "Moderate"}
    grounded, unverified = filter_and_ground_findings(
        [finding], claims, integrity_by_claim=integrity
    )
    assert grounded and not unverified
    # Same pure render, citation validation and post-render labelling sequence
    # used by the synthesizer. No synthesis/provider or database call.
    report = render_report_markdown("Synthetic topic", "Recorded evidence",
        grounded, unverified, [claim], [source], research_mode=ResearchMode.TECHNICAL_RESEARCH)
    report = validate_citations(report, valid_source_ids=set(sources), valid_claim_ids=set(claims))
    report = label_unbacked_findings(report)
    assert "[C:clm-1]" in report and "[S:src-1]" in report
    assert QUOTE in report and "[Confidence: Moderate]" in report
    assert "confidence: Moderate" in report
    assert "consensus is not established" in report
    assert "No separate evidence-grounded domain assessment" in report


def test_report_explicit_dispute_and_limitations_are_preserved():
    from intelx.core.report import render_report_markdown

    claim, source, _, _ = make_corpus()
    report = render_report_markdown("Synthetic topic", "Recorded dispute", [], [],
        [{**claim, "status": "DISPUTED"}], [source],
        contradictions=[{"side_a": "Synthetic A", "side_b": "Synthetic B"}],
        gaps=["Coverage is incomplete"], critique={"summary": "Synthetic limitation", "severity": "HIGH"},
        degradations=["Fixture fetch unavailable"])
    for expected in ("Synthetic A vs. Synthetic B", "Disputed Claim",
                     "Coverage is incomplete", "Synthetic limitation", "Fixture fetch unavailable"):
        assert expected in report
    assert "No disagreements were recorded" not in report


@pytest.mark.parametrize("case", ["unverified", "source_only", "missing_source",
                                   "missing_confidence", "missing_claim"])
def test_report_renderer_missing_evidence_is_not_high_confidence(case):
    from intelx.core.report import render_report_markdown

    claim, source, _, _ = make_corpus()
    claim["confidence"] = 0.60
    finding = {"statement": QUOTE, "claim_ids": [claim["id"]], "confidence_label": "Moderate"}
    findings, unverified, claims, sources = [finding], [], [claim], [source]
    if case == "unverified":
        findings, unverified, claims, sources = [], [{"statement": "Unverified observation", "unverified_reason": "No source"}], [], []
    elif case == "source_only":
        findings = []
    elif case == "missing_source":
        sources = []
    elif case == "missing_confidence":
        finding.pop("confidence_label")
    elif case == "missing_claim":
        finding["claim_ids"].append("missing")
    report = render_report_markdown("Synthetic topic", "Recorded evidence",
        findings, unverified, claims, sources, overall_confidence_label="High")
    if case == "missing_confidence":
        assert "[Confidence: Unverified]" in report and "[Confidence: High]" not in report
        assert "confidence: Unverified" in report
    else:
        assert "confidence: Unverified" in report
        assert "No verifiable key findings" in report
    if case == "unverified":
        assert "Unverified observation" in report
    elif case == "source_only":
        assert "Acme filing" in report
    elif case == "missing_source":
        assert "No external sources ingested" in report and "[S:src-1]" not in report
        assert "Report lacks a complete claim/source reference" in report
    elif case == "missing_claim":
        assert "[C:missing]" not in report
        assert "Report lacks a complete claim/source reference" in report


def test_report_confidence_cap_with_actual_synthesizer_fallback():
    """The caller's max label must not survive demotion of its highest claim."""
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from intelx.core import report as renderer
    from intelx.core.confidence import get_confidence_label

    # Execute only the actual pure fallback and confidence assignments. Never
    # import or instantiate SynthesizerAgent, provider, research or storage.
    source = Path(renderer.__file__).resolve().parents[1] / "agents" / "synthesizer.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    fallback = next(n for n in ast.walk(tree) if isinstance(n, ast.If)
                    and ast.unparse(n.test) == "not grounded_findings and claims")
    overall = next(n for n in ast.walk(tree) if isinstance(n, ast.If)
                   and ast.unparse(n.test) == "grounded_findings"
                   and any(isinstance(stmt, ast.Assign)
                           and any(isinstance(target, ast.Name) and target.id == "max_conf"
                                   for target in stmt.targets) for stmt in n.body))
    claim, source, _, _ = make_corpus()
    first = SimpleNamespace(**claim, confidence=0.60)
    second = SimpleNamespace(id="clm-missing-source", source_id="src-missing",
        text="Synthetic evidence missing source", quote="Synthetic evidence missing source",
        status="ACTIVE", origin="EXTRACTED", confidence=0.95)
    ns = {"claims": [first, second], "grounded_findings": [],
          "get_confidence_label": get_confidence_label}
    exec(compile(ast.Module(body=[fallback, overall], type_ignores=[]),
                 "<actual synth confidence fallback>", "exec"), ns)
    assert ns["overall_conf_label"] == "High"
    md = renderer.render_report_markdown("Synthetic topic", "Recorded evidence",
        ns["grounded_findings"], [], ns["claims"], [source],
        overall_confidence_label=ns["overall_conf_label"])
    md = renderer.validate_citations(md, {source["id"]}, {first.id, second.id})
    md = label_unbacked_findings(md)
    assert "Direct Answer (confidence: Moderate)" in md
    assert "[Confidence: Moderate]" in md and "[S:src-1]" in md
    assert "Report lacks a complete claim/source reference" in md
    assert "[S:src-missing]" not in md and "confidence: High" not in md


@pytest.mark.parametrize("score,origin,status,finding_label,overall,expected_finding,expected_overall", [
    (0.60, "EXTRACTED", "ACTIVE", "High", "High", "Moderate", "Moderate"),
    (0.90, "EXTRACTED", "ACTIVE", "High", "Low", "High", "Low"),
    (0.90, "EXTRACTED", "ACTIVE", "Low", "High", "Low", "Low"),
    (0.10, "EXTRACTED", "ACTIVE", "High", "High", "Very low", "Very low"),
    (None, "EXTRACTED", "ACTIVE", "High", "High", "Unverified", "Unverified"),
    (float("nan"), "EXTRACTED", "ACTIVE", "High", "High", "Unverified", "Unverified"),
    (True, "EXTRACTED", "ACTIVE", "High", "High", "Unverified", "Unverified"),
    ("0.95", "EXTRACTED", "ACTIVE", "High", "High", "Unverified", "Unverified"),
    (1.5, "EXTRACTED", "ACTIVE", "High", "High", "Unverified", "Unverified"),
    (0.95, "INFERRED", "ACTIVE", "High", "High", "Unverified", "Unverified"),
    (0.95, "EXTRACTED", "DISPUTED", "High", "High", "Unverified", "Unverified"),
    (0.95, "EXTRACTED", "ACTIVE", "Invented", "High", "Unverified", "Unverified"),
    (0.95, "EXTRACTED", "ACTIVE", "High", "Invented", "High", "Unverified"),
])
def test_report_confidence_caps_without_inventing_scores(
    score, origin, status, finding_label, overall, expected_finding, expected_overall,
):
    from intelx.core.report import render_report_markdown

    claim, source, _, _ = make_corpus()
    claim.update(confidence=score, origin=origin, status=status)
    finding = {"statement": QUOTE, "claim_ids": [claim["id"]], "confidence_label": finding_label}
    md = render_report_markdown("Synthetic topic", "Recorded evidence", [finding], [],
        [claim], [source], overall_confidence_label=overall)
    assert f"Direct Answer (confidence: {expected_overall})" in md
    assert f"[Confidence: {expected_finding}]" in md
    assert "[C:clm-1]" in md and "[S:src-1]" in md


# Author follow-up: never export a credential-bearing or malformed citation URL.
@pytest.mark.parametrize("unsafe_url", [
    "https://fixture-user:fixture-pass@example.invalid/article",
    "https://fixture-user@example.invalid/article",
    "https://fixture-user%3Afixture-pass@example.invalid/article",
    "https://example.invalid%40fixture-user/article",
    "https://example.invalid:invalid/article",
    "https://example.invalid/with space",
    "https://example.invalid/path)extra",
    "https://example.invalid/\nextra",
    "javascript:fixture",
])
def test_text_citation_export_rejects_unsafe_urls(unsafe_url):
    from intelx.core.report import export_text_citations

    findings = [{"statement": "Fixture claim", "status": "verified",
                 "claim_ids": ["clm-fixture"],
                 "citations": [{"source_title": "Fixture citation", "source_url": unsafe_url}]}]
    direct = export_text_citations(findings, [])
    assert unsafe_url not in direct
    assert "[C:clm-fixt]" in direct
    assert "Fixture citation (URL unavailable)" in direct
    fallback = export_text_citations([], [
        {"id": "src-fixture", "title": "Fixture source", "location": unsafe_url}
    ])
    assert unsafe_url not in fallback
    assert "[S:src-fixt]" in fallback
    assert "Fixture source (URL unavailable)" in fallback


def test_text_citation_export_preserves_valid_public_citations():
    from intelx.core.report import export_text_citations

    safe = "https://example.invalid/article?q=forecast"
    finding = {"statement": "Fixture claim", "status": "verified",
               "claim_ids": ["clm-fixture"],
               "citations": [{"source_title": "Fixture citation", "source_url": safe}]}
    direct = export_text_citations([finding], [])
    assert f"[Fixture citation]({safe})" in direct
    assert "[C:clm-fixt]" in direct
    fallback = export_text_citations([], [
        {"id": "src-fixture", "title": "Fixture source", "location": safe}
    ])
    assert f"[Fixture source]({safe})" in fallback
    assert "[S:src-fixt]" in fallback
