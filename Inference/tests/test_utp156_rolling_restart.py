"""UTP-156: rolling provider usage across a midnight restart."""

import json
from datetime import datetime, timedelta

from app.providers.quota_ledger import PACIFIC, QuotaLedger, pacific_date


def _write(path, events):
    path.write_text("\n".join(json.dumps(e) for e in events) + "\n",
                    encoding="utf-8")


def _event(provider, ts, total_tokens=None):
    return {"provider": provider, "model": "m1", "outcome": "success",
            "ts": ts, "date": pacific_date(ts),
            "total_tokens": total_tokens}


def test_midnight_restart_preserves_rolling_not_daily(tmp_path):
    midnight = datetime(2026, 12, 24, 0, 0, tzinfo=PACIFIC).timestamp()
    yesterday = [
        _event("groq", midnight - 120, 999),   # outside rolling minute
        _event("groq", midnight - 30, 100),    # inside, measured
        _event("groq", midnight - 10, None),   # inside, unmeasured
        _event("gemini", midnight - 20, 50),   # daily provider
    ]
    _write(tmp_path / f"quota_ledger-{pacific_date(midnight - 1)}.jsonl",
           yesterday)
    ledger = QuotaLedger(ledger_dir=tmp_path, now=midnight + 5)
    snap = ledger.snapshot(now=midnight + 5)
    rolling = snap["providers"]["groq"]["rolling_minute"]
    assert rolling["requests_in_window"] == 2
    assert rolling["measured_requests_in_window"] == 1
    assert rolling["measured_tokens"] == 100
    assert snap["providers"]["groq"]["requests_today"] == 0
    assert "gemini" not in snap["providers"]
    # Rolling entries expire naturally.
    later = ledger.snapshot(now=midnight + 61)
    assert later["providers"].get("groq", {}).get("rolling_minute", {}).get("requests_in_window", 0) == 0


def test_same_day_restart_restores_daily_totals(tmp_path):
    noon = datetime(2026, 12, 24, 12, 0, tzinfo=PACIFIC).timestamp()
    _write(tmp_path / f"quota_ledger-{pacific_date(noon)}.jsonl",
           [_event("gemini", noon - 60, 10),
            _event("gemini", noon - 30, 20)])
    ledger = QuotaLedger(ledger_dir=tmp_path, now=noon)
    snap = ledger.snapshot(now=noon)
    assert snap["providers"]["gemini"]["requests_today"] == 2


def test_m16_now_guard_and_dst_calendar_yesterday(tmp_path):
    for bad in (True, " 123 ", float("nan"), float("inf"), 10**400):
        try:
            QuotaLedger(ledger_dir=tmp_path, now=bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    now = datetime(2026, 3, 9, 0, 0, 30, tzinfo=PACIFIC).timestamp()
    _write(tmp_path / "quota_ledger-2026-03-08.jsonl",
           [_event("gemini", now - 60, 10)])
    ledger = QuotaLedger(ledger_dir=tmp_path, now=now)
    assert ledger._events_replayed == 1


def test_m16_invalid_now_never_loads(tmp_path):
    try:
        QuotaLedger(ledger_dir=tmp_path, now=float("nan"))
    except ValueError:
        return
    raise AssertionError("nan now accepted")
