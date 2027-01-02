"""UTP-143 probe: write failure freshness. Run from IntelX/."""
import sys

sys.path.insert(0, ".")
from intelx.agents.local_write import LocalWriteStore, TransientWriteError

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


store = LocalWriteStore(max_retries=3)
times = iter([100.0, 200.0])  # pre-write validation, then success
calls = []


def flaky(item_id, payload):
    calls.append(item_id)
    if len(calls) == 1:
        raise TransientWriteError("disk busy")


result = store.write("item-1", {"v": 1}, writer=flaky,
                     clock=lambda: next(times))
print(result)
check("retry success one record actual timestamp",
      result["status"] == "written" and result["timestamp"] == 200.0
      and store.count() == 1)
store2 = LocalWriteStore(max_retries=2)
failed = store2.write(
    "item-2", {"v": 2},
    writer=lambda i, p: (_ for _ in ()).throw(TransientWriteError("busy")),
    clock=lambda: 300.0)
print(failed)
check("persistent failure typed bounded not current/delivered",
      failed["error_type"] == "persistent_write_failure"
      and failed["attempts"] == 2 and failed["current"] is False
      and failed["delivered"] is False and store2.count() == 0)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
