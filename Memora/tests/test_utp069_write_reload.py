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
    assert store.stats().memories == 0
    assert store.list_tenant("utp069-tenant") == []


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


def test_m16_acknowledged_write_survives_reload(tmp_path):
    path = str(tmp_path / "memora-store.json")
    store = MemoryStore(path=path)
    item = _write(IngestionService(store), "client-01")
    reloaded = MemoryStore(path=path)
    assert reloaded.get(item.id).text == item.text


def _item(memory_id, text, agent="client-01"):
    from memora_upgrade.models import MemoryItem
    return MemoryItem(
        id=memory_id, tenant_id="utp069-tenant", owner_agent_id=agent,
        kind=MemoryKind.SEMANTIC, text=text,
        scope=MemoryScope(tenant_id="utp069-tenant", agent_id=agent),
        confidence=0.9, importance=0.5,
    )


def test_replace_removes_stale_dedup_key(tmp_path):
    path = str(tmp_path / "store.json")
    store = MemoryStore(path=path)
    store.put(_item("a", "first marker"))
    store.put(_item("a", "second marker"), allow_replace=True)
    # Old dedup key must be free again pre-reload, matching post-reload.
    store.put(_item("b", "first marker"))
    assert store.stats().memories == 2
    assert MemoryStore(path=path).stats().memories == 2
    # allow_replace under a new id replaces the dedup owner.
    store.put(_item("c", "second marker"), allow_replace=True)
    assert store.get("a") is None and store.get("c") is not None
    assert MemoryStore(path=path).stats().memories == 2


def test_strict_load_duplicate_dedup_and_event_ids(tmp_path):
    import json
    path = str(tmp_path / "store.json")
    store = MemoryStore(path=path)
    store.put(_item("a", "first marker"))
    from memora_upgrade.models import MemoryEvent
    store.append_event(MemoryEvent.create("t", "utp069-tenant", "client-01", "a", {}))
    state = json.loads((tmp_path / "store.json").read_text())
    dup_dedup = json.loads(json.dumps(state))
    row = dict(dup_dedup["memories"][0]); row["id"] = "b"
    dup_dedup["memories"].append(row)
    (tmp_path / "store.json").write_text(json.dumps(dup_dedup))
    with pytest.raises(StorageUnavailableError):
        MemoryStore(path=path)
    dup_event = json.loads(json.dumps(state))
    dup_event["events"].append(dict(dup_event["events"][0]))
    (tmp_path / "store.json").write_text(json.dumps(dup_event))
    with pytest.raises(StorageUnavailableError):
        MemoryStore(path=path)


def test_cross_instance_concurrent_writes_no_loss(tmp_path):
    import threading
    path = str(tmp_path / "store.json")
    stores = [MemoryStore(path=path), MemoryStore(path=path)]
    errors = []

    def write(store, prefix):
        try:
            for i in range(15):
                store.put(_item(f"{prefix}-{i}", f"{prefix} marker {i}", agent=prefix))
        except Exception as exc:  # noqa: BLE001 - collected and asserted
            errors.append(exc)

    threads = [threading.Thread(target=write, args=(s, f"client-{n}"))
               for n, s in enumerate(stores)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []
    assert MemoryStore(path=path).stats().memories == 30
