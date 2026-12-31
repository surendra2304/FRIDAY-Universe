"""UTP-068 probe: shared memory adoption. Run from Memora/."""
import sys
sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from app.memory_adoption import AdoptionPermissionError, MemoryAdoptionStore
except ImportError:
    MemoryAdoptionStore = None
check("adoption API exists", MemoryAdoptionStore is not None)
if MemoryAdoptionStore:
    store = MemoryAdoptionStore()
    store.put("mem-shared", owner="agent-a", scope="SHARED",
              key="fixture_colour", value="teal", allowed_agents={"agent-b"})
    store.put("mem-private", owner="agent-a", scope="PRIVATE",
              key="fixture_colour", value="decoy-red")
    result = store.adopt(agent_id="agent-b", key="fixture_colour")
    print(result)
    check("adopts allowed shared fact with exact receipt",
          result["status"] == "adopted" and result["value"] == "teal"
          and result["receipt"]["memory_id"] == "mem-shared"
          and result["receipt"]["consumer"] == "agent-b")
    check("private decoy absent", "decoy-red" not in str(result))
    denied = store.adopt(agent_id="agent-c", key="fixture_colour")
    check("unauthorized agent does not adopt",
          denied["status"] == "missing_evidence"
          and denied.get("value") is None)
    # Owner-private precedence over the SHARED grant for the owner.
    own = store.adopt(agent_id="agent-a", key="fixture_colour")
    check("owner adopts own private record first",
          own["value"] == "decoy-red"
          and own["receipt"]["memory_id"] == "mem-private")
    # Removal: owner-checked, strip-normalized, typed.
    try:
        store.remove(" mem-shared ", owner="agent-b")
        check("non-owner removal refused", False)
    except AdoptionPermissionError:
        check("non-owner removal refused", True)
    check("record intact after refused removal",
          store.adopt(agent_id="agent-b", key="fixture_colour")["value"]
          == "teal")
    try:
        store.remove(["mem-shared"], owner="agent-a")
        check("unhashable removal identity typed-refused", False)
    except ValueError:
        check("unhashable removal identity typed-refused", True)
    check("padded owner removal removes",
          store.remove(" mem-shared ", owner="agent-a") is True)
    gone = store.adopt(agent_id="agent-b", key="fixture_colour")
    check("removed fact -> missing evidence, not invented",
          gone["status"] == "missing_evidence" and gone.get("value") is None)
    # Dict allowed_agents must not silently grant its keys.
    try:
        store.put("m2", owner="agent-a", scope="SHARED", key="k2", value=1,
                  allowed_agents={"agent-b": False})
        check("dict allowed_agents rejected", False)
    except ValueError:
        check("dict allowed_agents rejected", True)
    # Lone surrogates refused in identity and value.
    for label, kwargs in (
            ("surrogate memory_id refused",
             dict(memory_id="m\ud800", owner="a", scope="PRIVATE",
                  key="k", value=1)),
            ("surrogate value refused",
             dict(memory_id="m", owner="a", scope="PRIVATE", key="k",
                  value="x\ud800")),
            ("surrogate agent refused",
             dict(memory_id="m", owner="a", scope="SHARED", key="k",
                  value=1, allowed_agents={"b\ud800"}))):
        try:
            MemoryAdoptionStore().put(**kwargs)
            check(label, False)
        except ValueError:
            check(label, True)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
