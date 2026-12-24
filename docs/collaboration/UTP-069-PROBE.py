"""UTP-069 probe: acknowledged writes survive isolated reload. Run from Memora/."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from app.durable_memory_store import DurableMemoryStore, StorageUnavailable
except ImportError:
    DurableMemoryStore=None
check("durable store API exists", DurableMemoryStore is not None)
if DurableMemoryStore:
    tmp=Path(tempfile.mkdtemp(prefix="utp069_")); path=tmp/"store.json"
    clients=[f"client-{i}" for i in range(10)]
    store=DurableMemoryStore(path); rows=[]
    for c in clients:
        r=store.write(client_path=f"adapter/{c}",marker_id=f"marker-{c}",value=f"value-{c}")
        rows.append(r)
    check("one evidence row per client acknowledged",
          len(rows)==10 and all(r["acknowledged"] and r["client_path"].startswith("adapter/") for r in rows))
    check("read-back before reload", all(store.read(f"marker-{c}")==f"value-{c}" for c in clients))
    reloaded=DurableMemoryStore(path)
    check("after reload each exactly once",
          reloaded.count()==10 and all(reloaded.read(f"marker-{c}")==f"value-{c}" for c in clients))
    # storage outage: path is a directory -> write must fail typed, no ack
    bad=DurableMemoryStore(tmp)  # directory as file
    try:
        bad.write(client_path="adapter/x",marker_id="marker-x",value="v"); raised=None
    except StorageUnavailable as e: raised=e
    check("outage typed failure, no false acknowledgement", raised is not None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
