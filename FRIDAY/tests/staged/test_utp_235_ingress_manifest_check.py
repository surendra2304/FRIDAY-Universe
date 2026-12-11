"""UTP-235 static ingress declarations only; no socket or network access."""
from friday.core.ingress_manifest_check import compare_ingress_manifest

ALLOWLIST = [
    {"service": "friday", "path": "/friday", "exposure": "private", "upstream": "http://127.0.0.1:10000"},
    {"service": "memora", "path": "/memora", "exposure": "private", "upstream": "http://127.0.0.1:8002"},
]


def test_matching_fixture_is_only_a_static_match():
    report = compare_ingress_manifest(allowlist=ALLOWLIST, declarations=list(ALLOWLIST))
    assert report.status == "matched_static_declarations"
    assert report.matched_static_declarations
    assert report.external_test_performed is False


def test_public_retired_and_missing_routes_are_distinct_findings():
    declarations = [
        {**ALLOWLIST[0], "exposure": "public"},
        {"service": "old", "path": "/old", "exposure": "private", "upstream": "http://127.0.0.1:9"},
    ]
    report = compare_ingress_manifest(
        allowlist=ALLOWLIST, declarations=declarations,
        retired_entries=[{"service": "old", "path": "/old", "exposure": "private", "upstream": "fixture"}],
    )
    assert report.status == "static_deviations_found"
    assert report.unexpected_public == ("friday:/friday",)
    assert report.obsolete_entries == ("old:/old",)
    assert report.missing_declarations == ("memora:/memora",)


def test_absent_manifest_is_unknown_not_secure_or_empty():
    report = compare_ingress_manifest(allowlist=ALLOWLIST, declarations=None, manifest_present=False)
    assert report.status == "unknown_missing_manifest"
    assert not report.matched_static_declarations
    assert report.missing_facts == ("declaration manifest is absent",)


def test_missing_route_facts_are_not_counted_as_a_match():
    broken = [{"service": "friday", "path": "/friday", "exposure": "private"}]
    report = compare_ingress_manifest(allowlist=ALLOWLIST, declarations=broken)
    assert report.status == "incomplete_static_evidence"
    assert not report.matched_static_declarations
    assert any("lacks exposure or upstream" in item for item in report.missing_facts)
