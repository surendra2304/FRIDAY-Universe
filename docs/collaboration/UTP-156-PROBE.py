"""UTP-156 probe: rolling usage across midnight restart, replay hardening.

Run from the repo root: python3 docs/collaboration/UTP-156-PROBE.py
Prints one line per check and a final N/N summary; exits non-zero on
any failure.
"""

import importlib.util
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

os.environ.setdefault("INFERENCE_QUOTA_LEDGER_DIR", tempfile.mkdtemp())

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "quota_ledger", ROOT / "Inference/app/providers/quota_ledger.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

PACIFIC = mod.PACIFIC
QuotaLedger = mod.QuotaLedger
pacific_date = mod.pacific_date
MID = datetime(2026, 12, 24, 0, 0, tzinfo=PACIFIC).timestamp()

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'} {name}")


def event(provider, ts, total=100, **kw):
    e = {"provider": provider, "model": "m1", "outcome": "success",
         "ts": ts, "date": pacific_date(ts) if isinstance(ts, (int, float))
         and not isinstance(ts, bool) and abs(ts) < 1e12 else "2026-12-23",
         "total_tokens": total}
    e.update(kw)
    return e


def ledger(events, now=MID + 5, file_ts=MID - 30):
    d = Path(tempfile.mkdtemp())
    (d / f"quota_ledger-{pacific_date(file_ts)}.jsonl").write_text(
        "\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")
    return QuotaLedger(ledger_dir=d, now=now)


# Rolling window survives midnight restart; daily stays today-only.
led = ledger([event("groq", MID - 30, 100), event("groq", MID - 10, None),
              event("gemini", MID - 20, 50)])
snap = led.snapshot(now=MID + 5)
check("rolling preserved", snap["providers"]["groq"]["rolling_minute"]["requests_in_window"] == 2)
check("rolling measured", snap["providers"]["groq"]["rolling_minute"]["measured_tokens"] == 100)
check("daily today-only", snap["providers"]["groq"]["requests_today"] == 0
      and "gemini" not in snap["providers"])
check("rolling expires", led.snapshot(now=MID + 61)["providers"].get(
    "groq", {}).get("rolling_minute", {}).get("requests_in_window", 0) == 0)

# Overflow inputs are skipped, never raw OverflowError.
led = ledger([event("groq", 10**400), event("groq", MID - 30, 10**400),
              event("groq", MID - 20, 50)])
check("huge ts/tokens skipped", led._events_replayed == 1
      and led.snapshot(now=MID + 5)["providers"]["groq"]["rolling_minute"]["measured_tokens"] == 50)

# Type-exact replay: no string/bool/NaN coercion.
led = ledger([event("groq", str(MID - 30)), event("groq", True),
              event("groq", float("nan")), event("groq", MID - 30, True),
              event("groq", MID - 30, "100")])
check("type-blind replay refused", led._events_replayed == 0)

# Provider must be canonical; phantom buckets never appear.
for provider in (123, "", " groq ", "GROQ", "\ud800groq"):
    led = ledger([event(provider, MID - 30)])
    check(f"provider {provider!r} refused", led._events_replayed == 0
          and led.snapshot(now=MID + 5)["providers"] == {})

# File day, date field and ts must agree.
led = ledger([event("gemini", MID + 3600, 10)], file_ts=MID - 30)
check("future event in yesterday file refused", led._events_replayed == 0)
stale = event("gemini", MID - 3600, 10)
stale["date"] = pacific_date(MID)
led = ledger([stale], file_ts=MID)
check("yesterday ts with today date refused", led._events_replayed == 0)

# Duplicate identical lines replay once.
e = event("groq", MID - 30, 100)
led = ledger([e, dict(e), dict(e)])
check("duplicates deduped", led._events_replayed == 1
      and led.snapshot(now=MID + 5)["providers"]["groq"]["rolling_minute"]["measured_tokens"] == 100)

# Extreme now is a typed ValueError in ctor and snapshot.
for bad in (1e308, -1e308):
    try:
        QuotaLedger(ledger_dir=Path(tempfile.mkdtemp()), now=bad)
        check(f"ctor now={bad} ValueError", False)
    except ValueError:
        check(f"ctor now={bad} ValueError", True)
    try:
        QuotaLedger(ledger_dir=Path(tempfile.mkdtemp()), now=MID).snapshot(now=bad)
        check(f"snapshot now={bad} ValueError", False)
    except ValueError:
        check(f"snapshot now={bad} ValueError", True)

passed = sum(1 for _, ok in results if ok)
print(f"{passed}/{len(results)}")
sys.exit(0 if passed == len(results) else 1)
