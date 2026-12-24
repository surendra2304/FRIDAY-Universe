"""UTP-069: acknowledged writes survive isolated reload."""
import pytest

from app.durable_memory_store import DurableMemoryStore, StorageUnavailable


def test_ten_clients_reload_exactly_once(tmp_path):
    path = tmp_path / "store.json"
    store = DurableMemoryStore(path)
    rows = [store.write(client_path=f"adapter/client-{i}",
                        marker_id=f"marker-client-{i}", value=f"value-{i}")
            for i in range(10)]
    assert len(rows) == 10
    assert all(r["acknowledged"] for r in rows)
    reloaded = DurableMemoryStore(path)
    assert reloaded.count() == 10
    for i in range(10):
        assert reloaded.read(f"marker-client-{i}") == f"value-{i}"


def test_storage_outage_no_false_acknowledgement(tmp_path):
    bad = DurableMemoryStore(tmp_path)  # directory as store file
    with pytest.raises(StorageUnavailable):
        bad.write(client_path="adapter/x", marker_id="marker-x", value="v")
