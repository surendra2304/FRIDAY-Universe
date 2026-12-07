# SET 3 CITATION PASS — STAGE 2 (live-source citations for every TO_BE_CITED value)

Filed 2026-12-05 ~11:05 IST by the coordinator-driver run. Stage 2 of the bridge
citation pass owed by the G1 Set 3 confirmation gate (verdict
`set3-confirmation-gate-verdict-2026-12-05.md`, sha `1ca7094b…`: 0/14 PASS,
14/14 REVISE, failing point = TO_BE_CITED values uncited). Stage 1
(`set3-citation-table-stage1-2026-12-05.md`, sha `3c8ca500…`) cited the
board-record values (source_record_url + original_evidence_summary for all 14);
this stage cites every remaining TO_BE_CITED value from the IN_REVIEW PR /
merged commit / deployed config on Stratex-Server, first-hand.

## Sources (all read first-hand this run)

- Board: `docs/collaboration/WORK_BOARD.yaml` at origin/main
  `c618f8d66e12aaa6ef579e7e26eebe8a30832a09` (board #122 merge, 2026-12-05 09:03 IST)
  — Stage 1; board spans + span shas carried verbatim below.
- GitHub API via bridge `ship.gh_json` (raw JSON per PR saved in run dir
  `hidden_files/coordinator-driver-20261205-0948/`): PRs #88, #886, #892, #915,
  #911, #1003, #1020, #2209, #1990, #2491, #2505, #3160 — merged flags, merge
  SHAs, changed-file counts, file lists.
- PR diffs via `browser.open` on `https://github.com/surendra2304/FRIDAY-Universe/pull/{n}.diff`:
  #911 (FWD-016 predicate, full), #3160 (P22-335 recovery, full, 8 added lines),
  #88 (page-11 file, L1084), #1003 (config_strategy.py, L706).
- Evidence docs via GitHub contents API at merge refs:
  `docs/collaboration/TASK-DB-004-EVIDENCE.md` @ 98f3e708 (file sha
  `23163c664d3b9a58864d75b957f1362b5c424971`, 6,655 bytes);
  `docs/collaboration/TASK-P10-01-EVIDENCE.md` @ 804e933d (file sha
  `82d244ba4a6e6496581d63817f2924eabb52a6a3`, 7,878 bytes).
- Stratex-Server (server 4, 172.26.13.199, hostname `stratex-server`), bridge
  `run_shell`, READ-ONLY, no .env read, no credentials, no writes: probe stages
  A–K (scripts `probe_stratex_server4.py`, `probe_stratex_server4_g.py`,
  `probe_stratex_server4_h.py`, `probe_stratex_server4_i.py`; raw responses
  `s4_stage*_raw.json` in the run dir).
- Shared local clone `~/workspace/friday-universe/repo`, read-only `git grep` /
  `git show` against origin/main `a7331788` (fetched this run; working tree
  untouched) for the FWD-025 caller inventory.
- Caddyfile at PR #1990 merge ref 28cc4ecb (contents API, file sha `de3fc4f8`,
  5,153 bytes; saved as `pr1990_caddyfile.txt` in the run dir).

## Citation rule for the filer (CG1 REVISE round 2)

Replace each record's remaining `TO_BE_CITED` values with the VALUE + PATH +
SHA256/pin below. Every value traces to a verbatim line of its cited source;
nothing invented. Where a value is NOT_OBTAINED / NOT_FOUND, the reason is
stated — the filer must carry the NOT_FOUND honestly, not fill it. Values
marked **CORRECTION** change what the board or the REVISE record says; the
filer must apply the correction, not the stale board text.

## Cross-record findings (apply to all 14)

### F1 — TWO live units, not one (gate assumption wrong)
The gate's "one unit presumably serves all" assumption is WRONG. Stratex-Server
runs two Stratex units, verified live (stage G1):
- `Stratex-Daemon.service` — trading engine. ExecStart
  `python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`, MainPID 276918,
  FragmentPath `/etc/systemd/system/Stratex-Daemon.service`,
  TRADING_MODE=FUTURES, CTRADER_FIX_ENABLED=true, MemoryMax 512M,
  After Stratex.service. Daemon process running since Dec 03.
- `Stratex.service` — dashboard. ExecStart `dashboard.py`, MainPID 276782,
  PORT=8003, MemoryMax 512M, FragmentPath `/etc/systemd/system/Stratex.service`,
  WorkingDirectory `/opt/friday_universe/Stratex`.
Daemon-side records cite Stratex-Daemon.service; dashboard/health/routing records
cite Stratex.service; records spanning both cite both. Other units seen:
friday-stratex-reconciliation (inactive, timer active), stratex-forward-scorecard
(inactive), stratex-webhook-watchdog (inactive).

