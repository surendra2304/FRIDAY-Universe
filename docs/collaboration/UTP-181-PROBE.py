"""UTP-181 probe: challenger promotion gate (fix #4810).

Run from Forge/:  python ../docs/collaboration/UTP-181-PROBE.py
Exits non-zero if any check fails.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Forge"))

from app.verification.challenger_promotion import Candidate, judge  # noqa: E402


def cand(name, artifact, passed=True, tests=10, score=100.0, evidence="same"):
    return Candidate(name, artifact, passed, tests, score,
                     test_evidence_artifact=artifact if evidence == "same"
                     else evidence)


CHAMPION = cand("champion", "artifact://champion", score=100.0)
checks = []


def check(label, condition):
    checks.append((label, bool(condition)))
    print(("PASS" if condition else "FAIL"), label)


check("strong bound challenger promoted",
      judge(CHAMPION, cand("strong", "artifact://s", score=106.0),
            threshold=5)["promoted"] == "strong")
check("exact tie keeps incumbent",
      judge(CHAMPION, cand("tied", "artifact://t", score=105.0),
            threshold=5)["reason"] == "exact_threshold_tie_incumbent")
check("fast empty never promoted",
      judge(CHAMPION, Candidate("fast", None, True, 10, 999.0),
            threshold=5)["promoted"] == "champion")
check("same-name challenger refused",
      judge(CHAMPION, cand("champion", "artifact://x", score=999.0),
            threshold=5)["reason"] == "duplicate_candidate_name")
check("surrogate name refused, not echoed",
      judge(CHAMPION, cand("\ud800", "artifact://x", score=999.0),
            threshold=5)["challenger"] is None)
check("javascript artifact not usable",
      judge(CHAMPION, cand("x", "javascript:alert(1)", score=999.0),
            threshold=5)["reason"] == "challenger_not_usable")
check("unbound test evidence not usable",
      judge(CHAMPION, cand("x", "artifact://mine", score=999.0,
                           evidence="artifact://other"),
            threshold=5)["reason"] == "challenger_not_usable")
check("huge tests_executed refused",
      judge(CHAMPION, cand("x", "artifact://x", tests=10**400, score=999.0),
            threshold=5)["reason"] == "challenger_not_usable")
overflow = judge(cand("low", "artifact://low", score=-1e308),
                 cand("high", "artifact://high", score=1e308), threshold=5)
check("margin-overflow pair does not promote, strict JSON",
      overflow["promoted"] == "low"
      and json.dumps(overflow, allow_nan=False))
check("dict candidate typed failure",
      judge(CHAMPION, {"name": "x"}, threshold=5)["reason"]
      == "invalid_candidate")

failed = [label for label, ok in checks if not ok]
print(f"{len(checks) - len(failed)}/{len(checks)} probe checks passed")
raise SystemExit(1 if failed else 0)
