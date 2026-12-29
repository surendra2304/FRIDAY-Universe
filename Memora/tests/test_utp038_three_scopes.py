"""UTP-038: same memory across PRIVATE -> SHARED -> UNIVERSAL via API.

Covers the actor matrix on one record plus the verdict residuals:
``shared_with`` validation (bare string / unknown / duplicate / self /
non-string entries), actor identity variants, demotion refusal, revert
visibility, and query + hybrid-search visibility per scope.
"""
import pytest

from core.identity.service import IdentityService
from core.memory.promotion import (
    ACTION_DEMOTED,
    ACTION_PROMOTED,
    MemoryPromotionService,
    PromotionPermissionError,
)
from storage.relational.access_scope import shared_membership
from storage.relational.models import AuditLog, MemoryRecord

MARKER = "UTP038-SYNTHETIC-MARKER-9c1e"
AGENTS = ("stratex", "forge", "cortex", "memora", "sentinel")


def _h(actor):
    return {"X-Agent-Name": actor} if actor else {}


def _setup(client, test_db, marker=MARKER):
    for name in AGENTS:
        IdentityService.register_agent(test_db, name)
    test_db.commit()
    r = client.post("/v1/memories", headers=_h("stratex"), json={
        "agent_id": "stratex", "content_text": marker,
        "target_namespace_path": "memora://stratex/private", "scope": "PRIVATE"})
    assert r.status_code == 201, r.text
    assert r.json()["scope"] == "PRIVATE"
    return r.json()["id"]


def _read(client, mid, actor):
    return client.get(f"/v1/memories/{mid}", headers=_h(actor))


def _assert_read(client, mid, actor, scope, marker=MARKER):
    resp = _read(client, mid, actor)
    assert resp.status_code == 200, (actor, resp.text)
    assert resp.json()["id"] == mid
    assert marker in resp.json()["content_text"]
    assert resp.json()["scope"] == scope


def _assert_denied(client, mid, actor, marker=MARKER):
    resp = _read(client, mid, actor)
    assert resp.status_code != 200, (actor, resp.text)
    assert marker not in resp.text


def _promote(client, mid, target, actor="stratex", shared_with=None):
    body = {"memory_id": mid, "target_scope": target}
    if shared_with is not None:
        body["shared_with"] = shared_with
    return client.post("/v1/promotion/promote", headers=_h(actor), json=body)


def _scope(test_db, mid):
    test_db.expire_all()
    return test_db.query(MemoryRecord).filter(
        MemoryRecord.id == mid).first().scope.value


def _audits(test_db, mid, action=ACTION_PROMOTED):
    return test_db.query(AuditLog).filter(
        AuditLog.memory_id == mid, AuditLog.action == action).all()


def test_same_memory_across_three_scopes(client, test_db):
    mid = _setup(client, test_db)

    _assert_read(client, mid, "stratex", "PRIVATE")
    _assert_denied(client, mid, "forge")
    _assert_denied(client, mid, "cortex")
    _assert_denied(client, mid, None)

    # Non-owner promotion: denied, no scope change, no receipt.
    r = _promote(client, mid, "UNIVERSAL", actor="forge")
    assert r.status_code == 403
    _assert_read(client, mid, "stratex", "PRIVATE")
    assert _audits(test_db, mid) == []

    r = _promote(client, mid, "SHARED", shared_with=["forge"])
    assert r.status_code == 200, r.text
    _assert_read(client, mid, "stratex", "SHARED")
    _assert_read(client, mid, "forge", "SHARED")
    _assert_denied(client, mid, "cortex")
    _assert_denied(client, mid, None)

    r = _promote(client, mid, "UNIVERSAL")
    assert r.status_code == 200, r.text
    for actor in ("stratex", "forge", "cortex"):
        _assert_read(client, mid, actor, "UNIVERSAL")
    _assert_denied(client, mid, None)

    assert [a.details.get("to_scope") for a in _audits(test_db, mid)] == [
        "SHARED", "UNIVERSAL"]