### F2 — Board-status corrections (API beats board)
- FWD-012 / FWD-015 / FWD-017 / FWD-016: board IN_REVIEW, but their PRs are
  actually MERGED (API merged=true: #886 cced8048, #892 f87758e1, #915 9796e1de,
  #911 fe616402). The filer must flip these to the merged state, not re-derive
  from the board.
- FWD-024: board evidence says "merged by merge lane 4", but PR #1020 API says
  merged=false, merge=None. NOT merged. Do not cite as merged.
- FWD-021: board says "not merged/deployed" — API agrees (PR #1003 merged=false;
  merge_commit_sha 6f16a448 present but merged=false — do NOT cite as a merge).

### F3 — created_at and ownership (unchanged from gate)
- created_at=2026-12-03 recorded UNVERIFIED in all 14 REVISE records; does not
  block PASS by itself (gate ruling). Filing source for the date is the REVISE
  parts themselves; deeper provenance not established by any source.
- worker_queue + assigned_worker on all 14 records: a FILING action
  (assigned_worker empty until claimed), not a live-cited value. Add at filing;
  do not invent values.

### F4 — Dependency gates (re-gate preconditions, not values)
- TASK-STR-126 (FWD-017, FWD-021): **NOT MET**. No parent TASK-STR-126 board
  record exists in the live board extract; only child TASK-STR-126-A (MERGED,
  PR #3469, merge 1abc4166, 2026-12-03). The venue-governed reconciliation
  itself is unexecuted. Both records stay BLOCKED on it regardless of citations.
- TASK-TRUST-001 (REL-003): **NOT MET as stated**. TRUST-001 is board DEPLOYED
  and PR #88 is merged (merge b48b1b1c), but it is NOT in the production-verified
  6. The "production-verified" leg of the dependency is unmet; record honestly.

## Per-record citations

### 1. TASK-TRUST-001 — board DEPLOYED, PR #88
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L58-L107
- record span sha256: `9b6f7bc6fd3b` (full: Stage 1 JSON)
- original_evidence_summary: Board status DEPLOYED. PR #88 (branch zai/TASK-TRUST-001-trust-safety-sweep, commit 4410ef7b), 20 files, +1291/-261; merged on origin/main b48b1b1cf0542769744683e0b0da0bcffa3dc6c7 (Merge pull request #88); deployed re-verification 2026-11-17: all listed files present on origin/main 64ca017a, fleet S1 == S2 == main; 117 tests green locally (Stratex 98, IntelX 16, Futuris 3).
- PR #88 (API, first-hand): state closed, merged=true, merge_commit_sha
  `b48b1b1cf0542769744683e0b0da0bcffa3dc6c7`, changed 22 files.
- live-trading guard file path: `Stratex/deployment/live_authorization.py` —
  Gate 1: `.env` LIVE_TRADING_ENABLED == "True"; Gate 2: physical
  `.live_trading_authorized` file. Corroborated by
  `Stratex/stratex_nautilus_adapter/client.py:34` —
  `LIVE_TRADING_ENABLED = False` (permanent), and the demo-fapi base URL
  `https://demo-fapi.binance.com` in `Stratex/autonomy/async_pipeline.py:144`.
  NO `ALLOW_LIVE_TRADING` hits in Stratex *.py (excluding tests).
- read/analytics router files (Stratex route registry):
  `Stratex/execution/router.py` + `Stratex/execution/exchange_router.py`
  (MultiExchangeRouter).
- concrete endpoint paths / guard function (entrypoint):
  `/api/multiexchange/router` (`Stratex/dashboard.py:6541`, uses
  MultiExchangeRouter). Guard function: `live_authorization.py` two-gate check
  (above).
- concrete route names (TRUST-AC-01 evidence): the dashboard route registry as
  pinned by the IG2 routing test — `/api/status`, `/api/engine-health`,
  `/api/paper/forward-status`, `/api/positions`, `/api/telemetry/trades`,
  `/api/equity-history`, `/api/markets`, `/api/telemetry/signals`,
  `/api/v1/market/sector-heatmap` (sector_heatmap_bp), plus
  `/api/multiexchange/router`.
- verified systemd unit name: Stratex-Daemon.service (engine) — see F1.
  Dashboard routes are served by Stratex.service (PORT=8003).

### 2. TASK-NOTIF-001 — board DEPLOYED, pr null
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L751-L769
- record span sha256: `ffd44e0dd399` (full: Stage 1 JSON)
- original_evidence_summary: Board status DEPLOYED; no PR field on the board record (pr: null). Owner created two Telegram bots 2026-11-10 (ZAI completion pings + fleet reports); test ping delivered from BOTH bots to the owner's chat 2026-11-10 IST (ok:true). Stratex .env Telegram lines repaired the same session.
- Telegram notifier module path: `Stratex/notifications/telegram_bot.py`
  (`get_telegram_bot`), imported at `Stratex/autonomy/run_daemon.py:24`.
- concrete event-producer entrypoint: `Stratex/autonomy/run_daemon.py:1202–1203`,
  `:1458–1460` (`engine.telegram_bot.send_message`), `:4147`
  (`_maybe_send_startup_pair`).
- authorized test Telegram destination: the owner's Telegram chat — board-evidenced
  (test ping delivered from BOTH bots 2026-11-10). The numeric chat ID is NOT
  reproduced here (not read from .env); record the destination as the
  board-evidenced fact, ID uncited.
- verified systemd unit name: Stratex-Daemon.service (see F1).
- target_environment: keep exactly `production Stratex-Server daemon /
  demo-fapi.binance.com only` — move the parenthetical "(authorized test
  Telegram destination)" out of target_environment (it already appears in
  input_fixture and dependency_status, where it belongs).

### 3. TASK-STR-FWD-012 — board IN_REVIEW, PR #886 — **CORRECTION: PR MERGED**
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L6745-L6772
- record span sha256: `2356183d6e33` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW, PR #886 (prs field, no pr field). Probe verdict (sleeve-shock-probe/STATE.md): the engine-global 15% max-stop cap gate-blocked sleeve_shock_breakout (24 max-stop rejections, 0 executions) and dow_effect (81 skips in-window); fix declares per-strategy max_stop_pct 0.90 for both; tests 8/8 on branch (A/B: main 6 failed/2 passed, branch 8/8). Board note: the entry rides the PR body + issue #35 completion comment, not the implementing PR.
- PR #886 (API, first-hand): merged=true, merge_commit_sha `cced8048…`,
  changed 3 files: `Stratex/autonomy/run_daemon.py`,
  `Stratex/config_strategy.py`,
  `Stratex/tests/test_fwd012_max_stop_override.py`.
  **CORRECTION: board IN_REVIEW is stale — the PR is merged.**
- exact stop-gate module path: `Stratex/autonomy/run_daemon.py` —
  `_max_stop_pct_for_strategy`:1739; global default `STRATEX_MAX_STOP_PCT`
  0.030 (:214).
