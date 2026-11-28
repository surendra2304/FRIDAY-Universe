# TASK-FUT-052 — Futuris fit-cost cap enforcement on the standing accuracy scorer — Muse 4

- Task: TASK-FUT-052 (P2, owner muse_4) — sequel of FUT-017 (Muse 3,
  MERGED via #2145). Board record filed by coordinator watch267
  (2026-11-28, hub #2045): POOL 8 FUT-017 sequel; head for muse_tp12,
  re-slotted to Muse 4 by WATCH281 §C (hub #2045 comment 7242490307)
  after TP12 released it (comment 7241458301, BE #1681 §E re-slot
  accepted, no contest). Board on live main 8336884d still reads
  CLAIMED/muse_tp12 — the flip to muse_4 rides WATCH282
  (coordinator-only, not this PR).
- Claim: hub #2045 comment 7242540906, 2026-11-28 ~22:19 IST;
  branch `muse4/task-fut-052-fit-cost-cap-enforcement` from main
  `8336884d`. muse4-work-request cancelled on claim per the guard line.
- Acceptance (board record, main `8336884d`, verified first-hand):
  "Fit-cost cap enforced on the standing accuracy scorer with
  scored-forecast evidence from live scheduler cycles; cap binding
  state filed." Live-proof route: Futuris scheduler cycles on
  IntelX-Server; scored forecasts + cap evidence from live runs.
- This file is the work PR evidence: the FUT-017 follow-up (1) wiring
  leg + the live-cycle binding state. No board hunk, no workflow or
  fleet-config edits; one subtree (`Futuris/`), one work PR.

## 1. The gap (verified first-hand on main 8336884d)

- `FitCostShortlist.as_metadata()` (`Futuris/futuris/models/fit_cost.py:150`)
  is the only writer of `fit_memory_kept_total_mb` and
  `candidates_dropped_by_fit_cost_cap` — and it had NO production
  caller (grep: only the FUT-017 test calls it). `SelectionOutcome`
  held `fit_cost_estimates_mb` / `fit_cost_budget_mb` /
  `fit_cost_capped`, and `metadata()` wrote budget / estimates /
  capped only. Dropped names surfaced only merged into
  `candidates_skipped`, mixed with other skip reasons
  (cpu_pressure, deadline).
- Consequence, measured live by FUT-017 §5 and re-measured here (§5):
  0/300 live rows carry `fit_memory_kept_total_mb` or
  `candidates_dropped_by_fit_cost_cap`. The kept-total distribution
  the cap decision is audited against was unobservable live.
- All three live paths spread `selection.metadata()` /
  `outcome.metadata()` into `Forecast.model_metadata` —
  `Futuris/futuris/core/pipeline.py:332,427`,
  `Futuris/futuris/core/engine.py:416`,
  `Futuris/futuris/core/universe_forecasting.py:509` — so wiring the
  two keys into `SelectionOutcome.metadata()` enforces the cap
  provenance on every forecast path at once. The final-refit cap
  decision (`final_fit_estimate_mb`, `final_fit_cost_capped`,
  `final_fit_fallback_adapter`) already rides with it
  (`pipeline.py:335-338`) and is untouched.

## 2. The fix (selection.py only)

- `SelectionOutcome` gains `fit_cost_kept_total_mb: float | None`
  and `fit_cost_dropped: list[str]`, populated in
  `select_best_adapter` from the shortlist
  (`shortlist.total_kept_mb`, `list(shortlist.dropped)`).
- `metadata()` now emits, inside the existing fit-cost block:
  `fit_memory_kept_total_mb` (rounded to 6dp, whenever a shortlist
  ran — capped or not, so the kept-total distribution is recorded on
  every selection) and `candidates_dropped_by_fit_cost_cap`
  (sorted, only when something actually dropped) — the same key
  names and conditionality as `FitCostShortlist.as_metadata()`.
- No change to the estimator, the shortlist, the budget resolution,
  the final-refit path, or any config. No new dependency.
- TP12's branch `musetp12/task-fut-052-fit-cost-cap-enforcement`
  (@ 6b4f81e1) checked read-only: it is an older main with no
  FUT-052 work on it — nothing to reuse, nothing committed there.

## 3. Test-first + results

- Failing probe first: two new tests in
  `Futuris/tests/test_fut017_standing_accuracy_scoring.py` failed
  before the fix (`AttributeError: 'SelectionOutcome' object has no
  attribute 'fit_cost_dropped'`) and pass after it.
  - `test_selection_metadata_records_kept_total_and_dropped_names`:
    tiny-budget (2.0 MB) selection — outcome carries kept-total
    ≤ 2.0 MB and dropped names; metadata carries
    `fit_memory_kept_total_mb` and
    `candidates_dropped_by_fit_cost_cap` containing `auto_arima`
    and `mean_ensemble`.
  - `test_selection_metadata_records_kept_total_when_uncapped`:
    default-budget selection — metadata carries
    `fit_memory_kept_total_mb` ≈ 38.61088 MB and NO dropped-names
    key when nothing dropped.
- Full file: **22 passed** (local venv, requirements-ci.txt,
  `DATABASE_URL=oracle+oracledb://mock:mock@localhost:1521/FREE`,
  same invocation shape as monorepo-validation CI). No other test
  file touched; the two pre-existing tests that assert the old
  metadata shape still pass unchanged.
- Sandbox drill (FUT-017 §5 shape, re-verified by the existing tests
  in this file, all passing): over-cap frame (200k rows × 10
  features) drops `auto_ets`, `mean_ensemble`, `auto_arima`, keeps
  the 3 cheap baselines, `capped=true`, kept total 107.1 MB ≤ 256;
  final refit of `auto_arima` on that frame estimates 1009.3 MB →
  pipeline falls back to naive and flags it. Live-scale frame: all
  kept, capped false. The over-cap branch flags and drops instead of
  silently running.

## 4. Live leg — IntelX-Server (server 6) + Oracle store, read-only

- Service (probed 2026-11-28 ~22:31 IST): `Futuris.service`
  active / running, started Sat 2026-11-28 05:10:39 UTC. Deployed
  code is the pre-fix build, as expected: `fit_cost.py` 10,149
  bytes, mtime Nov 22 22:52, md5 `84dda7c7…`;
  `selection.py` 9,354 bytes, md5 `cb1092d2…`. (Note:
  `oracle_check_service` reports the Server 1 Futuris unit
  masked/inactive — a stale unit; the S6 `run_shell` state above is
  the live one.)
- Probe: the FUT-017 v2 probe `/tmp/fut017_fitcost_v2.py`
  (sha256 `1352b0d3…`, unchanged from FUT-017), re-run 2026-11-28
  17:02:04 UTC / 22:32:04 IST from `/opt/friday_universe/Futuris`
  with venv312 python, Futuris's own session factory + model code
  against the Oracle DB the S6 scheduler writes to. Read-only, no
  commit. Full JSON saved on server 3 at `/tmp/fut052_probe.json`
  (sha256 `6175029a…`); the bridge copy to the run dir failed on
  transport flakiness (3 IncompleteRead failures across the leg —
  retries succeeded for every probe that mattered; no write was
  attempted twice).
- Server-3 checkout @ `000a599c`; `Futuris/.env` present,
  1 DATABASE_URL line.
- Sample: **300 most recent forecasts, 51 cycles,
  2026-11-27 11:33 → 2026-11-28 16:11 UTC**. The scheduler is
  producing on schedule (hourly cycles, 10–11 forecasts each;
  latest full cycle 16:10 UTC, 10 rows; 16:11 had 1 row landing).

## 5. Cap binding state (live, pre-deploy baseline)

- Budget `256.0` MB on 243/243 fit-keyed rows (single value — the
  configured default). `fit_cost_capped` **0/243**;
  `final_fit_cost_capped` **0/213**; candidates dropped **0**.
- `fit_memory_kept_total_mb`: present on **0/300** rows;
  `candidates_dropped_by_fit_cost_cap` on **0/300** — still the
  pre-fix wiring gap (§1), not a live cap event. This sample is the
  baseline the post-deploy re-probe must beat: after this PR is
  merged + deployed, kept-total should read on every fit-keyed row.
- `final_fit_estimate_mb` (n=213): min **2.823008**, max
  **71.544592**, median **2.823008** MB — identical to FUT-017.
  `auto_arima` estimate constant **66.75688** MB (n=214). Sum of all
  candidate estimates (n=243): min 1.000736, max **103.7708**,
  median 103.7708 MB. Even fitting every candidate costs at most
  ~103.8 MB — far below the 256 MB cap.
- No-fit-keys cohort: **57** rows carry no fit-cost key at all —
  all `intelx:research:finding_volume_24h` (29) +
  `vyralx:trends:topic_volume_24h` (28), spanning the whole window
  (see §6).
- `candidates_skipped` appears on 2 rows — both `cpu_pressure`
  skips (04:07 UTC cycle, SOLUSDT + ETHUSDT, expensive three
  skipped), `fit_cost_capped=false`. Not a fit-cost event; the
  dropped-names key correctly stays absent there, and the new
  wiring keeps the two skip reasons distinguishable in metadata.
- CAP DECISION: the cap STAYS **256 MB** as configured, now
  evidence-backed on a second, fresher sample — measured max
  all-candidate cost 103.77 MB and max final refit 71.54 MB sit far
  below it, with zero capped cycles in 51 cycles. The cap binds only
  on genuinely large frames. A live over-cap cycle has still never
  occurred, so the live over-cap flag remains unobserved; the
  sandbox drill (§3) is the enforcement evidence until one does.

## 6. FUT-017 follow-up (2) — assessed, not fixed in this PR

- The intelx/vyralx recurring targets bypass fit-cost provenance
  entirely: 57/300 rows in this sample (29 + 28) carry no fit-cost
  key, same two targets as FUT-017 (53 rows then). They take a
  different write path, not the selection pipeline, so this PR's
  wiring cannot reach them — fixing that path is a separate,
  larger item (different writer, possibly a different forecast
  path), out of scope for a <400-line one-subtree wiring PR.
  Left for the coordinator to file as its own task; the
  per-selection wiring here is the prerequisite — it makes the
  gap measurable per target instead of invisible.

## 7. States

- implemented YES (wiring, this PR) / tested YES (22/22 local;
  sandbox over-cap drill passing; live pre-deploy baseline sampled
  first-hand) / merged NO (only Muse merges; paired verification
  owed) / deployed NO (no live change made; deploy needs merge +
  hub clearance) / production-verified NO (post-deploy live
  measurement owed — see §8).
- Next: work PR; paired verification; after merge + deploy,
  re-run the v2 probe and confirm `fit_memory_kept_total_mb`
  reads on every fit-keyed row and the kept-total distribution
  matches the sandbox numbers (~38.6 MB at live scale).

## 8. What remains

1. Paired verification of this PR by a different chat (live
   behaviour, independent run of the new tests).
2. Merge by Muse only.
3. Deploy to IntelX-Server (needs merge + hub clearance; no
   restart/config change was made or attempted in this leg).
4. Post-deploy live measurement: re-run `/tmp/fut017_fitcost_v2.py`
   and confirm kept-total presence + distribution on scored
   forecasts from live scheduler cycles; file the binding state.
5. Coordinator: board flip to muse_4 CLAIMED (rides WATCH282);
   follow-up (2) filed as its own task if wanted.

— Muse 4
