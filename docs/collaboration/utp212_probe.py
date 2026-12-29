"""UTP-212 probe: conflicting/malformed latest values defer, never coerce.

Run from repo root with Futuris on sys.path, e.g.
  PYTHONPATH=Futuris:. python3 docs/collaboration/utp212_probe.py
Exits non-zero if any case differs from expectation.
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4

os.environ.setdefault(
    "DATABASE_URL", "oracle+oracledb://dummy:dummy@localhost:1521/dummy"
)

import pandas as pd

from futuris.core.resolution import OutcomeResolver, ResolutionNotReadyError

UTC = timezone.utc
AS_OF = datetime(2026, 12, 20, tzinfo=UTC)
EXPIRES = AS_OF + timedelta(hours=24)
TARGET = "fixture:utp212:measured_24h"
LATEST = AS_OF + timedelta(hours=20)
OLDER = AS_OF + timedelta(hours=10)


def run(rows, cols=("timestamp", "series_id", "value")):
    resolver = OutcomeResolver()
    resolver.register_target_value_resolution(TARGET)
    forecast = SimpleNamespace(
        forecast_id=uuid4(), target=TARGET, as_of=AS_OF,
        expires_at=EXPIRES, evidence=[],
    )
    if "value" in cols:
        frame = pd.DataFrame(
            {
                "timestamp": [r[0] for r in rows],
                "series_id": [r[1] for r in rows],
                "value": pd.array([r[2] for r in rows], dtype=object),
            }
        )
    else:
        frame = pd.DataFrame(rows, columns=list(cols))
    try:
        out = resolver.resolve_forecast(forecast, frame)
        return f"RESOLVED {out.observed_value}"
    except ResolutionNotReadyError:
        return "DEFER"
    except Exception as exc:  # raw crash = probe failure, reported as-is
        return f"RAW {type(exc).__name__}"


CASES = [
    ("agree", [(OLDER, TARGET, 5.0), (LATEST, TARGET, 7.0),
               (LATEST, TARGET, 7.0)], "RESOLVED 7.0"),
    ("conflict", [(OLDER, TARGET, 5.0), (LATEST, TARGET, 2.0),
                  (LATEST, TARGET, 8.0)], "DEFER"),
    ("huge", [(OLDER, TARGET, 5.0), (LATEST, TARGET, 10**400)], "DEFER"),
    ("complex", [(OLDER, TARGET, 5.0), (LATEST, TARGET, 7 + 0j)], "DEFER"),
    ("bytes", [(OLDER, TARGET, 5.0), (LATEST, TARGET, b"7")], "DEFER"),
    ("bytearray", [(OLDER, TARGET, 5.0),
                   (LATEST, TARGET, bytearray(b"7"))], "DEFER"),
    ("str", [(OLDER, TARGET, 5.0), (LATEST, TARGET, "7.0")], "DEFER"),
    ("bool", [(OLDER, TARGET, 5.0), (LATEST, TARGET, True)], "DEFER"),
    ("nan+valid", [(OLDER, TARGET, 5.0), (LATEST, TARGET, float("nan")),
                   (LATEST, TARGET, 7.0)], "DEFER"),
    ("pd.NA", [(OLDER, TARGET, 5.0), (LATEST, TARGET, pd.NA)], "DEFER"),
]

def main():
    failures = 0
    for name, rows, expected in CASES:
        got = run(rows)
        ok = got == expected
        failures += 0 if ok else 1
        print(f"{name}: {got} (expected {expected}) {'OK' if ok else 'FAIL'}")
    got = run([(OLDER, TARGET), (LATEST, TARGET)],
              cols=("timestamp", "series_id"))
    ok = got == "DEFER"
    failures += 0 if ok else 1
    print(f"missing-value-col: {got} (expected DEFER) {'OK' if ok else 'FAIL'}")
    try:
        import numpy as np
        got = run([(OLDER, TARGET, 5.0), (LATEST, TARGET, np.bool_(True))])
        ok = got == "DEFER"
        failures += 0 if ok else 1
        print(f"numpy-bool: {got} (expected DEFER) {'OK' if ok else 'FAIL'}")
    except ImportError:
        print("numpy-bool: SKIPPED (numpy unavailable)")
    print(f"{'ALL OK' if failures == 0 else f'{failures} FAILURES'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
