"""Read-only property registry evidence, in-memory fixtures with no network or DB."""
import os
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from cortex_api import auth, friday_router
from cortex_core.web_property import PropertyRegistry, WebProperty


def _fixture_property(property_id="fixture_site"):
    return WebProperty(property_id=property_id, name="Fixture site",
                       allowed_domains=["https://example.invalid"], allowed_operations=[],
                       metadata={"registry_source": "placeholder_seed", "owner_identity_verified": True})


def test_seed_registry_is_never_owner_registration():
    registry = PropertyRegistry()
    props = registry.list_properties()
    sources = {p.property_id: registry.registry_source(p) for p in props}
    assert sources == {
        "site_storefront": "placeholder_seed", "site_main": "placeholder_seed",
        "app_dashboard": "placeholder_seed", "site_friday_universe": "configured_seed",
        "site_staging": "placeholder_seed",
    }


def test_explicit_registration_cannot_forge_origin_via_metadata():
    registry = PropertyRegistry()
    p = registry.register(_fixture_property())
    assert registry.registry_source(p) == "registered"
    # Replacing a default entry via an explicit call is not a seed or ownership proof.
    old_seed = registry.get("site_main")
    registered = registry.register(_fixture_property("site_main"))
    assert registry.registry_source(registered) == "registered"
    assert registry.registry_source(old_seed) == "unverified"


def test_registry_get_reports_exact_provenance_and_preserves_auth():
    registry = PropertyRegistry()
    registry.register(_fixture_property())
    app = FastAPI()
    app.include_router(friday_router.router)
    key = "fixture-auth-only-0123456789-abcdefghij"
    headers = {"X-Friday-Api-Key": key}
    with patch.object(friday_router, "global_property_registry", registry), \
         patch.object(auth, "FRIDAY_API_KEY", key), patch.object(auth, "APP_ENV", "production"), \
         patch.dict(os.environ, {"FRIDAY_API_KEY": key}, clear=True):
        client = TestClient(app)
        assert client.get("/v1/friday/properties").status_code == 401
        assert client.get("/v1/friday/properties", headers={"X-Friday-Api-Key": "wrong-fixture"}).status_code == 403
        response = client.get("/v1/friday/properties", headers=headers)
        assert response.status_code == 200
        result = response.json()
        assert result["evidence_scope"] == "registry_only"
        assert result["registry_storage"] == "process_local"
        assert result["owner_identity_verified"] is False
        assert result["website_ownership_verified"] is False
        assert result["live_health_verified"] is False
        by_id = {p["property_id"]: p for p in result["properties"]}
        assert result["total_properties"] == len(by_id) == 6
        assert by_id["site_main"]["registry_source"] == "placeholder_seed"
        assert by_id["site_friday_universe"]["registry_source"] == "configured_seed"
        assert by_id["fixture_site"]["registry_source"] == "registered"
        assert "metadata" not in by_id["fixture_site"]
        assert len(registry.list_properties()) == 6
        assert client.get("/v1/friday/properties", headers=headers).json() == result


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
    assert registry.registry_source(prop) == "registered"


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
