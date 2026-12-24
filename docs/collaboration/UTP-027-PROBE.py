#!/usr/bin/env python3
"""UTP-027 probe: outage vs genuinely empty observation window (Futuris).

Loads the real ``Futuris/futuris/core/series_providers.py`` from this repo
(import-only stubs for sqlalchemy / futuris.* so it runs with stdlib only)
and drives ``bucket_observed_daily_counts`` + ``intelx_category_notice_series``
with disposable synthetic timestamps:

* quiet window: global IntelX intake stamps every day through today, the
  scored category never appears -> measured zero, full coverage;
* outage window: intake stamps stop 10 days ago -> the series must end at
  the ingestion watermark, never zero-fill the outage as measured zeros;
* unavailable watermark: no observations at all -> empty series, and no
  timestamp is fabricated.

Usage: UTP-027-PROBE.py [path-to-series_providers.py]
"""

from __future__ import annotations

import asyncio
import importlib.util
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

UTC = timezone.utc
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)
YESTERDAY = (NOW - timedelta(days=1)).date()


def _stub(name: str, **attrs) -> types.ModuleType:
    mod = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(mod, key, value)
    sys.modules[name] = mod
    return mod


def load_provider(path: Path):
    _stub("sqlalchemy", select=lambda *a, **k: None)
    _stub("sqlalchemy.ext")
    _stub("sqlalchemy.ext.asyncio", AsyncSession=object)
    _stub("futuris")
    _stub("futuris.connectors")
    _stub("futuris.connectors.base", Observation=object)
    _stub("futuris.core")
    _stub("futuris.core.intelx_categories", INTELX_NEWS_CATEGORIES=[])
    _stub("futuris.storage")
    _stub(
        "futuris.storage.models",
        ForecastModel=types.SimpleNamespace(created_at=None),
        IntelXNoticeModel=types.SimpleNamespace(
            received_at=None, payload=None, event_id=None
        ),
    )
    spec = importlib.util.spec_from_file_location("series_providers_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeResult:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class _FakeSession:
    def __init__(self, rows):
        self._rows = rows

    async def execute(self, _stmt):
        return _FakeResult(self._rows)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    default = repo_root / "Futuris" / "futuris" / "core" / "series_providers.py"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    sp = load_provider(path)
    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, bool(ok), detail))
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())

    # --- Quiet window: intake alive daily, category absent -----------------
    global_stamps = [NOW - timedelta(days=i, hours=3) for i in range(0, 40)]
    quiet = sp.bucket_observed_daily_counts(
        [], days=28, now=NOW, observed_since=global_stamps
    )
    check("quiet series ends yesterday", bool(quiet) and quiet[-1][0] == YESTERDAY,
          f"end={quiet[-1][0] if quiet else None}")
    check("quiet series is measured zero", bool(quiet) and all(v == 0.0 for _, v in quiet),
          f"points={len(quiet)}")
    check("quiet coverage complete",
          getattr(quiet, "coverage_complete", None) is True,
          f"coverage_complete={getattr(quiet, 'coverage_complete', None)}")
    check("quiet watermark is last intake stamp, not now",
          getattr(quiet, "ingestion_watermark", None) == max(global_stamps),
          f"watermark={getattr(quiet, 'ingestion_watermark', None)}")
    check("quiet coverage_through mirrors series end",
          getattr(quiet, "coverage_through", None) == (quiet[-1][0] if quiet else None))

    # --- Outage window: intake stops 10 days ago ---------------------------
    outage_stamps = [NOW - timedelta(days=10 + i, hours=3) for i in range(0, 30)]
    category_stamps = outage_stamps[::3]
    outage = sp.bucket_observed_daily_counts(
        category_stamps, days=28, now=NOW, observed_since=outage_stamps
    )
    watermark_day = max(outage_stamps).date()
    check("outage series ends at watermark day, no trailing zeros",
          bool(outage) and outage[-1][0] == watermark_day,
          f"end={outage[-1][0] if outage else None} watermark_day={watermark_day}")
    check("outage coverage incomplete",
          getattr(outage, "coverage_complete", None) is False,
          f"coverage_complete={getattr(outage, 'coverage_complete', None)}")
    check("outage watermark preserved, not replaced by now",
          getattr(outage, "ingestion_watermark", None) == max(outage_stamps),
          f"watermark={getattr(outage, 'ingestion_watermark', None)}")
    check("outage coverage_through mirrors series end",
          getattr(outage, "coverage_through", None) == (outage[-1][0] if outage else None))
    check("outage window still carries observed events",
          any(v > 0 for _, v in outage))

    # --- Unavailable watermark ---------------------------------------------
    empty = sp.bucket_observed_daily_counts([], days=28, now=NOW, observed_since=[])
    check("no observations -> empty series, no fabricated zero window", empty == [])
    check("no observations -> watermark unavailable, not now",
          getattr(empty, "ingestion_watermark", "missing") is None,
          f"watermark={getattr(empty, 'ingestion_watermark', 'missing')}")

    # --- Category provider end-to-end (fake session) ------------------------
    rows = [
        (NOW - timedelta(days=i, hours=2),
         {"relevance": {"category": "world_events"}})
        for i in range(0, 40)
    ]
    series = asyncio.run(
        sp.intelx_category_notice_series(
            _FakeSession(rows), category="crypto_trading", days=28, now=NOW
        )
    )
    check("category quiet window measured zero full coverage",
          bool(series) and series[-1][0] == YESTERDAY
          and all(v == 0.0 for _, v in series)
          and getattr(series, "coverage_complete", None) is True,
          f"end={series[-1][0] if series else None} points={len(series)}")

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"RESULT {passed}/{len(results)} PASS")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