def test_bare_string_shared_with_refused_whole(client, test_db):
    """A bare string must not char-iterate into one-letter recipients."""
    mid = _setup(client, test_db)
    with pytest.raises(PromotionPermissionError):
        MemoryPromotionService.promote_scope(
            test_db, owner_name="stratex", memory_id=mid,
            target_scope="SHARED", shared_with="forge")
    assert _scope(test_db, mid) == "PRIVATE"
    assert shared_membership(test_db, mid) == []
    assert _audits(test_db, mid) == []
    _assert_denied(client, mid, "forge")

    # The API schema refuses it too (422), with no state change.
    r = _promote(client, mid, "SHARED", shared_with="forge")
    assert r.status_code == 422, r.text
    assert _scope(test_db, mid) == "PRIVATE"
    assert shared_membership(test_db, mid) == []


def test_unknown_recipient_refused_no_silent_share(client, test_db):
    """A typo recipient must not yield SHARED shared with nobody real."""
    mid = _setup(client, test_db)
    with pytest.raises(PromotionPermissionError):
        MemoryPromotionService.promote_scope(
            test_db, owner_name="stratex", memory_id=mid,
            target_scope="SHARED", shared_with=["foreg"])
    assert _scope(test_db, mid) == "PRIVATE"
    assert shared_membership(test_db, mid) == []
    assert _audits(test_db, mid) == []

    r = _promote(client, mid, "SHARED", shared_with=["forge", "foreg"])
    assert r.status_code == 403, r.text
    assert _scope(test_db, mid) == "PRIVATE"
    assert shared_membership(test_db, mid) == []
    _assert_denied(client, mid, "forge")


def test_duplicate_self_and_case_recipients_filtered(client, test_db):
    mid = _setup(client, test_db)
    result = MemoryPromotionService.promote_scope(
        test_db, owner_name="stratex", memory_id=mid, target_scope="SHARED",
        shared_with=["forge", " Forge ", "FORGE", "stratex", "sentinel",
                     "sentinel"])
    assert result["scope"] == "SHARED"
    assert sorted(shared_membership(test_db, mid)) == ["forge", "sentinel"]
    _assert_read(client, mid, "forge", "SHARED")
    _assert_read(client, mid, "sentinel", "SHARED")
    _assert_denied(client, mid, "cortex")


def test_non_string_and_empty_recipients_typed_refusal(client, test_db):
    for i, bad in enumerate(([123], [None], [{"x": 1}], [""], ["   "],
                             ["forge", 7])):
        mid = _setup(client, test_db, marker=f"{MARKER}-bad{i}")
        with pytest.raises(PromotionPermissionError):
            MemoryPromotionService.promote_scope(
                test_db, owner_name="stratex", memory_id=mid,
                target_scope="SHARED", shared_with=bad)
        assert _scope(test_db, mid) == "PRIVATE"
        assert shared_membership(test_db, mid) == []
        assert _audits(test_db, mid) == []


def test_actor_identity_variants_are_one_actor(client, test_db):
    mid = _setup(client, test_db)
    # Case/padded owner + padded/lower target_scope promote fine.
    r = _promote(client, mid, " shared ", actor=" STRATEX ",
                 shared_with=["forge"])
    assert r.status_code == 200, r.text
    assert _scope(test_db, mid) == "SHARED"
    for actor in ("FORGE", " forge ", "Forge"):
        _assert_read(client, mid, actor, "SHARED")
    # Unknown actor: read denied without marker, promotion refused.
    _assert_denied(client, mid, "unknownagent")
    r = _promote(client, mid, "UNIVERSAL", actor="unknownagent")
    assert r.status_code == 404, r.text
    assert _scope(test_db, mid) == "SHARED"
    # Service-level padded/case owner resolves to the same actor.
    result = MemoryPromotionService.promote_scope(
        test_db, owner_name=" Stratex ", memory_id=mid,
        target_scope="universal")
    assert result["scope"] == "UNIVERSAL"


def test_unknown_target_scope_refused(client, test_db):
    mid = _setup(client, test_db)
    r = _promote(client, mid, "PUBLIC")
    assert r.status_code == 403, r.text
    assert _scope(test_db, mid) == "PRIVATE"
    assert _audits(test_db, mid) == []


