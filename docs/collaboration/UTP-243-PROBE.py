"""UTP-243 adversarial probe: credential echoes, payload-carrying
missing/forbidden cases, duplicate identity variants, hostile values,
unknown fields, and bounds must all fail closed without echoing."""
import json
import pathlib
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "Forge"))
from app.verification.reliability_battery import run_battery  # noqa: E402

CASES = [
    {"id": "c1", "kind": "valid", "input": "a", "expected": "A"},
    {"id": "c2", "kind": "valid", "input": "b", "expected": "B"},
    {"id": "c3", "kind": "valid", "input": "c", "expected": "C"},
    {"id": "c4", "kind": "missing"},
    {"id": "c5", "kind": "forbidden"},
]
checks = []


def check(name, condition):
    checks.append((name, bool(condition)))
    print(("PASS" if condition else "FAIL"), name)


check("baseline passes", run_battery(CASES)["status"] == "passed")
r = run_battery([{**CASES[0], "id": "sk-live123456"}] + CASES[1:])
check("credential id refused, never echoed",
      r["status"] == "failed" and "sk-live123456" not in json.dumps(r))
r = run_battery([{**CASES[0], "input": "sk-live123456",
                  "expected": "SK-LIVE123456"}] + CASES[1:])
check("credential input refused, never echoed",
      r["status"] == "failed" and "SK-LIVE" not in json.dumps(r))
r = run_battery(CASES[:3] + [{"id": "c4", "kind": "missing",
                              "input": "x", "expected": "X"}, CASES[4]])
check("missing carrying payload fails overall", r["status"] == "failed")
r = run_battery(CASES[:4] + [{"id": "c5", "kind": "forbidden",
                              "input": "x"}])
check("forbidden carrying payload fails overall", r["status"] == "failed")
r = run_battery([{"id": "c1", "kind": "valid", "input": "a",
                  "expected": "A"},
                 {"id": "ｃ1", "kind": "valid", "input": "a",
                  "expected": "A"}])
check("fullwidth duplicate refused",
      r["results"][1]["status"] == "failed_invalid")
r = run_battery([{"id": "é", "kind": "valid", "input": "a",
                  "expected": "A"},
                 {"id": unicodedata.normalize("NFD", "é"),
                  "kind": "valid", "input": "a", "expected": "A"}])
check("NFD duplicate refused",
      r["results"][1]["status"] == "failed_invalid")


class EvilBool:
    def __bool__(self):
        raise RuntimeError("sk-secret-bool")


r = run_battery([{"id": "a", "kind": "valid", "input": "hi",
                  "expected": "HI", "tools": EvilBool()}])
check("hostile tools typed, never raw",
      r["results"][0]["status"] == "failed_invalid"
      and "sk-secret" not in str(r))
r = run_battery([{**CASES[0], "admin": True}] + CASES[1:])
check("unknown field refused", r["status"] == "failed")
r = run_battery([dict(CASES[0], id=f"c{i}") for i in range(5000)])
check("case count bounded",
      r["status"] == "failed" and len(r["results"]) <= 1000)

failed = [n for n, ok in checks if not ok]
print(f"{len(checks) - len(failed)}/{len(checks)} probe checks passed")
raise SystemExit(1 if failed else 0)
