"""UTP-044 probe: typed fallback-reason cause discipline (Inference).

Run from the repo root:  python3 docs/collaboration/UTP-044-PROBE.py
Imports the route module with a placeholder database URL (no live
database is contacted) and checks the typed-code helper directly:
only an explicit, known ``selection_reason`` speaks for a selection
record, and with no established cause the code is None — never a
fabricated ``provider_fallback`` default.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault(
    "DATABASE_URL",
    "oracle+oracledb://INFERENCE:placeholder@adb.example.com:1522/?service_name=TEST",
)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Inference"))

from app.api.v1_core_routes import _fallback_reason_code as code  # noqa: E402

CHECKS = [
    ("quarantined reason", code({"selection_reason": "model_quarantined"}), "model_quarantined"),
    (
        "not-in-catalogue reason",
        code({"selection_reason": "requested_model_not_in_catalogue"}),
        "requested_model_not_in_catalogue",
    ),
    ("degraded reason", code({"selection_reason": "provider_degraded"}), "provider_degraded"),
    ("attempt-failed reason", code({"selection_reason": "attempt_failed"}), "attempt_failed"),
    ("string substring establishes nothing", code("xx redirected_from_quarantined yy"), None),
    (
        "dict without reason establishes nothing",
        code({"model": "x", "redirected_from_quarantined": {}}),
        None,
    ),
    ("unknown reason", code({"selection_reason": "something_else"}), None),
    ("none reason", code({"selection_reason": None}), None),
    ("int reason", code({"selection_reason": 42}), None),
    ("no selection no cause", code(None), None),
    ("blank fallback reason", code(None, fallback_reason="   "), None),
    ("degraded attempt", code(None, attempt_failed=True, degraded=True), "provider_degraded"),
    ("outside attempt", code(None, attempt_failed=True, degraded=False), "attempt_failed"),
    ("provider fallback", code(None, fallback_reason="primary down"), "provider_fallback"),
    (
        "selection cause preserved over attempt",
        code({"selection_reason": "model_quarantined"}, attempt_failed=True, degraded=True),
        "model_quarantined",
    ),
]


def main() -> int:
    failed = 0
    for name, got, want in CHECKS:
        ok = got == want
        failed += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} {name}: {got!r} (want {want!r})")
    print(f"{len(CHECKS) - failed}/{len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