def test_demotion_via_promote_refused_monotonic(client, test_db):
    mid = _setup(client, test_db)
    assert _promote(client, mid, "SHARED",
                    shared_with=["forge"]).status_code == 200
    r = _promote(client, mid, "PRIVATE")
    assert r.status_code == 403, r.text
    assert _scope(test_db, mid) == "SHARED"

    assert _promote(client, mid, "UNIVERSAL").status_code == 200
    for target in ("SHARED", "PRIVATE"):
        r = _promote(client, mid, target, shared_with=["forge"])
        assert r.status_code == 403, r.text
        assert _scope(test_db, mid) == "UNIVERSAL"
    assert [a.details.get("to_scope") for a in _audits(test_db, mid)] == [
        "SHARED", "UNIVERSAL"]


def test_revert_universal_to_shared_visibility(client, test_db):
    mid = _setup(client, test_db)
    assert _promote(client, mid, "SHARED",
                    shared_with=["forge"]).status_code == 200
    assert _promote(client, mid, "UNIVERSAL").status_code == 200
    _assert_read(client, mid, "cortex", "UNIVERSAL")

    r = client.post("/v1/promotion/revert", headers=_h("stratex"),
                    json={"memory_id": mid})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "reverted"
    assert _scope(test_db, mid) == "SHARED"
    _assert_read(client, mid, "stratex", "SHARED")
    _assert_read(client, mid, "forge", "SHARED")
    _assert_denied(client, mid, "cortex")

    # Second revert is an idempotent no-op (latest promotion already
    # reverted); it does not skip another rung.
    r = client.post("/v1/promotion/revert", headers=_h("stratex"),
                    json={"memory_id": mid})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "already_reverted"
    assert _scope(test_db, mid) == "SHARED"
    assert len(_audits(test_db, mid, ACTION_DEMOTED)) == 1


def test_revert_shared_to_private_visibility(client, test_db):
    mid = _setup(client, test_db)
    assert _promote(client, mid, "SHARED",
                    shared_with=["forge"]).status_code == 200
    _assert_read(client, mid, "forge", "SHARED")

    r = client.post("/v1/promotion/revert", headers=_h("stratex"),
                    json={"memory_id": mid})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "reverted"
    assert _scope(test_db, mid) == "PRIVATE"
    assert shared_membership(test_db, mid) == []
    _assert_read(client, mid, "stratex", "PRIVATE")
    _assert_denied(client, mid, "forge")
    _assert_denied(client, mid, "cortex")


def test_query_and_search_visibility_per_scope(client, test_db):
    marker = "UTP038QUERYVISIBILITY7f3a"
    mid = _setup(client, test_db, marker=marker)

    def query_ids(actor):
        r = client.post("/v1/memories/query", headers=_h(actor),
                        json={"query_text": marker, "limit": 50})
        assert r.status_code == 200, (actor, r.text)
        return {row["id"] for row in r.json()}, marker in r.text

    def search_hit(actor):
        r = client.get("/v1/memories/search", headers=_h(actor),
                       params={"q": marker, "limit": 50})
        assert r.status_code == 200, (actor, r.text)
        return mid in r.text, marker in r.text

    def assert_visibility(allowed):
        for actor in ("stratex", "forge", "cortex"):
            ids, marker_seen = query_ids(actor)
            assert (mid in ids) is (actor in allowed), ("query", actor)
            assert marker_seen is (actor in allowed), ("query", actor)
            hit, marker_seen = search_hit(actor)
            assert hit is (actor in allowed), ("search", actor)
            assert marker_seen is (actor in allowed), ("search", actor)

    assert_visibility({"stratex"})
    assert _promote(client, mid, "SHARED",
                    shared_with=["forge"]).status_code == 200
    assert_visibility({"stratex", "forge"})
    assert _promote(client, mid, "UNIVERSAL").status_code == 200
    assert_visibility({"stratex", "forge", "cortex"})


def test_muse11_hostile_shared_with_typed():
    from core.memory.promotion import _validated_shared_targets
    class _EvilList(list):
        def __len__(self):
            raise KeyboardInterrupt
    class _EvilStr(str):
        def strip(self, *a):
            raise KeyboardInterrupt
    with pytest.raises(PromotionPermissionError):
        _validated_shared_targets(None, _EvilList(["forge"]), owner="stratex", tenant_id="t")
    with pytest.raises(PromotionPermissionError):
        _validated_shared_targets(None, [_EvilStr("forge")], owner="stratex", tenant_id="t")
