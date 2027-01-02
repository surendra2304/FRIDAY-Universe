"""UTP-172 probe: controlled mixed-load routing rehearsal accounting.

Run from Inference/: python3 ../docs/collaboration/UTP-172-PROBE.py
Offline, synthetic fake endpoints only, no provider spend.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Inference"))

from app.inference_runtime.mixed_load_rehearsal import PROFILE, run_rehearsal


async def main() -> int:
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))
        print(("PASS" if ok else "FAIL"), name)

    report = await run_rehearsal()
    by_id = {o["request_id"]: o for o in report["outcomes"]}
    check("12 ids accounted exactly once",
          [o["request_id"] for o in report["outcomes"]] == [e.request_id for e in PROFILE])
    check("totals 12 accounted 10 success 2 failure",
          report["totals"] == {"expected": 12, "accounted": 12, "success": 10, "failure": 2})
    check("per-class reconcile 4/4 each",
          all(c["accounted"] == 4 and c["success"] + c["failure"] == 4
              for c in report["per_class"].values()))
    check("chat 4 success", report["per_class"]["chat"]["success"] == 4)
    check("json 3 success 1 failure", report["per_class"]["json"] == {"expected": 4, "accounted": 4, "success": 3, "failure": 1})
    check("tools 3 success 1 failure", report["per_class"]["tools"] == {"expected": 4, "accounted": 4, "success": 3, "failure": 1})
    check("delayed tools-4 typed deadline_exceeded",
          by_id["utp172-tools-4"]["failure"] == "deadline_exceeded"
          and by_id["utp172-tools-4"]["status"] == "failure")
    check("schema json-4 typed schema_mismatch",
          by_id["utp172-json-4"]["failure"] == "schema_mismatch"
          and by_id["utp172-json-4"]["status"] == "failure")
    check("successes capability-compatible route",
          all(o["provider"] == f"fake-{o['capability_class']}"
              for o in report["outcomes"] if o["status"] == "success"))
    check("one attempt each, no duplicate terminal",
          all(o["attempts"] == 1 for o in report["outcomes"]) and report["reconciled"])
    check("concurrency cap 3 respected, load overlapped",
          report["concurrency_cap"] == 3 and 2 <= report["max_in_flight"] <= 3)
    check("no wave5/production capacity claim",
          report["fixture"] is True and not report["wave5_claim"]
          and not report["production_capacity_claim"])
    passed = sum(1 for _, ok in checks if ok)
    print(f"UTP-172 probe {passed}/{len(checks)}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
