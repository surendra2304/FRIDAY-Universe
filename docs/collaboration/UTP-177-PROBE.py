"""UTP-177 probe: per-item source freshness. Run from IntelX/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from intelx.feed.source_freshness import synthesize_with_freshness
except ImportError:
    synthesize_with_freshness = None

check("source freshness API exists", synthesize_with_freshness is not None)
if synthesize_with_freshness:
    items = [
        {"item_id": "fresh", "claim": "new", "source": "a",
         "observed_at": "2026-12-24T11:30:00Z",
         "retrieved_at": "2026-12-24T11:31:00Z",
         "supported": True, "refresh_status": "available"},
        {"item_id": "stale", "claim": "old", "source": "b",
         "observed_at": "2026-12-20T12:00:00Z",
         "retrieved_at": "2026-12-20T12:05:00Z",
         "supported": True, "refresh_status": "unavailable"},
    ]
    report = synthesize_with_freshness(
        items, now="2026-12-24T12:00:00Z", stale_after_seconds=86_400)
    print(report)
    by_id = {i["item_id"]: i for i in report["items"]}
    check("fresh item does not make stale item look refreshed",
          by_id["fresh"]["freshness"] == "current"
          and by_id["stale"]["freshness"] == "stale"
          and by_id["stale"]["observed_at"] == "2026-12-20T12:00:00Z"
          and report["mixed_freshness"] is True)
    check("missing corroboration explicit, context retained",
          report["missing_corroboration"] == ["stale"]
          and by_id["stale"]["claim"] == "old"
          and report["verified_claims"] == ["fresh"])
    import math
    check("nonfinite threshold and blank identity rejected",
          synthesize_with_freshness(
              items, now="2026-12-24T12:00:00Z",
              stale_after_seconds=math.inf)["status"]
          == "invalid_request"
          and synthesize_with_freshness(
              [dict(items[0], item_id=" ")],
              now="2026-12-24T12:00:00Z",
              stale_after_seconds=86_400)["verified_claims"] == [])
    check("bare string items and padded unavailable rejected/normalized",
          synthesize_with_freshness(
              "abc", now="2026-12-24T12:00:00Z",
              stale_after_seconds=86_400)["status"] == "invalid_request"
          and synthesize_with_freshness(
              [dict(items[1], refresh_status=" unavailable ")],
              now="2026-12-24T12:00:00Z",
              stale_after_seconds=86_400)["missing_corroboration"]
          == ["stale"])

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