- strategy config file paths (PR #886): `Stratex/config_strategy.py`
  (deployed sha256
  `54cdf4301f0950f349614d789f27bab9ca72c4b5800b3a394f58d96eaa05d3a9`,
  395,100 bytes, Dec 3 10:40, live on Stratex-Server).
- deployed max_stop_pct values (live config_strategy.py, first-hand):
  `dow_effect` entry :2048 with `"max_stop_pct": 0.90` at :2072 (comment:
  judged stop 3.0x daily ATR, 16.07–36.00%, above the 15% engine-global cap
  which blocked 27 of 30 symbols at the 2026-11-17 firing);
  `sleeve_shock_breakout` entry :2094 with `"max_stop_pct": 0.90` at :2116
  (comment: 2.0x weekly ATR, ~16–36%, 28 detections, 0 executions to
  2026-11-17). The 15% global cap is corroborated by the config comments and
  by the test files (`test_fwd012_max_stop_override.py`: "Production env value
  (STRATEX_MAX_STOP_PCT=0.15), not the 3% default";
  `test_fwd016_sleeve_precedence.py:154`: `d.max_stop_pct = 0.15 # production
  env value`). The live .env value itself was NOT read (credential-adjacent) —
  cite 0.15 as the documented production value, not as a live .env read.
- concrete stop-gate entrypoint: `_max_stop_pct_for_strategy`
  (`Stratex/autonomy/run_daemon.py:1739`).
- verified systemd unit name: Stratex-Daemon.service (see F1).

### 4. TASK-STR-FWD-015 — board IN_REVIEW, PR #892 — **CORRECTION: PR MERGED**
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L6773-L6782
- record span sha256: `f55e2685d49c` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW, PR #892. Diagnosis: the daemon wrote daemon_heartbeat.json only at cycle boundaries; cycles stretched ~135-199s (worst >=9 min) under S1 swap pressure. Verification verdict 2026-11-17 (act-fwd015 crew): NOT VERIFIED — improved-not-restored; the pulse mechanism is deployed and operative (15s default, median gap 15.3s, p90 17.2s) but 6 stalls of 207-610s occurred under sustained load; a calm-window retest is still owed.
- PR #892 (API, first-hand): merged=true, merge_commit_sha `f87758e1…`,
  changed 2 files: `Stratex/autonomy/run_daemon.py`,
  `Stratex/tests/test_daemon_heartbeat_pulse.py`.
  **CORRECTION: board IN_REVIEW is stale — the PR is merged.**
- exact heartbeat writer module: `Stratex/autonomy/run_daemon.py` —
  `_daemon_heartbeat_path`:3663, `_build_daemon_heartbeat_payload`:3711,
  `_write_daemon_heartbeat`:3818, `_publish_daemon_heartbeat`:3841, pulse loop
  `_heartbeat_pulse_loop`:3879; pulse cadence `STRATEX_HEARTBEAT_PULSE_SECONDS`
  default "15" (:3684); callers :4022/:4042/:4054/:4057.
- daemon_heartbeat.json path: `/opt/friday_universe/Stratex/state/daemon_heartbeat.json`
  (858 bytes, Dec 5 04:34 — fresh at probe time). NOT at the Stratex root.
- exact configured stale-heartbeat threshold: **600 seconds** —
  `HEARTBEAT_MAX_AGE_SECONDS = 600` (`Stratex/daemon_book.py:35`);
  dashboard `_multi_venue_daemon_snapshot(max_age_seconds: int = 600)`
  (`Stratex/dashboard.py:1069`) passes it to
  `daemon_book.read_daemon_heartbeat(max_age_seconds)` (:1093); the gate is
  file age <= max_age_seconds AND `status == "RUNNING"` AND the recorded pid
  alive (`Stratex/daemon_book.py:87–103`). **CORRECTION: the REVISE record's
  "e.g. 60s" example is wrong; the deployed value is 600s.**
  `~/workspace/stratex-heartbeat/STATE.md` does NOT exist locally (no
  `stratex-heartbeat` dir under ~/workspace) — that source path is dead.
  Note: the 120s at `dashboard.py:3098–3104` (`heartbeat_age > 120` →
  runner STALE) is the FORWARD-RUNNER health threshold, a different surface —
  do not conflate it with the daemon-heartbeat threshold.
- concrete heartbeat writer/scan-loop entrypoint: `_heartbeat_pulse_loop`
  (`Stratex/autonomy/run_daemon.py:3879`); scan loop `scan_and_execute`:651.
- verified systemd unit name: Stratex-Daemon.service (writer) +
  Stratex.service (reader/dashboard) — see F1.

### 5. TASK-STR-FWD-017 — board IN_REVIEW, PR #915 — **CORRECTION: PR MERGED**
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L6997-L7011
- record span sha256: `60d770e89153` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW, PR #915 (head 2334eeea, base b252e56f). Three-way census proved every venue close is recorded, order-id for order-id: no missing money, no correction row owed. Fix: a resolver in the sweep section of _reconcile_positions clears the latch only on a complete sweep with unchanged raise count; tests 11/11 on branch (pristine 8 failed/3 passed); supervisor review APPROVE; CI on the head 6 success + 2 path-filtered skips, zero failures.
- PR #915 (API, first-hand): merged=true, merge_commit_sha `9796e1de…`,
  changed 3 files: `Stratex/autonomy/run_daemon.py`,
  `Stratex/measurement/fill_ledger.py`,
  `Stratex/tests/test_unrecorded_close_resolver.py`.
  **CORRECTION: board IN_REVIEW is stale — the PR is merged.**
- exact sweep resolver module path: `Stratex/autonomy/run_daemon.py` —
  `_reconcile_positions`:1240.
- raise_alert stamp module path (PR #915): `Stratex/measurement/fill_ledger.py:563`.
- concrete close-sweep entrypoint: `scan_and_execute`:651 →
  `_reconcile_positions`:1240.
- verified systemd unit name: Stratex-Daemon.service (see F1).
- Dependency gate TASK-STR-126: **NOT MET** (see F4).

### 6. TASK-STR-FWD-016 — board IN_REVIEW, PR #911 — **CORRECTION: PR MERGED**
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L7012-L7025
- record span sha256: `d0dbfba955b4` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW, PR #911 (head d385e3a1, base b252e56f). Defect: the confluence contradiction guard keyed on venue+symbol only deleted both sides in 13 of 23 confluence cycles (sleeve 1wk SELL x dow BUY on BTC/BNB). Fix: precedence fires only for exclusively-sleeve 1wk vs exclusively non-sleeve non-1wk; a blocked sleeve entry is deferred with weekly-bucket identity and retried through the same _execute_signal gate chain; tests 15/15 on branch; supervisor review APPROVE; CI on the head 6 success + 2 path-filtered skips, zero failures.
- PR #911 (API, first-hand): merged=true, merge_commit_sha `fe616402…`,
  changed 2 files: `Stratex/autonomy/run_daemon.py`,
  `Stratex/tests/test_fwd016_sleeve_precedence.py`.
  **CORRECTION: board IN_REVIEW is stale — the PR is merged.**
- exact confluence/contradiction-guard module path:
  `Stratex/autonomy/run_daemon.py` — `_resolve_contradictions`:460
  ("Contradiction guard, with sleeve timeframe precedence"),
  `_sleeve_deferral_state`:445, `_maybe_defer_sleeve_candidate`,
  `_retry_deferred_sleeve_entries`; entry confluence env
  `STRATEX_ENTRY_CONFLUENCE` default "2" (:216).
- exact precedence/deferral config path (PR #911 .diff, first-hand):
  module constants in `Stratex/autonomy/run_daemon.py` —
  `SLEEVE_SHOCK_STRATEGY = "strategy_sleeve_shock_breakout"`,
  `SLEEVE_TIMEFRAME = "1wk"` (diff :26–28); deferral state
  `_deferred_sleeve_entries` / `_last_closed_bucket`, keyed (venue, symbol).
- exact deferred-sleeve-entry predicate (PR #911 .diff, verbatim):
  a side is the sleeve side iff `strategies == {SLEEVE_SHOCK_STRATEGY} and
  tfs == {SLEEVE_TIMEFRAME}`; the exemption applies when exactly 2 sides
  exist and the other side has neither SLEEVE_SHOCK_STRATEGY in its strategies
  nor SLEEVE_TIMEFRAME in its timeframes — then the other side is dropped and
  the sleeve side survives; every other conflict shape keeps the delete-both
  behaviour. Deferral (`_maybe_defer_sleeve_candidate`): a sleeve sig is
  present AND `engine.has_open_position(venue, symbol)` AND the weekly bucket
  is known → the candidate is retained (stamped execution payload + bucket
  identity) for the retry pass; retried only while its weekly bucket is
  positively observed to still be the last closed bucket; expires on rollover
  evidence; the existing position is never preempted or closed by this
  mechanism.
- concrete confluence resolver entrypoint: `_resolve_contradictions`
  (`Stratex/autonomy/run_daemon.py:460`), called from `scan_and_execute`.
- verified systemd unit name: Stratex-Daemon.service (see F1).

### 7. TASK-STR-FWD-021 — board IN_REVIEW, PR #1003 (not merged — API agrees)
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L7346-L7365
- record span sha256: `06990894aaa9` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW, PR #1003. Core Stratex/overlay_service.py is a line-faithful port of rigorous_backtest/rd14/family14.py; 21 registry entries in config_strategy.py (execution_mode overlay, lane_assets CRYPTO30, overlay_capital_pct 0.005); equivalence pinned by 33 tests, all passing; daemon _manage_overlay_positions follows the _manage_trend_positions precedent; not merged/deployed by the builder.
- PR #1003 (API, first-hand): merged=false (merge_commit_sha `6f16a448…`
  present but merged=false — do NOT cite as a merge), changed 6 files:
  `Stratex/autonomy/run_daemon.py`, `Stratex/config_strategy.py` (the 6th
  file, proven via the PR.diff at L706), `Stratex/overlay_service.py`,
  2 tests, `WORK_BOARD.yaml`. Board "not merged/deployed" is correct.
- exact RD-014 overlay module (PR #1003): `Stratex/overlay_service.py`
  (core port of rigorous_backtest/rd14/family14.py) +
  `Stratex/autonomy/run_daemon.py` overlay manager.
- registry/manifest paths: `Stratex/config_strategy.py` —
  `PRODUCTION_STRATEGY_REGISTRY` at :1963; the 21 overlay entries live at
  lines 2320–2801. Exact count verified live on Stratex-Server:
  `grep -c '"execution_mode": "overlay"'` = **21** (the loose pattern
  `execution_mode.*overlay` matches 43 lines because each entry's `reason`
  text also mentions it — the exact quoted-key count is 21). The 21 keys:
  overlay_ema10_50_vt15_none_1d, overlay_ema10_50_vt30_none_1d,
  overlay_ema10_50_vt60_none_1d, overlay_ema20_100_vt15_none_1d,
  overlay_ema20_100_vt30_none_1d, overlay_ema20_100_vt60_half_10_1d,
  overlay_ema20_100_vt60_none_1d, overlay_tsmom42_vt15_half_10_1d,
  overlay_tsmom42_vt15_none_1d, overlay_tsmom42_vt30_half_10_1d,
  overlay_tsmom42_vt30_none_1d, overlay_tsmom42_vt60_half_10_1d,
  overlay_tsmom42_vt60_none_1d, overlay_tsmom126_vt15_none_4h,
  overlay_tsmom126_vt30_none_4h, overlay_tsmom126_vt60_half_10_4h,
  overlay_tsmom126_vt60_none_4h, overlay_tsmom42_vt15_none_4h,
  overlay_tsmom42_vt30_none_4h, overlay_tsmom42_vt60_half_10_4h,
  overlay_tsmom42_vt60_none_4h.
- SHA-256 of the 21-row manifest: **NOT_OBTAINED** — no separate manifest
  artifact exists; the 21 rows live inside `Stratex/config_strategy.py`
  (deployed file sha256
  `54cdf4301f0950f349614d789f27bab9ca72c4b5800b3a394f58d96eaa05d3a9`,
  395,100 bytes, Dec 3 10:40, live on Stratex-Server; head SHA
  `1e742b17f61e`). The deployed-file sha256 is the content pin; a standalone
  21-row-manifest SHA-256 cannot be computed without a separate manifest file,
  and none is invented. (Head-blob fetch exceeds the bridge response ceiling;
  tree listing for Stratex/ also fails — large directory.)
- vol-target/drawdown-brake config file path (PR #1003): the per-entry
  `"overlay"` dict in `Stratex/config_strategy.py` (keys: signal, vol_target,
  brake, cost_per_turnover) — the daemon reads `params["signal"]` /
  `vol_target` / `brake` from `entry.get("overlay")` (PR #1003 .diff).
  Sizing per the registry reason text: virtual book =
  overlay_capital_pct (0.005) x venue equity; target notional = m x w x book.
- concrete RD-014 overlay load/evaluation and risk-brake entrypoint (PR #1003):
  `_manage_overlay_positions(allow_entries)`
  (`Stratex/autonomy/run_daemon.py:1845`, called from `scan_and_execute`
  with allow_entries=False then True), `_overlay_entries_blocked`,
  `_overlay_manage_one`; entrypoint reads `PRODUCTION_STRATEGY_REGISTRY`
  from `config_strategy` and `overlay_service.target_weight`.
- verified systemd unit name: Stratex-Daemon.service (see F1).
- Dependency gate TASK-STR-126: **NOT MET** (see F4).

### 8. TASK-STR-FWD-024 — board IN_REVIEW, PR #1020 in evidence text, no pr field — **CORRECTION: NOT merged**
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L7460-L7481
- record span sha256: `6145c077a238` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW; no pr field on the board record — the evidence text names PR #1020 (implemented + tested by the crew; merged by merge lane 4; base main c9d137cc). Built: Stratex/panel_signal_service.py, daemon hook _maybe_run_panel_rankings, entrant modules strategy_xs_momentum.py / strategy_xs_lowvol.py, registry context passing; equivalence: entry lists bit-identical (456/906 entries), pooled metrics exact; tests 21/21 on branch; NOT deployed by the lane.
- PR #1020 (API, first-hand): merged=false, merge_commit_sha None, changed 8
  files: `Stratex/autonomy/run_daemon.py`, `Stratex/config_strategy.py`,
  `Stratex/panel_signal_service.py`,
  `Stratex/strategies/strategy_registry.py`,
  `Stratex/strategy_xs_lowvol.py`, `Stratex/strategy_xs_momentum.py`,
  2 tests. **CORRECTION: the board evidence line "merged by merge lane 4" is
  wrong — the PR is NOT merged.**
- exact panel_signal_service path (PR #1020): `Stratex/panel_signal_service.py`.
- daemon ranking hook path (PR #1020): `Stratex/autonomy/run_daemon.py` —
  `_maybe_run_panel_rankings`:2346, called from `scan_and_execute`:712;
  imports `panel_signal_service as pss`:2370.
- registry file paths (PR #1020): `Stratex/strategies/strategy_registry.py`
  (+ entrant modules `Stratex/strategy_xs_lowvol.py`,
  `Stratex/strategy_xs_momentum.py`).
- concrete panel_signal_service + daemon ranking hook entrypoint:
  `_maybe_run_panel_rankings` (`Stratex/autonomy/run_daemon.py:2346`).
- verified systemd unit name: Stratex-Daemon.service (see F1).

### 9. TASK-STR-FWD-025 — board IN_REVIEW, no PR named
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L7535-L7588
- record span sha256: `72a4a9b681cb` (full: Stage 1 JSON)
- original_evidence_summary: Board status IN_REVIEW; no PR field on the board record and no PR number named in its evidence. Defect: lane modules' _closed_frame computed bar-open epoch seconds as idx.view("int64")/1e9 — correct only for nanosecond indexes; pandas 3.1.1 infers non-ns resolutions, so forming bars were evaluated. Fix in all 34 files carrying the buggy computation (35 thin wrappers delegate); new suite test_fwd025_pandas3_forming_bar.py (13 tests) pins the invariant at ns/us/ms/s; rings fwd002+fwd003+fwd012+fwd020+fwd024+fwd025 = 133 passed; next: supervisor review, then merge via the next merge lane.
- exact pinned list of every Stratex lane module calling _closed_frame
  (origin/main `a7331788`, `git grep -l '_closed_frame' origin/main --
  'Stratex/*.py'`, first-hand): **80 lane modules** (plus 10 test files).
  Full list in the run dir
  `fwd025_closed_frame_lane_modules_origin_main_a7331788.txt` (sha256
  `ffa34b38727d9a4ad61fc09cd76755413e2876e9e7afb413ed77f3ced46ca0ad`);
  definitions list
  `fwd025_closed_frame_definitions_origin_main_a7331788.txt` (sha256
  `23c2a05ddc52b9d70e418732ef7285b1849c058853cde4488630a04392cd9883`).
  77 of the 80 define `def _closed_frame(`; 3 reference it without defining
  (`Stratex/strategy_bollinger_donchian_union.py`,
  `Stratex/strategy_vol_regime_trend_don20_gate_lo.py`,
  `Stratex/strategy_vol_regime_trend_ema12_48_gate_lo.py`).
  The same list is embedded in the machine JSON (`set3_citation_table_stage2.json`).
- _closed_frame module path: per-module — each lane module defines its own
  `def _closed_frame(df, now_s=None)` (e.g.
  `Stratex/strategy_bollinger_trend.py:130`); there is no shared helper module.
- concrete _closed_frame module and caller entrypoints: `get_signal()` →
  `frame = _closed_frame(df)` (e.g. `Stratex/strategy_bollinger_trend.py:159`).
- **CORRECTION — fix already on main, board's "34 files" not reproduced:**
  42 files use the fixed timedelta computation
  (`total_seconds().to_numpy`); **0 files** contain the buggy
  `.view("int64")` pattern on origin/main — the fix is already in the tree,
  with a TASK-STR-FWD-025 docstring (e.g.
  `Stratex/strategy_bollinger_trend.py:130–148`: "Epoch seconds are computed
  by timedelta division (resolution-independent); the index's int64 view
  returns its native unit (microseconds under pandas 3), which silently
  disables the drop when divided by 1e9 (TASK-STR-FWD-025)"). The board's
  "34 files carrying the buggy computation" is not reproducible as a live
  count on current main (stale at draft time, or fix-scoped then). The pinned
  fixture for the record is the 80-module list above, not "34".
- verified systemd unit name: Stratex-Daemon.service (the daemon evaluates the
  lane modules) — see F1.

### 10. TASK-DB-004 — board MERGED, PR #2209
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L9378-L9400
- record span sha256: `6d85eaeae905` (full: Stage 1 JSON)
- original_evidence_summary: Board status MERGED, PR #2209. Filed from the TASK-DB-003 fleet storage audit (2026-11-25): Stratex live state files on Stratex-Server (S4), newest backup 2026-11-14. PR #2209 merged 98f3e708 (WATCH245; M3 VERIFIED review 6094011749; coordinator CI 9/9 green on head f5c975cd).
- PR #2209 (API, first-hand): merged=true, merge_commit_sha `98f3e708…`,
  changed 1 file only: `docs/collaboration/TASK-DB-004-EVIDENCE.md`.
- exact Stratex state-file inventory paths (merged commit = the evidence doc,
  contents API @ 98f3e708, file sha `23163c664d3b9a58864d75b957f1362b5c424971`,
  6,655 bytes): `/opt/friday_universe/Stratex/state/` — 28 files in the Nov 28
  set manifest (fill_ledger.jsonl, realized_pnl.json, equity_snapshots.jsonl,
  forward_scorecard.json, position_tags.jsonl, reconciliation/daily_*.json,
  scorecard.json, daemon_heartbeat.json, + 20 more; per-file bytes + sha256
  first-16 in the doc). Live listing Dec 5 04:34 (stage G8) agrees on
  location: `fill_ledger.jsonl` 60,364 bytes / 116 lines, sha256
  `000e82f6390a764caa0b2561e285c6a62a59767a8ff56700546e3f0ae6cb58ce`;
  `realized_pnl.json` 208 bytes, Dec 5 00:04; `daemon_heartbeat.json`
  858 bytes, Dec 5 04:34. **fill_ledger.jsonl and realized_pnl.json are NOT at
  the Stratex root — they live under `Stratex/state/`.**
- backup script (merged commit): `scripts/backup_fleet_databases.py
  --fleet-state-only` (REL-096); `FLEET_STATE_SOURCES` server4 13.211.78.20
  REQUIRED: `/opt/friday_universe/Stratex/state` +
  `/opt/friday_universe/Stratex/data`. Set 20261128T023026Z, manifest
  `complete: True`, verify `ok 4159 / failed 0` (S2 21:27:12Z, S1 21:19:04Z).
- backup unit: **NOT_FOUND** — no Stratex backup systemd unit exists on
  Stratex-Server (verified: only dpkg-db-backup exists; no Stratex backup
  unit). The mechanism is the REL-096 fleet backup script, not a unit.
  Do not invent a unit name.
- destination path (merged commit): `/var/backups/friday-universe/20261128T023026Z/`
  on both Oracle servers; layout
  `fleet-state/files/server4/opt/friday_universe/Stratex/state/<file>`.
- concrete backup command (merged commit):
  `scripts/backup_fleet_databases.py --fleet-state-only`.
- verified systemd unit name: Stratex-Daemon.service (the daemon writes the
  state files) — see F1. The backup itself is a fleet mechanism, not a
  Stratex unit.

### 11. TASK-IG2-WEB-04-FIX-01 — board MERGED, PR #1990
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L9767-L9791
- record span sha256: `e32821f2f0b8` (full: Stage 1 JSON)
- original_evidence_summary: Board status MERGED, PR #1990. Filed from TASK-WEB-006 live browser verification (2026-11-25): /static/* 404 at root, /stratex/static/* serves 200; root /api/* serves SPA HTML. Build: dashboard references mount-relative + Caddy root handles; 30 new tests green locally; PR #1990 merged (merge 28cc4ecb, verified first-hand via git log on main 09691836). Live-proof in a real browser + Stooq confirmation gated on the owner stop order.
- PR #1990 (API, first-hand): merged=true, merge_commit_sha `28cc4ecb…`,
  changed 10 files.
- site-root ingress host and listener (merged diff): **NEITHER of the gate's
  literal options.** Actual config (Caddyfile at merge 28cc4ecb, file sha
  `de3fc4f8`, 5,153 bytes): Oracle Server 1 Caddy
  (`friday-universe.duckdns.org`) reverse-proxies `/stratex*`, `/static/*`,
  and `/api/v1/market/sector-heatmap` to `127.0.0.1:18003` (Stratex SSH
  tunnel). Not (a) Oracle Server 2 Caddy → Stratex-Server:8003, and not (b)
  Stratex-Server:8003 direct. The Caddyfile header says it mirrors the
  deployed `/etc/caddy/Caddyfile` on Server 1 (verified live 2026-11-22).
  Record the actual config honestly; do not force it into (a) or (b).
- exact proxy/router files touched (merged diff): `deploy/Caddyfile`,
  `Stratex/static/app.js`, `Stratex/static/heatmap.js`,
  `Stratex/static/index.html`, `Stratex/static/quantum.html`,
  `Stratex/static/quantum.js`,
  `Stratex/tests/test_ig2_web04_fix01_routing.py` (+ 3 more).
- one concrete registered /static/* asset path (merged PR):
  `/static/style.css` — the routing test serves it at root AND under
  `/stratex` (`test_static_assets_serve_at_root_and_under_stratex`).
- one concrete registered /api/* endpoint (merged PR):
  `/api/v1/market/sector-heatmap` (sector_heatmap_bp — serves at root AND
  `/stratex/api/v1/market/sector-heatmap`). The test also pins 8 app.js
  endpoints with their dashboard.py route markers: `/api/status`,
  `/api/engine-health`, `/api/paper/forward-status`, `/api/positions`,
  `/api/telemetry/trades`, `/api/equity-history`, `/api/markets`,
  `/api/telemetry/signals` (test file
  `/opt/friday_universe/Stratex/tests/test_ig2_web04_fix01_routing.py`,
  11,528 bytes, Dec 2 19:31, live on Stratex-Server).
- target_environment: keep exactly `production Stratex-Server daemon /
  demo-fapi.binance.com only`; state the Oracle Server 1 Caddy ingress as a
  separate routing fact (do not append the conditional to target_environment).
- verified systemd unit name: Stratex.service (dashboard, PORT=8003) — see F1.

### 12. TASK-REL-003 — board MERGED, PR #2491
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L16343-L16364
- record span sha256: `98b286095a7f` (full: Stage 1 JSON)
- original_evidence_summary: Board status MERGED, PR #2491. Filed WATCH295 (2026-11-29, hub #2045): diagnose and repair the Stratex engine-offline state (MASTER_PLAN section 4 M5). PR #2491 merged 2026-11-29 (main 083469f9); S4 live MemoryMax 512M + TimeoutStopSec repair leg (WATCH344 merge, receipted WATCH345).
- PR #2491 (API, first-hand): merged=true, merge_commit_sha `083469f9…`,
  changed 2 files (docs only).
- exact systemd unit file: `/etc/systemd/system/Stratex-Daemon.service`
  (verified live, stage G1: FragmentPath, ExecStart
  `python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`,
  TRADING_MODE=FUTURES, CTRADER_FIX_ENABLED=true, MemoryMax 512M,
  After Stratex.service).
- engine-loop module path: `Stratex/autonomy/run_daemon.py`.
- concrete engine-cycle entrypoint: `main()`:4181 → run loop
  `while True`:3893 → `scan_and_execute`:651.
- verified systemd unit name: Stratex-Daemon.service (see F1).
- Dependency gate TASK-TRUST-001: **NOT MET as stated** (see F4 — DEPLOYED and
  merged, but not production-verified).

### 13. TASK-P10-01 — board MERGED, PR #2505 — Hard Gate #2 PASSES (gate ruling)
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L16927-L16946
- record span sha256: `70ff15ce7721` (full: Stage 1 JSON)
- original_evidence_summary: Board status MERGED, PR #2505. Root cause: dashboard.py _stratex_capability_report() needs heartbeat flags binance_connected/websocket_connected; the daemon heartbeat never carries them, so /health reports 503 while real requests return 200. PR #2505 merged 804e933d; deploy leg #2530 merged 5cec067d; coordinator live probe: Stratex /health 200, binance_connected true, Stratex.service MainPID 134597.
- PR #2505 (API, first-hand): merged=true, merge_commit_sha `804e933d…`,
  changed 5 files: `.github/workflows/friday-universe-ci.yml`,
  `Stratex/autonomy/run_daemon.py`, `Stratex/dashboard.py`,
  `Stratex/tests/test_p10_01_health_503_wiring.py`,
  `docs/collaboration/TASK-P10-01-EVIDENCE.md`.
- exact _stratex_capability_report() file path (merged commit):
  `Stratex/dashboard.py:1381`.
- exact /health handler file path (merged commit): `Stratex/dashboard.py` —
  `health_liveness`:1571 ("HTTP follows the derived status: 200 iff ok, else
  503"), `health_readiness`:1599 (`/ready`, `/api/ready`); 503 returns at
  :1037/:1048 with comment :1028 "When Binance data is unavailable or empty,
  return 503 DATA_UNAVAILABLE (zero fabrication)". Capability flags
  `binance_connected` / `websocket_connected` at :1290–1291, :1471–1472,
  :1497; `dashboard.py:1498` carries "MARKET_DATA_DISCONNECTED".
- exact deployed required-capability / 503 gate condition (merged commit,
  evidence doc @ 804e933d, file sha `82d244ba4a6e6496581d63817f2924eabb52a6a3`):
  /health returns 200 iff the capability report's derived status is "ok",
  else 503; derived status "ok" requires ALL of trading_engine,
  trading_capable, market_data, database "ok". market_data ok iff
  `binance is True and websocket is not False and (websocket is True or
  transport == "rest")`; unknown iff `binance is None or (websocket is None
  and transport != "rest")` (detail MARKET_DATA_NOT_REPORTED); else
  unavailable (detail MARKET_DATA_DISCONNECTED). The fix:
  `run_daemon.py::_build_daemon_heartbeat_payload` adds
  `"market_data_transport": "rest"` + `"binance_connected"` from
  `risk["venue_health"]["binance_futures"]` and NEVER emits
  `websocket_connected` (True would be fabrication — no websocket exists;
  False would 503 forever); `dashboard.py::get_engine_health_data` passes
  `market_data_transport` through; when transport is "rest",
  `components["data"]` follows `binance_connected` instead of the
  unobservable websocket flag. Test file
  `Stratex/tests/test_p10_01_health_503_wiring.py` (13 tests, matrix table).
- concrete reversible demo-fapi/websocket disconnect mechanism (merged
  commit): **NOT_FOUND as a runtime switch** — the merged commit contains no
  demo-fapi/websocket disconnect switch. The reversible mechanisms available,
  with sources: (1) the venue REST observation going False →
  `binance_connected` False → market_data unavailable → 503 (venue health
  comes from live Binance REST account reads,
  `multi_venue_engine.py::get_risk_summary` / `_venue_account`:343 — the
  evidence doc's mechanism); (2) daemon stop → heartbeat stale → 503,
  reversible by restart — BUT the FWD-015 gate forbids stopping the live
  engine for tests, so this is not a usable test mechanism; (3) the matrix
  test simulates disconnect with fabricated heartbeats (binance False →
  unavailable). Do not invent a switch.
- verified systemd unit name: Stratex.service (dashboard serves /health) +
  Stratex-Daemon.service (heartbeat writer) — see F1.

### 14. TASK-P22-335 — board MERGED, PR #3160
- source_record_url: https://github.com/surendra2304/FRIDAY-Universe/blob/c618f8d66e12aaa6ef579e7e26eebe8a30832a09/docs/collaboration/WORK_BOARD.yaml#L28322-L28347
- record span sha256: `ae68107f24f5` (full: Stage 1 JSON)
- original_evidence_summary: Board status MERGED, PR #3160. PR #3160 merged 2026-12-02T16:35Z but NOT DEPLOYED at draft time (Stratex-Server tree HEAD d03103c7, forward_health still strategy=DEGRADED); WATCH517 deploy leg complete (Stratex-Server synced to 8327a6c6, Stratex.service restarted, new PID 242907, forward_health strategy=OK twice); WATCH519 correction: production-verified WITHDRAWN (M1 re-probe 01:54 IST: forward_health DEGRADED, fresh last_update); rebind #3194 merged 02:06 IST; WATCH532 first-hand #3160 read: merged=True, merge_commit 8327a6c6, merged_at 2026-12-02T16:35:52Z; record stays MERGED pending a fresh post-rebind forward_health re-probe.
- PR #3160 (API, first-hand): merged=true, merge_commit_sha
  `8327a6c635a03267f7bd2c63a1d0a389dda0738a`, merged_at 2026-12-02T16:35:52Z,
  changed 1 file.
- PR #3160 recovery module paths: `Stratex/paper_forward_runner.py` (the
  PR's only file).
- exact merge commit SHA of PR #3160:
  `8327a6c635a03267f7bd2c63a1d0a389dda0738a`.
- concrete recovery-path entrypoint: `run()`
  (`Stratex/paper_forward_runner.py:864`) main loop — after a completed
  evaluation: `if health.strategy != "OK": health.set("strategy", "OK")`
  (PR #3160 .diff, +8 lines). Supporting: `mark_persistence_failure`:688,
  `is_safe_to_trade`:696, `run_reconciliation`:794, `ForwardHealth.set`:659,
  `HEALTH_FILE = "forward_health.json"`:79.
- concrete approved reversible fault condition: feature/signal failures set
  strategy DEGRADED (P22-112: "no code path ever set it back to OK, so a
  single transient error latched the component DEGRADED forever"); a
  completed evaluation reverses it to OK. **Note:** the gate's parenthetical
  "(controlled demo adapter interruption / config trigger)" is NOT in the
  PR #3160 diff — no demo-adapter-interruption trigger exists in the merged
  commit; the P22-112 condition above is the approved one from the PR.
- verified systemd unit name: Stratex.service (dashboard serves
  forward_health) — see F1. No dedicated forward-runner systemd unit was
  found (inactive units seen: friday-stratex-reconciliation,
  stratex-forward-scorecard, stratex-webhook-watchdog).

## What this stage does NOT settle (carry to re-gate / CG1 REVISE round 2)

- The two dependency gates (F4) stay NOT MET — no citation can fix them;
  they are re-gate preconditions, not values.
- Three values are honestly NOT_FOUND / NOT_OBTAINED and must be carried as
  such, not filled: (1) FWD-021 standalone 21-row-manifest SHA-256 (no
  separate manifest artifact; deployed-file sha256 is the pin); (2) DB-004
  backup systemd unit (none exists); (3) P10-01 runtime disconnect switch
  (none in the merged commit). P22-335's demo-adapter-interruption trigger
  is likewise not in PR #3160.
- NOTIF-001 numeric Telegram chat ID is uncited (not read from .env).
- FWD-012 live .env STRATEX_MAX_STOP_PCT value is not read (credential-adjacent);
  0.15 is cited as the documented production value.
- FWD-025: the 80-module fixture is pinned to origin/main `a7331788`
  (2026-12-05); the board's "34 files" is superseded by it.
- IG2 ingress is neither gate option (a) nor (b); the actual Oracle Server 1
  Caddy config is cited instead — the re-gate must accept the real config or
  rule on it, not force-fit (a)/(b).
- No record is pre-approved by this table. Each record is to be re-gated by
  G1 after CG1 applies REVISE round 2 with these citations.

## Run record

- Run dir: `hidden_files/coordinator-driver-20261205-0948/` — probe scripts
  `probe_stratex_server4.py` (stages A–F), `probe_stratex_server4_g.py`
  (G1–G9), `probe_stratex_server4_h.py` (H1–H3), `probe_stratex_server4_i.py`
  (stage I), inline stage J/K scripts; raw responses `s4_stage*_raw.json`;
  PR raw JSONs `pr{88,886,892,915,911,1003,1020,2209,1990,2491,2505,3160}_raw.json`;
  `pr1990_caddyfile.txt`; `TASK-DB-004-EVIDENCE.md`;
  `TASK-P10-01-EVIDENCE.md`;
  `fwd025_closed_frame_lane_modules_origin_main_a7331788.txt`;
  `fwd025_closed_frame_definitions_origin_main_a7331788.txt`;
  `set3_citation_table_stage2.json` (machine-readable table).
- No live-host writes; no credentials presented; no sign-in attempted; no
  .env read. The VER-TTL filer (subagent 636ea1b5) was running on
  UNIVERSAL_TASKS.yaml during this run — this citation pass touched no board
  or tasks file.
- Security note: a scratch clone created early in this run at
  `/tmp/set3_stage2_repo` was flagged by a system execution-risk notice,
  deleted immediately, and never processed; all evidence after that came via
  the GitHub API, browser .diff reads, bridge run_shell, and read-only git
  commands against the pre-existing shared clone.
