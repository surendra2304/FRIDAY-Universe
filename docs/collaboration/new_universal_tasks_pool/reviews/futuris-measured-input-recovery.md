# Futuris recovery: prove measured inputs before changing readiness

Checked 2026-12-13 14:35 UTC; source review pinned to main `fcf5e153deb2ed539bb50edab8a71469de233ef5`. No deployment, scheduler run, configuration change, or provider credentials accessed.

- **Live receipt:** the public Futuris health check returned HTTP 503, `SYNTHETIC_SOURCE_DISABLED`. Fresh database/schema inspection found 13 of 13 required tables and the local model fit passed. This is an unresolved input-capability failure, not evidence of a storage outage.
- **Muse evidence:** [#4390](https://github.com/surendra2304/FRIDAY-Universe/pull/4390) recorded three 17-row scheduler batches on Dec 11, with one live-labeled fleet row and 16 synthetic rows per batch; the eligible scoring sweep had zero rows. That is a useful scheduler and data-quality diagnostic, not proof of 17 measured forecasts or a completed forecast-to-score workflow.
- **Why switching configuration is not a fix:** `Futuris/futuris/api/app.py` reports `LIVE_INPUTS_UNVERIFIED` for a configured non-synthetic general source even when the local model fit passes. `connectors/factory.py` selects Nexus or VyralX; `connectors/nexus.py` expects GET `/api/v1/telemetry`, and `connectors/vyralx.py` expects GET `/v1/trends/telemetry`. This checkout did not establish a matching provider deployment or a successful authorized read for either contract. Treat the checked-in clients as expectations, not evidence of a working provider. The independent market/FRED router does not establish general telemetry readiness.

## Smallest defensible recovery

1. Qualify **one named target** against the actual provider used by its scheduler: record the deployed revision, exact source and series, units, timestamped finite measurements within the agreed lookback, and whether enough distinct samples exist for that target. Capture sanitized counts and time bounds, not raw secrets.
2. In staging, prove two scheduled cycles fetch that series, persist it, and yield a non-synthetic forecast with source and revision evidence. Verify source timeout, empty or stale history, wrong series, and synthetic fallback do not report ready or produce a measured forecast. Keep the production synthetic-source block.
3. Wire target-level readiness to a bounded, freshness-checked receipt from that scheduler path. Do not make an outbound fetch on every health call or infer readiness from a successful model fit. Other targets remain unavailable or unverified until independently qualified.
4. After reviewed rollout, obtain a normal owner-path forecast and, when its horizon matures, a same-series observed outcome and scoring receipt. Until then, do not mark it complete or count it as fleet-wide recovery.

[Last fleet live validation](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/49067452084) failed on Futuris. No new end-to-end acceptance is claimed here.
