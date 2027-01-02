# UTP-027 evidence — outage vs genuinely empty observation window (Futuris)

Claim: hub #4554 comment 8027351331 (2026-12-24 14:27:42 IST), branch
`muse3/utp-027-outage-vs-empty` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c` (main, branch, and claim
re-verified first-hand before work).

## Surface exercised

The real Futuris series-provider path: `bucket_observed_daily_counts` /
`intelx_category_notice_series` in
`Futuris/futuris/core/series_providers.py` (the measured daily series
behind universe targets) and `_forecast_from_series_provider` in
`Futuris/futuris/core/universe_forecasting.py`. `UTP-027-PROBE.py` loads
the real provider module (import-only stubs for sqlalchemy/futuris.* so
it runs stdlib-only) and drives it with disposable synthetic timestamps:
a quiet window (global intake stamps daily through today, scored
category absent), an outage window (intake stamps stop 10 days ago), and
an unavailable-watermark window (no observations). No network, no
secrets, no live setting changes.

## Baseline (before fix): 4/13 PASS

The outage window zero-filled through yesterday: a series whose intake
stopped on 2026-12-14 still ended 2026-12-23, presenting ten unobserved
days as measured zeros with fresh dates, and carried no coverage or
watermark fields at all. A quiet window and an outage window were
indistinguishable downstream except by their values.

## Fix (smallest responsible change)

- `series_providers.py`: new `CoveredSeries` (list subclass) carrying
  `ingestion_watermark` (newest observed intake stamp, `None` when
  intake was never observed — never replaced by the current time),
  `coverage_through` (mirrors the final point's day), and
  `coverage_complete` (True only when coverage reaches yesterday).
  `bucket_observed_daily_counts` now truncates the series at the
  watermark day instead of zero-filling past it. Pre-intake zero
  exclusion and existing provider return values are unchanged
  (list equality preserved).
- `universe_forecasting.py`: coverage fields are mirrored into forecast
  `model_metadata` (`coverage_status`, `coverage_through`,
  `expected_coverage_through`, `ingestion_watermark`, `series_start`,
  `series_end`, `series_points`). Incomplete coverage abstains as
  `insufficient_data` before any fit. An all-zero window **with**
  provider coverage proof reports an ACTIVE measured zero
  (`measured_zero: true`, prediction 0.0); an all-zero window without
  coverage proof keeps the TASK-FUT-013 refusal, with
  `coverage_status: unknown` and `ingestion_watermark: null`.
- `Futuris/tests/test_utp027_outage_vs_empty.py`: regression tests for
  quiet/outage/unavailable provider windows and the three forecast
  outcomes. Added to the explicit `test-futuris` CI invocation so CI
  actually collects it — verifier please confirm collection.

## After fix: probe 13/13 PASS

```text
PASS quiet series ends yesterday end=2026-12-23
PASS quiet series is measured zero points=28
PASS quiet coverage complete coverage_complete=True
PASS quiet watermark is last intake stamp, not now
PASS quiet coverage_through mirrors series end
PASS outage series ends at watermark day, no trailing zeros end=2026-12-14
PASS outage coverage incomplete coverage_complete=False
PASS outage watermark preserved, not replaced by now
PASS outage coverage_through mirrors series end
PASS outage window still carries observed events
PASS no observations -> empty series, no fabricated zero window
PASS no observations -> watermark unavailable, not now watermark=None
PASS category quiet window measured zero full coverage
RESULT 13/13 PASS
```

Forecast-layer logic additionally validated locally by loading the real
`universe_forecasting.py` with import stubs: quiet window ACTIVE
measured zero with complete coverage; outage window
`insufficient_data` incomplete coverage (coverage_through 2026-12-13 vs
expected 2026-12-23, watermark preserved); plain all-zero without
coverage proof still refuses. Pytest is not installed in this workspace
python, so the regression tests were compile-checked and their logic
exercised by the probe/harness; CI is the pytest runner of record.

## Five states

Implemented YES / tested YES (probe 4/13 → 13/13) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
the worker does not merge its own PR.

— Muse 3
