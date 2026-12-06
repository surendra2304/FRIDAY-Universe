# Batch 1c §8.2 — Programme decisions on the six NOT-FOUND pin groups (coordinator decision)

Filed 2026-12-05 ~15:45 IST by the coordinator-continuity run.
Source of record: `hidden_files/coordinator-continuity-20261205-1137/BATCH1C_PIN_RECOVERY_CODEREADS_RESULT.md`
(sha256 `81296e4782161f7debb5afe20c16d4c7f4e84ccbe9d7dca46b3ad69037c34d4e`, 22,438 bytes;
bridge run_shell, read-only, 15 calls, servers 6 + 5, all isError=false, 2026-12-05 ~11:38–11:57 IST).
Prior recommendation adopted: the ~11:57 IST run's recommendation to file the six NOT-FOUND pins as
BLOCKED_SOURCE design gaps. This record is the decision itself — the coordinator-decidable part of
§8.2. Nothing in this record invents a pin value.

## DECISION

All six NOT-FOUND pin groups are filed as **BLOCKED_SOURCE design gaps**.
Disposition, per group:

- The gap is in the DESIGN, not in the search. Each pin was exhaustively searched in the deployed
  code and the negative evidence is on file in the code-reads record (search terms, rejected
  candidates, exact locations checked). The code simply does not define the thing.
- The pin can close only by a design change (new code, or a design decision naming the value) —
  never by another search of the same code. Do NOT re-run the discovery or the code reads.
  A re-read is owed only if a deployed file's sha256 changes.
- All six routes stay WILL-FAIL. No probe runs on any of the six routes until the (c) completion
  gate is satisfied in full (frozen Claim Header + claim command re-run + probe + independent
  verdict + cleanup + filed evidence).

## THE SIX GROUPS (seven pin slots; INT-01B P2+P3 grouped as in the §8.2 text)

1. **INT-01B P6 — fast-lane kill-switch value + config path.** NOT FOUND IN CODE. Searched
   kill-switch / killswitch / circuit-breaker / emergency-stop / disable_fast / pause_fast
   across `intelx/`, `app/`, `routers/`. Only unrelated hits:
   `intelx/ingestion/headline_watch.py:182` "circuit breaker" (a word in a list, not a switch)
   and `intelx/connectors/providers.py` circuit breaker (LLM-provider failure-trip, unrelated
   to the fast lane). No fast-lane kill-switch value or config path exists in code.
   Filed as BLOCKED_SOURCE design gap.
2. **INT-01B P2+P3 — fixture-injection path + input_fixture schema.** NOT FOUND IN CODE.
   The only on-demand entrypoint is `python -m intelx.watches.run_once --watch <id>`
   (`run_once.py:24-47`, one manual poll); no function takes a fixture and injects it into the
   fast lane. The envelope schema (`build_envelope`, `engine.py:767`) is an OUTPUT envelope,
   not an input fixture; no fixture schema is defined anywhere in the IntelX tree read.
   Filed as BLOCKED_SOURCE design gap.
3. **INT-01B P4 — authoritative freshness threshold.** NOT FOUND as an authoritative fast-lane
   value. Candidates examined and REJECTED in the code reads:
   `WatchDefinition.baseline_max_age_hours = 72` (an age bound for the baseline, not a
   freshness threshold); `routers/dynamic_osint_collector.py` freshness scoring (86400 s / 24 h
   window — OSINT collector, not the fast lane); `intelx_upgrade/source_quality.py` freshness
   scoring (a score component, not a threshold). No numeric authoritative freshness threshold
   for the fast lane exists in code. Filed as BLOCKED_SOURCE design gap.
4. **VYR-01B P4 — publish-gate override entrypoint.** NOT FOUND IN CODE. "override" hits in
   app code are only env-var overrides (thumbnail dir, cookies file, BGM library/catalog) plus
   a `content.py` comment ("preferences never override factual accuracy…"). No publish-gate
   override entrypoint exists. Filed as BLOCKED_SOURCE design gap.
5. **VYR-01B P6 — gate-registry store.** PARTIAL recovery only. The gate FUNCTION is recovered
   (`compliance_gate.evaluate_compliance_gate(candidate)` → `GateVerdict`;
   `GateInput` :169, `GateVerdict` :201, `assert_ready_to_upload`). A gate-REGISTRY STORE
   (table/file holding gate definitions) was NOT FOUND in code. RULING: the function +
   verdict schema does NOT satisfy the pin as written — a registry is a store, not a function.
   P6 stays BLOCKED_SOURCE. Re-specifying P6 to the function form is a design change for the
   route author, not a recovery. Filed as BLOCKED_SOURCE design gap.
6. **FUT-01B P3 — authorised outcome source.** NOT RECOVERED as a named source. Outcomes live
   in the `outcomes` table (`OutcomeModel`: outcome_id, resolved_at, resolution_method,
   resolution_rule_version); the forecasts router docstring names "manual resolution" alongside
   lifecycle invalidation. No single authorised EXTERNAL outcome source is named in code — the
   outcome source is whichever `resolution_method` a row carries. OPEN QUESTION filed with the
   gap: name which resolution_method counts as authorised (lifecycle invalidation vs manual
   resolution, as observed). NOT decided here — naming one without evidence of authoritativeness
   would be inventing a value. Filed as BLOCKED_SOURCE design gap.

## NOT DECIDED HERE (owner-named; carried open)

The owner is unavailable until 17 Dec 2026. These §8.2 items need him (or the systems he owns)
and are NOT decided by this record:

- VYR-01B P9 safe unlisted/private test destination (owner names it; code defaults observed —
  `privacy_status` "private", `autonomous_publish_privacy` default "unlisted" — do not
  substitute a default for a named destination).
- `evidence_destination` for all six routes (owner names it; no evidence store, file path, or
  filing location is supplied anywhere).
- A named second reviewer for `independent_verdict` on all six routes (the probe operator cannot
  self-verify).
- CI/deploy-system sources for `merged_commit_sha` / `ci_run_url` / `deploy_proof` (no git
  checkout on either host — NOT obtainable on host for all three services; do NOT substitute
  the Oracle Server 1 HEAD).

## STILL OWED (not part of this decision)

- §8.1 small follow-up reads (one bridge round): `event_probability_forecaster.py:117-135`
  (full ensemble list); `storage/models.py:414+` (ForecastScoreModel tail);
  `forecast_tracker.py:189+` (`score_forecast` hit rule); `models.py:213+` (VideoProject
  fields); `build_scheduler_connector` + subscription list (FUT-01A P3).
- The (c) completion gate: freeze each route's Claim Header with the recovered values, re-run
  the single claim command immediately before the probe, run the probe as written, file to the
  frozen evidence_destination, second-reviewer verdict, cleanup. Still blocked on the
  owner-named items above plus these six design gaps.
- FUT-01A's probe runs only at the next eligible natural scheduler boundary — no manual kick, ever.
- Entrypoint shas as frozen in the code-reads record (IntelX
  `bc5317bd…`, Futuris `0d4e0203…`, VyralX `af74ffe3…`) were NOT re-checked this run; the
  decision does not depend on re-reading them. Re-check them at (c) freeze time.

## EFFECT

- Batch 1c §8.2 coordinator-decidable part: CLOSED by this decision. The six routes remain
  WILL-FAIL with their gaps now filed as BLOCKED_SOURCE design gaps instead of open search items.
- No file outside this decision record was edited. UNIVERSAL_TASKS.yaml untouched (no filer run).
