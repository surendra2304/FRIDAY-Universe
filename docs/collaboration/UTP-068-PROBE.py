"""UTP-068 probe: shared memory adoption. Run from Memora/."""
import sys
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from app.memory_adoption import MemoryAdoptionStore
except ImportError:
    MemoryAdoptionStore=None
check("adoption API exists", MemoryAdoptionStore is not None)
if MemoryAdoptionStore:
    store=MemoryAdoptionStore()
    store.put("mem-shared",owner="agent-a",scope="SHARED",key="fixture_colour",value="teal",
              allowed_agents={"agent-b"})
    store.put("mem-private",owner="agent-a",scope="PRIVATE",key="fixture_colour",value="decoy-red")
    result=store.adopt(agent_id="agent-b",key="fixture_colour")
    print(result)
    check("adopts allowed shared fact with exact receipt",
          result["status"]=="adopted" and result["value"]=="teal"
          and result["receipt"]["memory_id"]=="mem-shared"
          and result["receipt"]["consumer"]=="agent-b")
    check("private decoy absent", "decoy-red" not in str(result))
    denied=store.adopt(agent_id="agent-c",key="fixture_colour")
    check("unauthorized agent does not adopt", denied["status"]=="missing_evidence" and denied.get("value") is None)
    store.remove("mem-shared")
    gone=store.adopt(agent_id="agent-b",key="fixture_colour")
    check("removed fact -> missing evidence, not invented",
          gone["status"]=="missing_evidence" and gone.get("value") is None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
