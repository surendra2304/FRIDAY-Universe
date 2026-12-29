"""UTP-262 probe: scoped graph ranking. Run from Memora/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from memora_upgrade.graph_ranking_scope import rank_with_graph_boost
except ImportError:
    rank_with_graph_boost = None

check("graph ranking API exists", rank_with_graph_boost is not None)
if rank_with_graph_boost:
    entries = [
        {"id": "fixture-a", "base_score": 0.90, "graph_weight": 0.0},
        {"id": "fixture-b", "base_score": 0.80, "graph_weight": 99.0},
        {"id": "fixture-out", "base_score": 0.10, "graph_weight": 99.0},
    ]
    view = rank_with_graph_boost(
        entries, authorized_ids=["fixture-a", "fixture-b"])
    print(view)
    check("only authorized ids", "fixture-out" not in view["ids"])
    check("boost bounded, base not masked",
          view["results"][1]["boost_applied"] == 0.10
          and view["ids"][0] == "fixture-a")
    check("base/boost separate in receipts",
          all(r["final_score"] == r["base_score"] + r["boost_applied"]
              for r in view["results"]))

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
