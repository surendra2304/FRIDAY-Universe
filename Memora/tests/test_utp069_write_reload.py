"""UTP-069: acknowledged memory writes survive an isolated reload.

Ten registered local client fixtures write one unique nonpersonal marker
each through the real ingestion adapter into a durable MemoryStore, read
it back, reinitialize only the disposable store, and read it back again
exactly once. A storage outage yields a typed failure and acknowledges
nothing.
"""
import os

import pytest

from memora_upgrade.ingestion import IngestionService
from memora_upgrade.models import MemoryKind, MemoryScope
from memora_upgrade.store import MemoryStore, StorageUnavailableError

CLIENTS = [f"client-{i:02d}" for i in range(1, 11)]


def _write(service, client):
    return service.ingest(
        tenant_id="utp069-tenant",
        owner_agent_id=client,
        text=f"utp069 marker for {client}",
        kind=MemoryKind.SEMANTIC,
        scope=MemoryScope(tenant_id="utp069-tenant", agent_id=client),
        source="utp069-fixture",
        confidence=0.9,
        importance=0.5,
    )


def test_ten_clients_acknowledged_writes_survive_reload_exactly_once(tmp_path):
    path = str(tmp_path / "memora-store.json")
    store = MemoryStore(path=path)
    service = IngestionService(store)
    rows = []
    for client in CLIENTS:
        item = _write(service, client)
        readback = store.get(item.id)
        assert readback is not None and readback.text == item.text
        rows.append((client, item.id))
    assert store.stats().memories == 10

    reloaded = MemoryStore(path=path)
    assert reloaded.stats().memories == 10
    for client, marker_id in rows:
        matches = [m for m in reloaded.list_tenant("utp069-tenant")
                   if m.id == marker_id]
        assert len(matches) == 1, (client, marker_id, len(matches))
        assert matches[0].owner_agent_id == client
        assert matches[0].text == f"utp069 marker for {client}"


def test_storage_outage_typed_failure_acknowledges_nothing(tmp_path):
    blocker = tmp_path / "blocker"
    blocker.write_text("not a directory")
    path = str(blocker / "memora-store.json")
    store = MemoryStore(path=path)
    service = IngestionService(store)
    with pytest.raises(StorageUnavailableError):
        _write(service, "client-01")
    with pytest.raises(StorageUnavailableError):
        store.stats()


def test_corrupt_store_reload_is_typed_failure_not_empty(tmp_path):
    path = tmp_path / "memora-store.json"
    path.write_text("{not json")
    with pytest.raises(StorageUnavailableError):
        MemoryStore(path=str(path))


def test_in_memory_store_unchanged_without_path():
    store = MemoryStore()
    service = IngestionService(store)
    item = _write(service, "client-01")
    assert store.get(item.id).text == item.text
    assert MemoryStore().get(item.id) is None


def test_m16_two_instance_and_strict_load(tmp_path):
    import json
    path = str(tmp_path / "store.json")
    a = MemoryStore(path=path)
    b = MemoryStore(path=path)
    _write(IngestionService(a), "client-01")
    _write(IngestionService(b), "client-02")
    assert MemoryStore(path=path).stats().memories == 2
    for bad in ("null", "{}", json.dumps({"memories": {}, "events": []})):
        (tmp_path / "store.json").write_text(bad)
        with pytest.raises(StorageUnavailableError):
            MemoryStore(path=path)
    with pytest.raises(StorageUnavailableError):
        MemoryStore(path="")


def test_m16_persisted_null_rejected(tmp_path):
    path = tmp_path / "memora-store.json"
    path.write_text("null")
    with pytest.raises(StorageUnavailableError):
        MemoryStore(path=str(path))


