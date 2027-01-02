"""TASK-INT-008: mechanical citation-integrity checks and the pipeline fix.

Covers the three verification levels — citation (a) exists, (b) was actually
retrieved, (c) supports the claim's wording — plus the synthesizer partition
behaviour: findings without a mechanically verified claim must be labelled
as inference, never presented as fact.
"""

import unittest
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


def corpus():
    quote = "The project launched a public beta."
    claim = {"id": "claim", "source_id": "source", "document_id": "document",
             "chunk_id": "chunk", "text": quote, "quote": quote,
             "span_start": 0, "span_end": len(quote),
             "origin": "EXTRACTED", "status": "ACTIVE"}
    source = {"id": "source", "retrieved_at": "2026-01-01T00:00:00Z"}
    document = {"id": "document", "source_id": "source", "text": quote}
    chunk = {"id": "chunk", "document_id": "document", "start_char": 0,
             "end_char": len(quote), "text": quote}
    return claim, source, document, chunk


class ExplicitClaimProvenanceTests(unittest.TestCase):
    def test_missing_unknown_origin_never_grounds(self):
        for origin in (None, "", "UNKNOWN", "GENERATED", 123, False):
            with self.subTest(origin=origin):
                claim, source, document, chunk = corpus()
                claim["origin"] = origin
                result = check_claim(claim, source, document, chunk)
                self.assertFalse(result.grounding_ok)
                self.assertFalse(result.is_inference)
                self.assertIn("claim origin is missing or unrecognized", result.failures)
        claim, source, document, chunk = corpus()
        del claim["origin"]
        self.assertFalse(check_claim(claim, source, document, chunk).grounding_ok)

    def test_missing_unknown_status_never_grounds(self):
        for status in (None, "", "UNKNOWN", "REJECTED", False):
            with self.subTest(status=status):
                claim, source, document, chunk = corpus()
                claim["status"] = status
                result = check_claim(claim, source, document, chunk)
                self.assertFalse(result.grounding_ok)
                self.assertFalse(result.status_ok)
        claim, source, document, chunk = corpus()
        del claim["status"]
        self.assertFalse(check_claim(claim, source, document, chunk).grounding_ok)

    def test_known_extraction_active_and_verified_remain_grounded(self):
        for status in ("ACTIVE", "VERIFIED", "active"):
            with self.subTest(status=status):
                claim, source, document, chunk = corpus()
                claim["status"] = status
                self.assertTrue(check_claim(claim, source, document, chunk).grounding_ok)

    def test_inferred_claim_remains_inference_only(self):
        claim, source, document, chunk = corpus()
        claim["origin"] = "INFERRED"
        result = check_claim(claim, source, document, chunk)
        self.assertTrue(result.is_inference)
        self.assertFalse(result.grounding_ok)
        support = audit_finding({"claim_ids": ["claim"]}, {"claim": claim}, {"claim": result})
        self.assertEqual(support.verdict, "inference_only")

    def test_invalid_origin_does_not_promote_finding(self):
        claim, source, document, chunk = corpus()
        claim["origin"] = "UNKNOWN"
        integrity = check_claims([claim], {"source": source}, {"document": document}, {"chunk": chunk})
        support = audit_finding({"claim_ids": ["claim"]}, {"claim": claim}, integrity)
        self.assertNotEqual(support.verdict, "grounded")
        self.assertIn("claim origin is missing or unrecognized", support.reasons)


def _negation_corpus(quote, statement=None):
    claim, source, document, chunk = corpus()
    claim.update(text=quote if statement is None else statement, quote=quote,
                 span_end=len(quote))
    document["text"] = quote
    chunk.update(text=quote, end_char=len(quote))
    return claim, source, document, chunk


def test_claim_cannot_reverse_explicit_negation_in_retrieved_quote():
    pairs = [
        ("The project did not launch a public beta.",
         "The project did launch a public beta."),
        ("The project launched a public beta.",
         "The project never launched a public beta."),
        ("The project didn't launch a public beta.",
         "The project launched a public beta."),
        ("The project didn’t launch a public beta.",
         "The project launched a public beta."),
    ]
    for quote, statement in pairs:
        result = check_claim(*_negation_corpus(quote, statement))
        assert result.span_verified and result.retrieved
        assert not result.grounding_ok
        assert "changes explicit negation" in " ".join(result.failures)


def test_explicit_negation_consistent_claim_remains_grounded():
    quote = "The project did not launch a public beta."
    assert check_claim(*_negation_corpus(quote)).grounding_ok
    assert check_claim(*_negation_corpus(
        "The project not only launched a public beta but also published documentation.",
        "The project launched a public beta."
    )).grounding_ok


