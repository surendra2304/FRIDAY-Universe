"""UTP-128 probe: scope-filtered ranking. Run from Memora/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from memora_upgrade.ranking_scope import rank_scoped
except ImportError:
    rank_scoped = None
check("ranking API exists", rank_scoped is not None)
if rank_scoped:
    records = [{"id": "a", "scope": "team", "relevance": 0.5},
               {"id": "b", "scope": "team", "relevance": 0.9},
               {"id": "hidden", "scope": "team", "relevance": 1.0,
                "hidden": True},
               {"id": "other", "scope": "private", "relevance": 0.99}]
    result = rank_scoped(records, allowed_scope="team")
    print(result)
    ids = [r["id"] for r in result["ordering"]]
    check("hidden/out-of-scope excluded", ids == ["b", "a"])
    check("config+provenance recorded",
          result["config"] and result["provenance"]
          == "scope_filtered_before_ranking")
    check("empty scope empty",
          rank_scoped(records, allowed_scope="x")["ordering"] == [])
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