def test_x3_residuals_concurrent_stale_and_validation(tmp_path):
    import json
    import math
    import threading
    from dataclasses import replace
    from memora_upgrade.models import MemoryEvent
    path = str(tmp_path / "store.json")
    a, b = MemoryStore(path=path), MemoryStore(path=path)
    errors = []
    def write(store, i):
        try:
            _write(IngestionService(store), f"client-{i:02d}")
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)
    threads = [threading.Thread(target=write, args=(a if i % 2 else b, i))
               for i in range(1, 31)]
    for th in threads: th.start()
    for th in threads: th.join()
    assert errors == []
    assert MemoryStore(path=path).stats().memories == 30
    assert a.stats().memories == 30  # cross-instance stale read fixed

    item = _write(IngestionService(MemoryStore(path=str(tmp_path / "s2.json"))), "client-01")
    store = MemoryStore(path=str(tmp_path / "s2.json"))
    for bad in (replace(item, id="m-x", metadata={"v": math.nan}),
                replace(item, id="m-y", metadata={"v": 10**400}),
                replace(item, id="m-z", kind="semantic"),
                replace(item, id="m-w", tags="abc"),
                replace(item, id="secret-token-12345678"),
                replace(item, id="m-v", text="x" * 70000)):
        with pytest.raises(StorageUnavailableError):
            store.put(bad)
    with pytest.raises(StorageUnavailableError):
        store.append_event(MemoryEvent("e1", "t", "ten", "act", None, 1, {"v": math.inf}))
    # Stored corruption: failed reload must not partially commit / echo.
    good = json.loads((tmp_path / "s2.json").read_text())
    bad_state = json.loads(json.dumps(good))
    bad_state["memories"][0]["kind"] = "secret-token-12345678"
    (tmp_path / "s2.json").write_text(json.dumps(bad_state))
    with pytest.raises(StorageUnavailableError) as caught:
        store.stats()
    assert "secret-token" not in str(caught.value)
    (tmp_path / "s2.json").write_text(json.dumps(good))
    assert store.stats().memories == 1


def test_x3_muse3_residuals(tmp_path):
    from dataclasses import replace
    from memora_upgrade.models import Lifecycle, MemoryEvent, MemoryScope, Provenance
    path = str(tmp_path / "store.json")
    store = MemoryStore(path=path)
    item = _write(IngestionService(store), "client-01")
    # allow_replace dedup collision: acked state reloads, one entry.
    twin = replace(item, id="m-twin")
    store.put(twin, allow_replace=True)
    reloaded = MemoryStore(path=path)
    assert reloaded.stats().memories == 1
    assert reloaded.get("m-twin") is not None and reloaded.get(item.id) is None
    base = reloaded.get("m-twin")
    # Typed datetime / scope tenant / provenance / metadata refusals.
    for bad in (
        replace(base, id="m-a", created_at="2026-01-01"),
        replace(base, id="m-b", temporal=replace(base.temporal, valid_from="x")),
        replace(base, id="m-c", provenance=replace(base.provenance, observed_at="x")),
        replace(base, id="m-d", scope=MemoryScope(tenant_id="other-tenant")),
        replace(base, id="m-e", provenance=Provenance(
            source="fixture", source_id="secret-12345678")),
        replace(base, id="m-f", provenance=Provenance(
            source="fixture", author="api_key=synthetic")),
        replace(base, id="m-g", provenance=Provenance(
            source="fixture", evidence_uri="https://x.test/?token=synthetic")),
        replace(base, id="m-h", metadata={"api_key": "synthetic"}),
        replace(base, id="m-i", metadata={"note": "secret-12345678"}),
        replace(base, id="m-j", metadata={"big": "x" * 70000}),
        replace(base, id="m-k", metadata={"items": [("a", "b")]}),
        replace(base, id="s_e_c_r_e_t-1"),
        replace(base, id="s\u0435cret-1"),
        replace(base, id="xoxb-1234567890ab"),
        replace(base, id="m-l", metadata={"superseded_by_id": "ghost-1"}),
    ):
        with pytest.raises(StorageUnavailableError):
            store.put(bad)
    # Benign label ids route (fresh text so dedup differs).
    for rid in ("token-1", "password-1"):
        ok = replace(base, id=rid, text=f"benign {rid} marker")
        assert store.put(ok).id == rid
    # Ghost superseded_by in transition refused; real one works.
    with pytest.raises(ValueError):
        store.transition("m-twin", Lifecycle.SUPERSEDED,
                         superseded_by_id="ghost-1")
    assert store.transition(
        "m-twin", Lifecycle.SUPERSEDED,
        superseded_by_id="token-1").lifecycle is Lifecycle.SUPERSEDED
    assert MemoryStore(path=path).stats().memories == 3
    # Event aliasing + duplicate disposition.
    payload = {"note": "hello", "nested": {"n": 1}}
    event = MemoryEvent("e-x3", "memory.created", "utp069-tenant",
                        "client-01", "m-twin", 1, payload)
    store.append_event(event)
    payload["nested"]["n"] = 99
    assert store.events()[0].payload["nested"]["n"] == 1
    store.events()[0].payload["nested"]["n"] = 42
    assert store.events()[0].payload["nested"]["n"] == 1
    store.append_event(MemoryEvent(
        "e-x3", "memory.created", "utp069-tenant", "client-01",
        "m-twin", 1, {"note": "hello", "nested": {"n": 1}}))  # exact replay
    with pytest.raises(ValueError):
        store.append_event(MemoryEvent(
            "e-x3", "memory.created", "utp069-tenant", "client-01",
            "m-twin", 2, {"note": "different"}))