def test_finding_cannot_reverse_verified_claim_negation():
    for quote, statement in (
        ("The project did not launch a public beta.", "The project launched a public beta."),
        ("The project launched a public beta.", "The project did not launch a public beta."),
    ):
        claim, source, document, chunk = _negation_corpus(quote)
        claims_by_id, sources, documents, chunks = corpus_maps(claim, source, document, chunk)
        integrity = check_claims([claim], sources, documents, chunks)
        assert integrity[claim["id"]].grounding_ok
        grounded, unverified = filter_and_ground_findings(
            [{"statement": statement, "claim_ids": [claim["id"]]}],
            claims_by_id, integrity_by_claim=integrity,
        )
        assert not grounded and len(unverified) == 1
        assert "changes explicit negation" in unverified[0]["unverified_reason"]
        grounded, unverified = filter_and_ground_findings(
            [{"statement": quote, "claim_ids": [claim["id"]]}],
            claims_by_id, integrity_by_claim=integrity,
        )
        assert len(grounded) == 1 and not unverified

# --- Finding text must be supported by the verified citation itself ---

@pytest.mark.parametrize("statement,expected", [
    ("Acme revenue was 250 million dollars.", True),
    ("Acme Corp reported revenue of 250 million dollars in 2024", True),
    ("Globex revenue was 250 million dollars.", False),
    ("Acme profit was 250 million dollars.", False),
    ("Acme revenue and profit were 250 million dollars.", False),
    ("Acme revenue was 250 million dollars and acquired a rival.", False),
    ("Acme AI revenue was 250 million dollars.", False),
    ("Acme revenue was 250 million dollars లాభం.", False),
    ("Acme revenues were 250 million dollars.", True),
    ("", False),
])
def test_finding_cannot_launder_new_material_words_through_valid_citation(statement, expected):
    claim, source, document, chunk = make_corpus()
    by_claim, by_source, by_doc, by_chunk = corpus_maps(claim, source, document, chunk)
    integrity = check_claims([claim], by_source, by_doc, by_chunk)
    assert integrity[claim["id"]].grounding_ok
    findings = [{"statement":statement, "claim_ids":[claim["id"]]}]
    grounded, unverified = filter_and_ground_findings(findings, by_claim, integrity_by_claim=integrity)
    assert bool(grounded) is expected
    assert bool(unverified) is (not expected)
    if not expected and statement:
        from intelx.core.report import render_report_markdown
        report = render_report_markdown(
            objective="Synthetic report", executive_answer="Fixture only.",
            grounded_findings=grounded, unverified_findings=unverified,
            claims=[claim], sources=[source], execution_mode="MOCK",
        )
        assert statement not in report.split("## Key Findings", 1)[1].split("## Evidence Map",1)[0]
        assert f"[Inference] {statement}" in report


def test_mixed_verified_and_unverified_claims_cannot_ground_unrelated_finding():
    claim, source, document, chunk = make_corpus()
    bad = {**claim, "id":"clm-2", "text":"Acme profit was 250 million dollars.",
        "quote":"fabricated quote"}
    by_claim = {claim["id"]:claim,bad["id"]:bad}
    integrity = check_claims([claim,bad], {source["id"]:source},
        {document["id"]:document}, {chunk["id"]:chunk})
    assert integrity[claim["id"]].grounding_ok and not integrity[bad["id"]].grounding_ok
    findings = [
        {"statement":"Acme profit was 250 million dollars.", "claim_ids":[claim["id"],bad["id"]]},
        {"statement":"Acme revenue was 250 million dollars.", "claim_ids":[bad["id"],claim["id"]]},
    ]
    grounded, unverified = filter_and_ground_findings(findings, by_claim, integrity_by_claim=integrity)
    assert [f["statement"] for f in grounded] == [findings[1]["statement"]]
    assert [f["statement"] for f in unverified] == [findings[0]["statement"]]


def test_retrieval_timestamp_keeps_current_main_age_boundary():
    from datetime import datetime, timedelta, timezone
    from intelx.core.citation_integrity import _valid_retrieval_timestamp
    now = datetime(2026, 12, 25, tzinfo=timezone.utc)
    assert _valid_retrieval_timestamp(now - timedelta(days=3660), now)
    assert not _valid_retrieval_timestamp(now - timedelta(days=3661), now)
    assert not _valid_retrieval_timestamp(now + timedelta(seconds=1), now)
    assert not _valid_retrieval_timestamp(now, now.replace(tzinfo=None))
