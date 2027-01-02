"""UTP-069 probe: acknowledged writes survive an isolated reload.

Run from Memora/:  python3 ../docs/collaboration/UTP-069-PROBE.py
Ten local client fixtures write unique nonpersonal markers through the
real IngestionService adapter into a durable MemoryStore in a temporary
directory, read back, reinitialize only the disposable store, and read
back again. A storage-outage control must fail typed and ack nothing.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Memora"))

from memora_upgrade.ingestion import IngestionService
from memora_upgrade.models import MemoryKind, MemoryScope
from memora_upgrade.store import MemoryStore, StorageUnavailableError

CLIENTS = [f"client-{i:02d}" for i in range(1, 11)]
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")


def write(service, client):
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


with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "memora-store.json")
    store = MemoryStore(path=path)
    service = IngestionService(store)
    rows = []
    for client in CLIENTS:
        item = write(service, client)
        back = store.get(item.id)
        rows.append((client, item.id, back is not None and back.text == item.text))
        print(f"ROW client={client} path=IngestionService.ingest->MemoryStore.put "
              f"marker_id={item.id} write=acknowledged durable_readback={rows[-1][2]}")
    check("ten clients acknowledged with durable read-back",
          len(rows) == 10 and all(r[2] for r in rows))

    reloaded = MemoryStore(path=path)
    exact = all(
        len([m for m in reloaded.list_tenant("utp069-tenant") if m.id == mid]) == 1
        for _, mid, _ in rows
    )
    check("after isolated reload each marker matches exactly once",
          exact and reloaded.stats().memories == 10,
          f"memories={reloaded.stats().memories}")

    blocker = os.path.join(tmp, "blocker")
    with open(blocker, "w") as fh:
        fh.write("not a directory")
    outage = MemoryStore(path=os.path.join(blocker, "store.json"))
    try:
        write(IngestionService(outage), "client-01")
        check("storage outage typed failure, nothing acknowledged", False, "no error")
    except StorageUnavailableError as exc:
        check("storage outage typed failure, nothing acknowledged",
              True, str(exc)[:80])

    corrupt = os.path.join(tmp, "corrupt.json")
    with open(corrupt, "w") as fh:
        fh.write("{not json")
    try:
        MemoryStore(path=corrupt)
        check("corrupt reload typed failure, not empty store", False, "no error")
    except StorageUnavailableError:
        check("corrupt reload typed failure, not empty store", True)

    # Muse X3 author-fix residuals (claim 8094522408).
    from dataclasses import replace as _replace
    rpath = os.path.join(tmp, "residuals.json")
    rstore = MemoryStore(path=rpath)
    first = write(IngestionService(rstore), "client-01")
    rstore.put(_replace(first, id="m-twin"), allow_replace=True)
    check("allow_replace dedup collision reloads with one entry",
          MemoryStore(path=rpath).stats().memories == 1)
    refused = True
    for bad in (_replace(first, id="m-a", created_at="2026-01-01"),
                _replace(first, id="m-b", metadata={"api_key": "synthetic"}),
                _replace(first, id="s_e_c_r_e_t-1")):
        try:
            rstore.put(bad); refused = False
        except StorageUnavailableError:
            pass
    check("typed datetime / secret metadata / split-letter id refused", refused)

print(f"UTP-069 PROBE {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
