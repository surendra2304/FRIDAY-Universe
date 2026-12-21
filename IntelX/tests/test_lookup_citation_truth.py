"""Canonical research lookup must distinguish citations from confidence."""

from types import SimpleNamespace as Row

from intelx.api.router import _lookup_findings_with_citations
from intelx.core.report import export_spoken_citations


def test_complete_support_is_verified_and_shared_source_is_deduplicated():
    source = Row(id="s", title="Fixture Journal", location="https://example.test/source")
    claims = [Row(id=f"c{i}", status="ACTIVE", source_id="s") for i in range(2)]
    findings = [Row(conclusion="Measured example", confidence=0.95, claim_ids_json=["c0", "c1"])]
    result = _lookup_findings_with_citations(findings, claims, [source])
    assert result[0]["status"] == "verified"
    assert len(result[0]["citations"]) == 1
    assert "According to Fixture Journal" in export_spoken_citations(result, [source])


def test_disputed_or_unresolved_support_never_gets_verified_attribution():
    good = Row(id="s", title="Fixture Journal", location="https://example.test/source")
    disputed = Row(id="d", title="Disputed Journal", location="https://example.test/disputed")
    claims = [Row(id="ok", status="ACTIVE", source_id="s"),
              Row(id="disputed", status="DISPUTED", source_id="d")]
    findings = [Row(conclusion="Partial support", confidence=0.99, claim_ids_json=["ok", "disputed"]),
                Row(conclusion="Missing support", confidence=0.99, claim_ids_json=["not-found"])]
    result = _lookup_findings_with_citations(findings, claims, [good, disputed])
    assert [x["status"] for x in result] == ["inference", "inference"]
    assert [c["source_id"] for c in result[0]["citations"]] == ["s"]
    assert not result[1]["citations"]
    spoken = export_spoken_citations(result, [good, disputed])
    assert spoken.count("Based on analytical inference") == 2
    assert "Disputed Journal" not in spoken


def test_claim_only_lookup_with_no_source_is_not_verified():
    claims = [Row(id="c", status="ACTIVE", source_id="missing", text="A claim", confidence=0.99)]
    result = _lookup_findings_with_citations([], claims, [])
    assert result[0]["status"] == "inference"
    assert result[0]["citations"] == []


def test_retracted_and_superseded_claims_are_not_cited_as_current_support():
    active = Row(id="current", title="Current Report", location="https://example.test/current")
    retired = Row(id="retired", title="Retired Report", location="https://example.test/retired")
    claims = [
        Row(id="good", status="ACTIVE", source_id="current", text="Current finding", confidence=0.9),
        Row(id="old", status="SUPERSEDED", source_id="retired", text="Old claim", confidence=0.99),
        Row(id="withdrawn", status="RETRACTED", source_id="retired", text="Withdrawn claim", confidence=0.99),
        Row(id="unlinked", status="ACTIVE", source_id="missing", text="Unlinked claim", confidence=0.99),
    ]
    findings = [Row(conclusion="Mixed support", confidence=0.99,
                    claim_ids_json=["good", "old", "withdrawn", "unlinked"])]
    result = _lookup_findings_with_citations(findings, claims, [active, retired])
    assert result[0]["status"] == "inference"
    assert result[0]["claim_ids"] == ["good"]
    assert [item["source_id"] for item in result[0]["citations"]] == ["current"]
    spoken = export_spoken_citations(result, [active, retired])
    assert "Based on analytical inference" in spoken
    assert "Retired Report" not in spoken

    fallback = _lookup_findings_with_citations([], claims[:3], [active, retired])
    assert [item["statement"] for item in fallback] == ["Current finding"]
    assert fallback[0]["status"] == "verified"
