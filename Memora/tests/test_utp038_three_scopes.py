"""UTP-038: same memory across PRIVATE -> SHARED -> UNIVERSAL via API."""
from core.identity.service import IdentityService
from core.memory.promotion import ACTION_PROMOTED
from storage.relational.models import AuditLog

MARKER = "UTP038-SYNTHETIC-MARKER-9c1e"


def _h(actor):
    return {"X-Agent-Name": actor} if actor else {}


def test_same_memory_across_three_scopes(client, test_db):
    for name in ("stratex", "forge", "cortex", "memora"):
        IdentityService.register_agent(test_db, name)
    test_db.commit()

    r = client.post("/v1/memories", headers=_h("stratex"), json={
        "agent_id": "stratex", "content_text": MARKER,
        "target_namespace_path": "memora://stratex/private", "scope": "PRIVATE"})
    assert r.status_code == 201, r.text
    mid = r.json()["id"]
    assert r.json()["scope"] == "PRIVATE"

    def read(actor):
        return client.get(f"/v1/memories/{mid}", headers=_h(actor))

    def assert_read(actor, scope):
        resp = read(actor)
        assert resp.status_code == 200, (actor, resp.text)
        assert resp.json()["id"] == mid
        assert MARKER in resp.json()["content_text"]
        assert resp.json()["scope"] == scope

    def assert_denied(actor):
        resp = read(actor)
        assert resp.status_code != 200
        assert MARKER not in resp.text

    assert_read("stratex", "PRIVATE")
    assert_denied("forge"); assert_denied("cortex"); assert_denied(None)

    # Non-owner promotion: denied, no scope change, no receipt.
    r = client.post("/v1/promotion/promote", headers=_h("forge"),
                    json={"memory_id": mid, "target_scope": "UNIVERSAL"})
    assert r.status_code == 403
    assert_read("stratex", "PRIVATE")
    assert test_db.query(AuditLog).filter(
        AuditLog.memory_id == mid, AuditLog.action == ACTION_PROMOTED).count() == 0

    r = client.post("/v1/promotion/promote", headers=_h("stratex"), json={
        "memory_id": mid, "target_scope": "SHARED", "shared_with": ["forge"]})
    assert r.status_code == 200, r.text
    assert_read("stratex", "SHARED"); assert_read("forge", "SHARED")
    assert_denied("cortex"); assert_denied(None)

    r = client.post("/v1/promotion/promote", headers=_h("stratex"), json={
        "memory_id": mid, "target_scope": "UNIVERSAL"})
    assert r.status_code == 200, r.text
    for actor in ("stratex", "forge", "cortex"):
        assert_read(actor, "UNIVERSAL")
    assert_denied(None)

    audits = test_db.query(AuditLog).filter(
        AuditLog.memory_id == mid, AuditLog.action == ACTION_PROMOTED).all()
    assert [a.details.get("to_scope") for a in audits] == ["SHARED", "UNIVERSAL"]


def test_m16_private_never_universal_without_promotion(client, test_db):
    IdentityService.register_agent(test_db, "stratex")
    IdentityService.register_agent(test_db, "forge")
    test_db.commit()
    r = client.post("/v1/memories", headers=_h("stratex"), json={
        "agent_id": "stratex", "content_text": MARKER + "-M16",
        "target_namespace_path": "memora://stratex/private", "scope": "PRIVATE"})
    assert r.status_code == 201, r.text
    mid = r.json()["id"]
    resp = client.get(f"/v1/memories/{mid}", headers=_h("forge"))
    assert resp.status_code != 200
    assert MARKER not in resp.text
