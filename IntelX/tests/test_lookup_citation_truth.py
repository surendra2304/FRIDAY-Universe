"""Canonical research lookup must distinguish citations from confidence."""

from types import SimpleNamespace as Row

from intelx.api.router import _lookup_findings_with_citations
from intelx.core.report import export_spoken_citations


def test_complete_support_is_verified_and_shared_source_is_deduplicated():
    source = Row(id="s", title="Fixture Journal", location="https://example.test/source")
    claims = [Row(id=f"c{i}", status="ACCEPTED", source_id="s") for i in range(2)]
    findings = [Row(conclusion="Measured example", confidence=0.95, claim_ids_json=["c0", "c1"])]
    result = _lookup_findings_with_citations(findings, claims, [source])
    assert result[0]["status"] == "verified"
    assert len(result[0]["citations"]) == 1
    assert "According to Fixture Journal" in export_spoken_citations(result, [source])


def test_disputed_or_unresolved_support_never_gets_verified_attribution():
    good = Row(id="s", title="Fixture Journal", location="https://example.test/source")
    disputed = Row(id="d", title="Disputed Journal", location="https://example.test/disputed")
    claims = [Row(id="ok", status="ACCEPTED", source_id="s"),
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
    claims = [Row(id="c", status="ACCEPTED", source_id="missing", text="A claim", confidence=0.99)]
    result = _lookup_findings_with_citations([], claims, [])
    assert result[0]["status"] == "inference"
    assert result[0]["citations"] == []