def test_x12_residuals_credential_keys_and_replace_ghost(tmp_path):
    from dataclasses import replace
    from memora_upgrade.models import Lifecycle, MemoryEvent
    path = str(tmp_path / "store.json")
    store = MemoryStore(path=path)
    item = _write(IngestionService(store), "client-01")
    # Credential-named metadata/payload keys refuse in every spelling,
    # innocuous value or not; benign look-alike keys keep working.
    for i, key in enumerate(
            ("auth", "api key", "api.key", "s.e.c.r.e.t", "secret1",
             "key", "credential", "private-key",
             # Compact compounds (X12 on #5030): single tokens, incl.
             # camelCase spellings that fold to the same token.
             "privatekey", "privateKey", "accesstoken", "accessToken",
             "authtoken", "clientsecret", "signingkey", "sessiontoken",
             "refreshtoken", "secretkey", "accesstoken1",
             # Plural + split-letter spellings (TP13 on #5032).
             "privatekeys", "accesstokens", "passwords", "apikeys",
             "tokens", "privatekeys1", "p.r.i.v.a.t.e.k.e.y",
             "s.i.g.n.i.n.g.k.e.y", "api keys", "access tokens")):
        with pytest.raises(StorageUnavailableError):
            store.put(replace(item, id=f"m-key-{i}",
                              text=f"key case {i}",
                              metadata={key: "innocuous"}))
        with pytest.raises(StorageUnavailableError):
            store.append_event(MemoryEvent(
                f"e-key-{i}", "memory.created", "utp069-tenant",
                "client-01", item.id, 1, {key: "innocuous"}))
    ok = replace(item, id="m-benign-keys", text="benign keys marker",
                 metadata={"secretary": "note", "tokenizer": "note",
                           "token-1": "note", "author": "client-01"})
    assert store.put(ok).id == "m-benign-keys"
    # Compact compounds as values refuse too, never persist verbatim.
    for i, val in enumerate(
            ("privatekey", "accesstoken", "clientsecret", "sessiontoken",
             "privatekeys", "passwords", "p.r.i.v.a.t.e.k.e.y")):
        with pytest.raises(StorageUnavailableError):
            store.put(replace(item, id=f"m-val-{i}",
                              text=f"value case {i}",
                              metadata={"note": val}))
        with pytest.raises(StorageUnavailableError):
            store.append_event(MemoryEvent(
                f"e-val-{i}", "memory.created", "utp069-tenant",
                "client-01", item.id, 1, {"note": val}))
    # Tags/entities get the same credential screen (TP13 on #5032);
    # benign look-alike tags keep working.
    for i, tag in enumerate(
            ("privatekey", "privatekeys", "passwords", "tokens",
             "p.r.i.v.a.t.e.k.e.y")):
        with pytest.raises(StorageUnavailableError):
            store.put(replace(item, id=f"m-tag-{i}", text=f"tag {i}",
                              tags=(tag,)))
        with pytest.raises(StorageUnavailableError):
            store.put(replace(item, id=f"m-ent-{i}", text=f"ent {i}",
                              entities=(tag,)))
    ok_tags = replace(item, id="m-benign-tags", text="benign tags",
                      tags=("secretary", "tokenizer", "token-1"),
                      entities=("author",))
    assert store.put(ok_tags).id == "m-benign-tags"
    # allow_replace must not orphan a superseded_by reference:
    # A superseded_by B, then a dedup twin of B would remove B.
    other = _write(IngestionService(store), "client-02")
    store.transition(item.id, Lifecycle.SUPERSEDED,
                     superseded_by_id=other.id)
    twin = replace(other, id="m-twin-b")
    with pytest.raises(ValueError):
        store.put(twin, allow_replace=True)
    reloaded = MemoryStore(path=path)  # acked state still reloads
    assert reloaded.get(other.id) is not None
    assert reloaded.get("m-twin-b") is None
    assert reloaded.get(item.id).metadata["superseded_by_id"] == other.id
