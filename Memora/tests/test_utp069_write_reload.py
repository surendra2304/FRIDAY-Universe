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


def test_muse11_residual_variants():
    from memora_upgrade.store import _clean_id
    for bad in ("akia123", "aiza123", "sk-ab1", "auth-1", "key-1"):
        assert not _clean_id(bad)
    assert _clean_id("secretary-1")
