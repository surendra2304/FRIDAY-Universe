"""UTP-156: rolling provider usage across a midnight restart."""

import json
from datetime import datetime, timedelta

from app.providers.quota_ledger import PACIFIC, QuotaLedger, pacific_date


def _write(path, events):
    path.write_text("\n".join(json.dumps(e) for e in events) + "\n",
                    encoding="utf-8")


def _event(provider, ts, total_tokens=None):
    try:
        day = pacific_date(ts)
    except (ValueError, OverflowError, OSError):
        day = "2026-12-23"
    return {"provider": provider, "model": "m1", "outcome": "success",
            "ts": ts, "date": day,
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


def _midnight():
    return datetime(2026, 12, 24, 0, 0, tzinfo=PACIFIC).timestamp()


def _ledger(tmp_path, events, now=None, file_ts=None):
    now = _midnight() + 5 if now is None else now
    file_ts = _midnight() - 30 if file_ts is None else file_ts
    _write(tmp_path / f"quota_ledger-{pacific_date(file_ts)}.jsonl", events)
    return QuotaLedger(ledger_dir=tmp_path, now=now)


def test_replay_huge_ts_and_tokens_do_not_crash(tmp_path):
    mid = _midnight()
    ledger = _ledger(tmp_path, [
        _event("groq", 10**400, 100),
        _event("groq", mid - 30, 10**400),
        _event("groq", mid - 20, 50),
    ])
    snap = ledger.snapshot(now=mid + 5)
    assert ledger._events_replayed == 1
    assert snap["providers"]["groq"]["rolling_minute"]["measured_tokens"] == 50


def test_replay_is_type_exact_no_coercion(tmp_path):
    mid = _midnight()
    bad = [
        _event("groq", str(mid - 30), 100),
        _event("groq", True, 100),
        _event("groq", float("nan"), 100),
        _event("groq", mid - 30, True),
        _event("groq", mid - 30, "100"),
        _event("groq", mid - 30, -5),
    ]
    ledger = _ledger(tmp_path, bad)
    assert ledger._events_replayed == 0
    assert ledger.snapshot(now=mid + 5)["providers"] == {}


def test_replay_provider_must_be_canonical(tmp_path):
    mid = _midnight()
    for i, provider in enumerate([123, "", " groq ", "GROQ", "\ud800groq", "groq\nx"]):
        sub = tmp_path / str(i)
        sub.mkdir()
        ledger = _ledger(sub, [_event(provider, mid - 30, 100)])
        assert ledger._events_replayed == 0, provider
        assert ledger.snapshot(now=mid + 5)["providers"] == {}


def test_file_date_and_ts_must_agree(tmp_path):
    mid = _midnight()
    # Future event sitting in yesterday's file is not today's usage.
    future = _event("gemini", mid + 3600, 10)
    ledger = _ledger(tmp_path, [future], file_ts=mid - 30)
    assert ledger._events_replayed == 0
    assert "gemini" not in ledger.snapshot(now=mid + 5)["providers"]
    # Yesterday-ts event carrying today's date field, in today's file.
    sub = tmp_path / "b"
    sub.mkdir()
    stale = _event("gemini", mid - 3600, 10)
    stale["date"] = pacific_date(mid)
    ledger = _ledger(sub, [stale], file_ts=mid)
    assert ledger._events_replayed == 0
    assert "gemini" not in ledger.snapshot(now=mid + 5)["providers"]


def test_duplicate_lines_replay_once(tmp_path):
    mid = _midnight()
    event = _event("groq", mid - 30, 100)
    ledger = _ledger(tmp_path, [event, dict(event), dict(event)])
    snap = ledger.snapshot(now=mid + 5)
    assert ledger._events_replayed == 1
    assert snap["providers"]["groq"]["rolling_minute"]["requests_in_window"] == 1
    assert snap["providers"]["groq"]["rolling_minute"]["measured_tokens"] == 100


def test_recorded_events_have_distinct_ids_and_replay(tmp_path):
    mid = _midnight()
    ledger = QuotaLedger(ledger_dir=tmp_path, now=mid)
    for _ in range(2):
        ledger.record(provider="Groq", model="m1", total_tokens=100, ts=mid - 30)
    restarted = QuotaLedger(ledger_dir=tmp_path, now=mid + 5)
    snap = restarted.snapshot(now=mid + 5)
    # Two real attempts, distinct event_ids: both count after restart.
    assert restarted._events_replayed == 2
    assert snap["providers"]["groq"]["rolling_minute"]["measured_tokens"] == 200


def test_extreme_now_is_value_error_not_overflow(tmp_path):
    mid = _midnight()
    for bad in (1e308, -1e308, True, "123", float("nan"), float("inf"), 10**400):
        try:
            QuotaLedger(ledger_dir=tmp_path, now=bad)
            raise AssertionError(bad)
        except ValueError:
            pass
        ledger = QuotaLedger(ledger_dir=tmp_path, now=mid)
        try:
            ledger.snapshot(now=bad)
            raise AssertionError(bad)
        except ValueError:
            pass


def test_record_never_poisons_ledger(tmp_path):
    mid = _midnight()
    ledger = QuotaLedger(ledger_dir=tmp_path, now=mid)
    ledger.record(provider="groq", model="\ud800m", total_tokens=10**400, ts=mid - 10)
    ledger.record(provider="groq", model="m1", total_tokens=True, ts=mid - 5)
    ledger.record(provider="groq", model="m1", total_tokens=10, ts=1e308)
    snap = ledger.snapshot(now=mid + 5)
    rolling = snap["providers"]["groq"]["rolling_minute"]
    assert rolling["requests_in_window"] == 2
    assert rolling["measured_tokens"] == 0
    restarted = QuotaLedger(ledger_dir=tmp_path, now=mid + 5)
    assert restarted._events_replayed == 2


def test_muse11_credential_provider_not_replayed(tmp_path):
    noon = datetime(2026, 12, 24, 12, 0, tzinfo=PACIFIC).timestamp()
    for bad in ("akia123", "aiza123", "sk-ab1"):
        _write(tmp_path / f"quota_ledger-{pacific_date(noon)}.jsonl", [_event(bad, noon - 60, 10)])
        snap = QuotaLedger(ledger_dir=tmp_path, now=noon).snapshot(now=noon)
        assert bad not in str(snap)

def test_x15_residual_provider_model_screen(tmp_path):
    from app.providers.quota_ledger import QuotaLedger
    led = QuotaLedger(ledger_dir=tmp_path)
    for bad in ("secretary-1","token-1","password-1","api-key-1","my-secret-x","x-token","s3cr3t-1","t0ken-1","passphrase-1","a"*45):
        led.record(provider=bad, model="gemini-2.0-flash", api_key=None)
    led.record(provider="gemini", model="secret-token-model", api_key=None)
    led.record(provider="gemini", model="gemini-2.0-flash", api_key=None)
    snap = str(led.snapshot())
    for bad in ("secretary-1","token-1","password-1","api-key-1","secret-token-model"):
        assert bad not in snap
    assert "gemini-2.0-flash" in snap
