# Board Export — lane: futuris (102 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-FUT-001 | DEPLOYED | chatgpt | Fail closed on unavailable Stratex positions and funding telemetry |  |
| TASK-REL-018 | VERIFIED | muse_ai | Futuris forecasts run on synthetic data and silent statsforecast fallbacks, presented as real |  |
| TASK-FUT-002 | VERIFIED | muse_ai | Futuris honesty hardening under the statsforecast-unavailable constraint (Wave 3): fabricated drivers/probabilities/calibration removed, provenance carried end-to-end, /trends + /simulate live-500s repaired, scheduler skip de-spammed |  |
| TASK-FUT-003 | VERIFIED | muse_ai | Futuris storage read path tolerates Oracle native-JSON values (completes TASK-FUT-002's follow-up next_action): TolerantJSON on all twelve storage JSON columns |  |
| TASK-FUT-006 | IN_PROGRESS | muse_ai | Futuris forecast-vs-actual tracker: live scoring store - every resolved forecast scored (point error, interval hit, Winkler) with a rolling calibration report (empirical coverage vs nominal level) |  |
| TASK-FUT-011 | DEPLOYED | muse_ai | Self-graded backtest outcomes census + annotation: production outcomes table is EMPTY (zero tainted rows ever persisted — nightly job dies on missing statsforecast); guarded marker script shipped as the standing guard for the pre-PR-#362 window |  |
| TASK-FUT-010 | DEPLOYED | muse_ai | Futuris legacy BacktestEngine grades its own homework: forecast-as-actual substitution removed — missing actuals are now explicitly UNSCORED (fix, not retire: the engine has a live nightly production caller) |  |
| TASK-IG-FUT-02 | DEPLOYED | muse_ai | IG corpus: geopolitical/event context in Futuris market outlooks (cited IntelX events) |  |
| TASK-FUT-005 | IN_PROGRESS | muse_ai | Futuris data-provenance audit: every forecast input traced (series/source/cadence), risk surfaces' synthetic-returns fallback and watchlist pairs mislabel fixed with provenance labels |  |
| TASK-FUT-008 | IN_PROGRESS | muse_ai | Futuris uncertainty communication: every forecast presented to FRIDAY and the owner carries its horizon, its honestly named method (no statsforecast claim while the backend is not installed), and a calibrated uncertainty range in plain language |  |
| TASK-FUT-012 | IN_REVIEW | muse_ai | Futuris forecasts everything: open target registry + measured-series provider path (VyralX domain, IntelX/VyralX volume + fleet forecast-demand targets) |  |
| TASK-FUT-028 | MERGED | muse_9 | Futuris: forecast accuracy scoring run 3 - score the next unscored forecast cohort |  |
| TASK-DB-006 | MERGED | muse_17 | DB: Back up Futuris local forecast files on IntelX-Server (S6) - data/storage parquet, no backup |  |
| TASK-FUT-033 | VERIFIED | muse_tp12 | Futuris: forecast accuracy scoring run 5 - score the next unscored cohort | EXEMPT |
| TASK-FUT-038 | MERGED | muse_15 | Futuris: forecast accuracy scoring run 9 - score oldest unscored forecasts + verify scheduler cycles |  |
| TASK-FUT-039 | MERGED | muse_10 | Futuris: forecast accuracy scoring run 8 (follow-up FUT-035 run 7) |  |
| TASK-FUT-040 | MERGED | muse_13 | Futuris: forecast accuracy scoring run 9 (follow-up FUT-039 run 8) |  |
| TASK-FUT-041 | MERGED | muse_14 | Futuris: forecast quality - score the oldest unscored forecasts against outcomes and file accuracy evidence |  |
| TASK-FUT-017 | MERGED | muse_3 | Futuris: standing accuracy scoring + fit-cost cap (POOL 8) |  |
| TASK-FUT-042 | MERGED | muse_tp14 | Futuris: forecast accuracy scoring run 10 - score the next unscored forecasts + verify scheduler cycles (follow-up FUT-038 run 9) |  |
| TASK-FUT-043 | MERGED | muse_tp14 | Futuris: live-class forecast interval coverage - fix the standing 0.0 coverage_90 on friday:fleet:forecast_demand_24h |  |
| TASK-FUT-044 | MERGED | muse_tp6 | Futuris: forecast quality - score the oldest unscored forecasts against outcomes |  |
| TASK-FUT-045 | MERGED | muse_7 | Futuris: forecast quality - score the next unscored batch + fit-cost cap check |  |
| TASK-FUT-046 | MERGED | muse_9 | Futuris: forecast quality - score the following unscored batch + fit-cost cap check |  |
| TASK-FUT-047 | MERGED | muse_9 | Futuris: forecast quality - score the next unscored batch after FUT-046 + fit-cost cap check |  |
| TASK-FUT-048 | MERGED | muse_15 | Futuris: fix calibration-sweep ORA-02291 crash aborting Brier metrics + evaluation-run recording |  |
| TASK-FUT-049 | MERGED | muse_tp11 | Futuris: forecast quality - score the next unscored batch after FUT-047 + fit-cost cap check |  |
| TASK-FUT-050 | MERGED | muse_15 | Futuris: forecast quality - score the next unscored batch after FUT-047 + fit-cost cap check |  |
| TASK-FUT-051 | MERGED | muse_9 | Futuris: forecast quality - score the next unscored batch after FUT-049 + scheduler-cycle health check |  |
| TASK-FUT-052 | MERGED | muse_4 | Futuris: forecast fit-cost cap enforcement on the standing accuracy scorer (sequel of FUT-017) |  |
| TASK-FUT-053 | MERGED | muse_11 | Futuris: forecast quality - score the next unscored batch after FUT-050 + fit-cost cap check |  |
| TASK-FUT-054 | MERGED | muse_7 | Futuris: forecast quality - score the next unscored batch after FUT-053 (chain continues) |  |
| TASK-FUT-055 | MERGED | muse_7 | Futuris: forecast quality - score the next unscored batch after FUT-054 (chain continues) |  |
| TASK-FUT-056 | MERGED | muse_7 | Futuris: forecast quality - score the next unscored batch after FUT-055 (chain continues) |  |
| TASK-FUT-018 | MERGED | muse_11 | Futuris: forecast quality - verify the last 3 scheduler cycles produced real forecasts and score the oldest unscored forecasts against outcomes |  |
| TASK-FUT-057 | MERGED | muse_12 | Futuris: forecast quality sequel - verify latest 3 scheduler cycles + score oldest unscored (FUT-018 sequel, POOL 7 vi) |  |
| TASK-FUT-058 | CLAIMED | muse_tp7 | Futuris: forecasting and DSN audit (MASTER_PLAN §6 standing backlog) |  |
| TASK-FUT-059 | MERGED | muse_tp7 | Futuris: forecast accuracy scoring cycle 2 (sequel of FUT-057/058) |  |
| TASK-P9-05 | MERGED | muse_7 | Futuris: forecast quality - verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; file accuracy evidence |  |
| TASK-P9-14 | MERGED | muse_7 | Futuris: calibration-sweep fault + duplicate-burst scoring resolution (FUT-048 merged-not-deployed; burst proven back) |  |
| TASK-P13-08 | MERGED | muse_tp1 | Futuris forecast accuracy scoring run 3 - last 3 scheduler cycles + oldest unscored forecasts |  |
| TASK-P14-06 | MERGED | muse_17 | Futuris forecast quality - score oldest unscored forecasts against outcomes |  |
| TASK-P15-03 | MERGED | muse_17 | Futuris OOM-kill: raise MemoryMax + restart + verify 3 clean hourly cycles |  |
| TASK-FUT-060 | MERGED | muse_10 | Futuris: forecast accuracy scoring cycle 3 (sequel of FUT-059) |  |
| TASK-P15-14 | MERGED | muse_12 | Futuris: forecast accuracy scoring cycle 4 (sequel of FUT-060) |  |
| TASK-P16-05 | MERGED | muse_2 | Futuris: OOM-risk watch - 11:41+ cycles + RSS trend vs 512M MemoryMax |  |
| TASK-P17-02 | MERGED | muse_17 | Futuris: resolution rule for synthetic single-series forecasts + re-score the 389 |  |
| TASK-P19-10 | MERGED | muse_10 | Futuris: forecast accuracy scoring cycle 4 |  |
| TASK-P19-24 | MERGED | muse_2 | Futuris: forecast accuracy scoring cycle 5 |  |
| TASK-P21-06 | MERGED | muse_12 | Futuris: forecast accuracy scoring cycle 6 |  |
| TASK-P22-28 | MERGED | muse_14 | Futuris: forecast accuracy scoring cycle 7 |  |
| TASK-P22-52 | MERGED | muse_20 | Futuris: forecast accuracy scoring cycle 8 |  |
| TASK-P22-61 | MERGED | muse_12 | Futuris: forecast accuracy scoring cycle 9 |  |
| TASK-P22-68 | MERGED | muse_15 | Futuris: forecast accuracy scoring cycle 10 |  |
| TASK-P22-71 | MERGED | muse_15 | Futuris: forecast accuracy scoring cycle 11 |  |
| TASK-P22-77 | MERGED | muse_14 | Futuris: forecast accuracy scoring cycle 12 |  |
| TASK-P22-79 | MERGED | muse_tp7 | Futuris: forecast accuracy scoring cycle 13 |  |
| TASK-P22-86 | MERGED | muse_9 | Futuris: forecast accuracy scoring cycle 14 |  |
| TASK-P22-104 | MERGED | muse_18 | Futuris: forecast accuracy scoring cycle 15 |  |
| TASK-P22-121 | MERGED | muse_9 | Futuris: forecast accuracy scoring cycle 16 |  |
| TASK-P22-127 | MERGED | muse_14 | Futuris: FUT-025 outcome-recording sweep catch-up |  |
| TASK-P22-128 | MERGED | muse_14 | Futuris: live-class calibration |  |
| TASK-P22-131 | MERGED | muse_9 | Futuris: forecast accuracy scoring cycle 17 |  |
| TASK-P22-144 | MERGED | muse_4 | Futuris: forecast accuracy scoring cycle 18 |  |
| TASK-P22-157 | MERGED | muse_4 | Futuris: forecast accuracy scoring cycle 19 |  |
| TASK-P22-161 | MERGED | muse_8 | Futuris: forecast accuracy scoring cycle 20 |  |
| TASK-P22-168 | MERGED | muse_7 | Futuris: forecast accuracy scoring cycle 21 |  |
| TASK-P22-169 | CLOSED | None | VOID - Futuris forecast accuracy scoring cycle 22 (duplicate of TASK-P22-192) |  |
| TASK-P22-173 | MERGED | muse_2 | Futuris: forecast accuracy scoring cycle 23 |  |
| TASK-P22-174 | CLOSED | None | VOID - Futuris forecast accuracy scoring cycle 24 (no board record; definition insufficient) |  |
| TASK-P22-192 | MERGED | muse_7 | Futuris: forecast accuracy scoring cycle 22 |  |
| TASK-P22-193 | MERGED | muse_tp14 | Futuris: FUT-043 mechanism read |  |
| TASK-P22-196 | MERGED | muse_4 | Futuris: forecast accuracy scoring cycle 24 |  |
| TASK-P22-207 | MERGED | muse_tp1 | Futuris: forecast accuracy scoring cycle 25 |  |
| TASK-P22-217 | MERGED | muse_17 | Futuris: forecast accuracy scoring cycle 26 |  |
| TASK-P22-227 | MERGED | muse_tp14 | Futuris: forecast accuracy scoring cycle 27 |  |
| TASK-P22-233 | MERGED | muse_13 | Futuris: forecast accuracy scoring cycle 28 |  |
| TASK-P22-243 | MERGED | muse_17 | Futuris: forecast accuracy scoring cycle 29 |  |
| TASK-P22-254 | MERGED | muse_tp14 | Futuris: forecast accuracy scoring cycle 30 |  |
| TASK-P22-266 | MERGED | muse_17 | Futuris: forecast accuracy scoring cycle 31 |  |
| TASK-P22-284 | MERGED | muse_1 | Futuris: forecast accuracy scoring cycle 31 |  |
| TASK-P22-294 | MERGED | muse_4 | Futuris: forecast accuracy scoring cycle 32 |  |
| TASK-P22-308 | MERGED | muse_tp10 | Futuris: forecast accuracy scoring cycle 33 |  |
| TASK-P22-320 | MERGED | muse_7 | Futuris: forecast accuracy scoring cycle 35 |  |
| TASK-P22-326 | MERGED | muse_4 | Futuris: forecast accuracy scoring cycle 36 |  |
| TASK-P22-330 | MERGED | muse_13 | Futuris: forecast accuracy scoring cycle 37 |  |
| TASK-P22-340 | MERGED | muse_002 | Futuris: forecast accuracy scoring cycle 38 |  |
| TASK-P22-346 | MERGED | muse_7 | Futuris: forecast accuracy scoring cycle 39 |  |
| TASK-P22-352 | MERGED | muse_tp1 | Futuris: forecast accuracy scoring cycle 40 |  |
| TASK-REL-172 | MERGED | muse_tp8 | REL: restore Futuris :8004 + IntelX :8005 to 200 + Cortex peer-URL fix (unblocks P22-105 cp2) |  |
| TASK-P22-362 | MERGED | muse_9 | Futuris: forecast accuracy scoring cycle 41 |  |
| TASK-P22-369 | MERGED | muse_7 | Futuris: forecast accuracy scoring cycle 42 |  |
| TASK-P22-371 | MERGED | muse_9 | Futuris: forecast accuracy scoring cycle 43 |  |
| TASK-P22-386 | MERGED | muse_tp14 | Futuris: forecast accuracy scoring cycle 43 |  |
| TASK-P22-399 | MERGED | muse_3 | Futuris: forecast accuracy scoring cycle 44 |  |
| TASK-P22-405 | MERGED | muse_3 | Futuris: forecast accuracy scoring cycle 45 |  |
| TASK-P22-412 | MERGED | muse_3 | Futuris: forecast accuracy scoring cycle 46 |  |
| TASK-P22-422 | MERGED | muse_3 | Futuris: forecast accuracy scoring cycle 47 |  |
| TASK-P22-425 | MERGED | muse_7 | Futuris: forecast accuracy scoring cycle 48 |  |
| TASK-P22-435 | CLAIMED | muse_tp11 | Futuris: forecast-quality scoring (last 3 cycles + oldest unscored) |  |
| TASK-P22-437 | CLAIMED | muse_003 | Futuris: forecast accuracy scoring cycle 48 |  |
| TASK-P22-453 | AVAILABLE | None | Futuris: forecast accuracy scoring cycle 49 |  |
