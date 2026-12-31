"""Canonical exact web-property registry authority controls (PR #4661 delta).

Only the three delta tests are carried onto main; the stack-only registry
provenance tests (registry_source / friday properties route) are omitted until
that module change lands. In-memory fixtures, no network or DB.
"""
from cortex_core.web_property import PropertyRegistry, WebProperty


def _fixture_property(property_id="fixture_site"):
    return WebProperty(property_id=property_id, name="Fixture site",
                       allowed_domains=["https://example.invalid"], allowed_operations=[],
                       metadata={"registry_source": "placeholder_seed", "owner_identity_verified": True})


def test_domain_allowlist_matches_only_canonical_authority_not_text_occurrence():
    prop = _fixture_property()
    for allowed in (
        "example.invalid",
        "https://EXAMPLE.INVALID./path?check=1",
        "https://example.invalid:443/",
    ):
        assert prop.is_domain_allowed(allowed), allowed
    for denied in (
        "example.invalid.attacker.invalid",
        "prefix-example.invalid",
        "sub.example.invalid",
        "https://attacker.invalid/example.invalid",
        "https://attacker.invalid/?host=example.invalid",
        "https://example.invalid@attacker.invalid",
        "https://attacker.invalid@example.invalid",
        "https://example.invalid:8443",
        "http://example.invalid",
        "ftp://example.invalid",
        "https://example.invalid:99999",
        "https://example.invalid:",
        "https://example.invalid\\@attacker.invalid",
        "https://example.invalid\n.attacker.invalid",
        "https://example.invalid%2eattacker.invalid",
        "//example.invalid",
        "",
        None,
    ):
        assert not prop.is_domain_allowed(denied), repr(denied)


def test_domain_allowlist_preserves_explicit_loopback_ports_and_registry_origin():
    registry = PropertyRegistry()
    prop = registry.register(WebProperty(
        property_id="fixture_ports",
        name="Fixture ports",
        allowed_domains=["localhost:3000", "127.0.0.1:3000", "[::1]:3000", "bare.invalid"],
        allowed_operations=[],
    ))
    for allowed in (
        "localhost:3000", "http://localhost:3000/path",
        "http://127.0.0.1:3000", "http://[0:0:0:0:0:0:0:1]:3000/",
        "https://bare.invalid", "http://bare.invalid:80",
    ):
        assert prop.is_domain_allowed(allowed), allowed
    for denied in (
        "localhost", "localhost:30001", "https://localhost:3001",
        "http://127.0.0.1:3001", "http://[::1]:3001", "http://bare.invalid:3000",
        "http://[::1]attacker.invalid:3000", "https://localhost:3000.attacker.invalid",
    ):
        assert not prop.is_domain_allowed(denied), denied


def test_malformed_configured_domain_never_authorizes_target():
    prop = _fixture_property()
    prop.allowed_domains = [
        "", "https://example.invalid@attacker.invalid",
        "https://attacker.invalid/example.invalid",
        "https://example.invalid:65536",
        "*.example.invalid",
    ]
    assert not prop.is_domain_allowed("https://example.invalid")
    assert not prop.is_domain_allowed("https://attacker.invalid")


def test_m16_suffix_and_userinfo_never_authorize():
    """Regression: exact authority only, no suffix/userinfo bypass."""
    prop = _fixture_property()
    assert not prop.is_domain_allowed("https://example.invalid.attacker.invalid")
    assert not prop.is_domain_allowed("https://example.invalid@attacker.invalid")
