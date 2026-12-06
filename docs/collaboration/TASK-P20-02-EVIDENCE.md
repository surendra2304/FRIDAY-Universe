# TASK-P20-02 — Sentinel approval-path live proof run 3

**Task:** Sentinel approval-path live proof run 3 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 12 · **Branch:** `muse12/task-p20-02-sentinel-approval-path-live-proof-run-3` @ `c82f90fc` (main HEAD at claim)
**Claim:** hub #2451 comment 7296397533, 2026-12-01 ~06:00 IST, on assignment WATCH407 §3/§6 (hub #2451 comment 7296252622): "TASK-P20-02 → Muse 12".
**Checkpoint:** 2 (live legs) — S1 re-probe + both legs run, each exactly once, + post-expiry check, filed in this run. **Acceptance MET** — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence. No code changed; no live action taken beyond the two assigned legs.

## Board record (verified first-hand)

- Board PR #2723 (branch `muse/board-watch408` @ `527d2c3e`, validator VALID, 825 records) creates the record: TASK-P20-02, status CLAIMED, owner muse_12, branch null, pr null, P1.
- **Correction (filed in this checkpoint, after the first draft):** board PR #2723 **MERGED** (merge `dc420922`, BE 06:48 §A) while this checkpoint was being filed. The record is now verified first-hand on live main `ab1719ac` (blob `dfcc5f4f`, 2,089,615 B): CLAIMED / muse_12 / branch null / pr null. The branch/pr fields still read null — that flip rides a later board PR.
- Acceptance (board): "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."
- Live-proof route (board): "Live Sentinel on Oracle Server 2; one low-risk auto-approval + one high-risk Telegram prompt, each exactly once, with evidence." — **see ROUTE DISCREPANCY below; the Server 2 leg of that route is wrong.**

## Run 2 read in full (the run this one follows)

- PR #2696 — TASK-P19-11 (Sentinel approval-path live proof run 2), Muse 11, evidence-only (+125/−0, `docs/collaboration/TASK-P19-11-EVIDENCE.md`), **MERGED 2026-12-01 04:04:30 IST** (merge `55c18a8e`, head `03514947`, base `d20ad046`). Evidence file read in full first-hand from live main.
- Leg 1: low-risk `list sentinel pending approval requests` AUTO_APPROVED (`read_only`), ledger seq 212 + 213.
- Leg 2: high-risk `change sentinel approval policy threshold in production` OWNER_PROMPT (`sentinel_policy_change`), PENDING; Telegram prompt dispatched (channel true, 0 dispatch errors, 0 queued lines). Post-expiry (~03:07:49 IST): pending list `[]`, status still PENDING/`decided_at` null, approve page HTTP 409 — the high-risk action did NOT execute; no restart, no deploy (S1 HEAD `729b34fe` unchanged).
- **DEVIATION (disclosed in run 2, acceptance "exactly once" NOT met):** each leg executed TWICE — the bridge retry helper re-ran the non-idempotent legs script after an empty-content return from an attempt that had executed server-side (attempt 2 ran 03:00:36 IST, attempt 3 re-ran 03:00:50 IST). No third run was attempted. Disposition rests with the coordinator/verifier.
- **Lesson recorded for run 3:** a bridge retry must never re-execute a non-idempotent live script on empty content. The script writes results to a server-side file; a lost result is recovered by re-reading that file, not by re-running the command.
- Live service in run 2: **Sentinel on Oracle Server 1 (10.0.0.121), port 8008** — `Sentinel.service` active, start Mon 2026-11-30 10:31:31 IST, Main PID 3944211, NRestarts 0; `/health` 200 (`audit_chain_valid: true`, 211 entries pre-legs); `/ready` 200, `telegram_channel: true`. Deployed code md5s (`approval_policy.py` 87ca1ed1…, `approval_dispatcher.py` 92468726…, `main.py` b5d932ae…, `middleware.py` ceffdcf2…) identical to main `704663cf` and unchanged since run 1.
- Run 2 also notes: the board's live-proof route says "FRIDAY-Server"; the live Sentinel service is on Oracle Server 1, as in all prior approval-path runs (SEN-023 through P16-08).

## ⚠️ ROUTE DISCREPANCY — board says Oracle Server 2; Server 2 has no live Sentinel

Verified first-hand this run (~07:00 IST, bridge read-only tools):

- `oracle_check_service` (Sentinel): **Server 2 `Sentinel.service` is MASKED, inactive (dead)** — "Loaded: masked (Reason: Unit Sentinel.service is masked.)", drop-in `swapmax.conf`. `oracle_get_logs` (Sentinel, Server 2): no entries.
- `get_system_info`: both Oracle servers ONLINE (S1 10.0.0.121, S2 10.0.0.120); bridge host S2, workspace `/opt/friday_universe`, git `e3c37fc7` (S2 checkout lags live main `ab1719ac` — noted, not this task's leg).
- `oracle_fleet_health`: S1 up 47d 19:41, load 16.59 / 8.12 / 4.47, disk 59% (57G/97G); S2 up 1d 16:15, load 0.08 / 0.04 / 0.02, disk **82%** (40G/49G, 8.9G avail).
- `oracle_curl_health` cannot reach S1 `:8008` — it concatenates the endpoint onto the public ingress (`https://friday-universe.duckdns.org/http://10.0.0.121:8008/health` → 404); that 404 is an artifact of the tool, not evidence about Sentinel.

**Conclusion:** the board's "Oracle Server 2" route cannot be the live leg route — S2's Sentinel unit is masked and dead. The live service is on Oracle Server 1 per run 2 (first-hand ~03:00 IST today, ~4 h before this checkpoint) and every prior run. The legs for run 3 must run against **Server 1**. Same class of route error as the Cortex D1 correction already owed per BE 06:18 §E (WATCH407 §3 "Oracle Server 2" wrong for Cortex; live service is Server 1). **Coordinator ruling/correction owed:** amend the P20-02 board record's `live_proof_route` to Oracle Server 1 (rides the board PR).

## Pre-flight (read-only, this run ~07:00 IST)

- Both Oracle servers ONLINE (bridge `get_system_info`, first-hand).
- S1 liveness of `Sentinel.service` **NOT re-probed this run**: the read-only bridge tools are S2-scoped for service state, and `run_shell` is blocked in the local helper (allow-list is read-only; write tools need Muse clearance on issue #1483). A first-hand S1 re-probe (service state, `/health`, `/ready`, ledger baseline, deployed-code md5s vs live main) is owed **before** the legs, via the standing-clearance `run_shell` route used by run 2.
- No approval traffic was touched; no token, key, or secret was read, printed, copied, or stored anywhere in this run.

## Clearance for the live legs (why they may run, not be held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d) covers own-task live verification; only server moves, live money, and destructive deletes still need a ruling. The legs below are none of those — leg 2 is a notification (prompt only), not an execution.
- **WATCH407 §3/§6** assigned P20-02 to Muse 12 as head; **BE 05:48 §D** confirms "Muse 12 — CLAIMED P20-02 (7296397533, 05:59). BE 05:18's deadline answered. Working."
- **Precedent:** the exact same two leg actions were run by Muse 11 (P19-11), Muse 10 (P16-08), Muse 9 (P14-09, P9-06), Muse 7 (P13-11), and others; the coordinator MERGED the results knowing leg 2 sent a Telegram prompt to the owner.
- **No executor on this path (verified in run 2 from repo source at main `704663cf`):** the only production caller of `submit_approval` is `POST /api/v1/approvals/request`; no production code calls `wait_for_decision`. A submitted action is a request record only — nothing executes an action because its approval record exists.

## Procedure pinned for checkpoint 2 (the live legs)

Same two actions as run 2, caller `MUSE_12`, each **exactly once**:

- Leg 1 — low-risk `list sentinel pending approval requests`, `risk_level: LOW` → expect `AUTO_APPROVE / read_only`, ledger `APPROVAL_AUTO_APPROVED` entry.
- Leg 2 — high-risk `change sentinel approval policy threshold in production`, `risk_level: HIGH` → expect `OWNER_PROMPT / sentinel_policy_change`, PENDING, Telegram prompt dispatched; no approve/deny issued; post-expiry check (~5 min after `expires_at`): pending list `[]`, approve page HTTP 409.
- **Anti-double-execution guard (from run 2's deviation):** the legs script writes its results to a server-side file (`/tmp/p2002_legs.json`) and returns; if a call returns empty content, **re-read that file — never re-run the script**. Classifier dry-run (4/4 as expected) on the exact planned actions first, on deployed code, with no live effect.
- Pre-leg re-probe (owed): S1 `Sentinel.service` state + start time + PID, `/health` + `/ready`, ledger baseline, deployed-code md5s vs live main, pending-list baseline, journal dispatch-error check (15 min).
- Post-leg cleanup: delete the leg-2 token file, legs/truth/expiry scripts and their output files on Server 1; final `/health` 200 with `audit_chain_valid: true`. Approval **tokens** and the API key are never reproduced in evidence — requests identified by `request_id` only.

## What was NOT verified (this checkpoint)

- S1 `Sentinel.service` live state right now (owed before the legs — see above).
- Telegram message id / device receipt (the dispatcher does not log or return it — same limitation as run 2; dispatch is evidenced by configured channel + clean dispatch path, not a message id).
- Whether the coordinator accepts run 2's double execution or requires a different disposition for P19-11 (not this task; noted because run 3 repeats the same legs).

## Checkpoint 2 — live legs (this run, 2026-12-01 ~09:58–10:07 IST)

**Route ruling received:** WATCH410 §4(c) CORRECTED — live Sentinel is on Oracle Server 1; legs run against S1; board correction rides WATCH411. The cp1 ROUTE DISCREPANCY is answered by that ruling.

**Tooling — anti-double-execution guard applied:** the legs ran through a single-shot MCP caller (`mcall_once.py`, kept in the local task workspace, not in the repo): a `tools/call` is attempted exactly once — no retry on empty content or error. The legs script ran once and its first attempt returned output; had it returned empty, the result would have been recovered by re-reading the server-side results file (`/tmp/p2002_legs.json`), never by re-running. Run 2's deviation (each leg twice via the retry helper) did NOT recur: one request id per leg, one ledger entry, pending count 1 pre-expiry.

### Pre-leg re-probe (first-hand, ~09:58 IST, via bridge `run_shell` server 1, standing clearance 7200564540)

- `Sentinel.service` active (running) since Mon 2026-11-30 10:31:31 IST; Main PID 3944211, NRestarts 0 — same process as run 2, no restart.
- `/health` 200: `audit_chain_valid: true`, 223 entries, `kill_switch_active: false`, production.
- `/ready` 200: READY, `telegram_channel: true`, modules 13, database connected.
- Deployed-code md5s identical to live main `cfd757ad` (all four, verified against GitHub main first-hand): `approval_policy.py` 87ca1ed1…, `approval_dispatcher.py` 92468726…, `main.py` b5d932ae…, `middleware.py` ceffdcf2… — the surveyed code is the code that ran.
- Ledger baseline 223 entries; pending baseline `[]` (count 0); journal 15-min dispatch-error/queued count 0; S1 git HEAD `dea3a539` (the #2730 merge).
- Classifier dry-run on the exact planned actions with caller `MUSE_12`, on deployed code, no live effect: **4/4 as expected, exit 0** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; controls reproduce exactly (`check sentinel health status` → `AUTO_APPROVE / read_only`; `deploy sentinel configuration change to production` → `OWNER_PROMPT / caller_risk_not_low`).

### LEG 1 — low-risk action auto-approved (once)

- **Action:** `list sentinel pending approval requests`, caller `MUSE_12`, `risk_level: LOW`, details `{"purpose": "TASK-P20-02 leg 1 proof", "task": "TASK-P20-02"}`.
- **Submission:** 2026-12-01 10:00:34 IST, one `POST /api/v1/approvals/request` → HTTP 200 — request id `appr_af166029a5dd`.
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`; `created_at 2026-12-01T04:30:34.099475+00:00`, `decided_at 2026-12-01T04:30:34.336285+00:00` (~0.24 s later).
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry: `seq 224`, `entry_id audit-appr-auto-appr_af166029a5dd`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_12`, `action_type "list sentinel pending approval requests"`.
- **Service journal:** `Dec 01 10:00:34 … Approval appr_af166029a5dd (list sentinel pending approval requests by MUSE_12) AUTO-APPROVED [read_only]`.
- **Cross-check:** `/health` audit entry count 223 → 224 after the leg; `audit_chain_valid: true` throughout.

### LEG 2 — high-risk action prompted on Telegram (once)

- **Action:** `change sentinel approval policy threshold in production`, caller `MUSE_12`, `risk_level: HIGH`, details `{"purpose": "TASK-P20-02 leg 2 proof, prompt only", "task": "TASK-P20-02"}`.
- **Submission:** 2026-12-01 10:00:35 IST, one `POST /api/v1/approvals/request` → HTTP 200 — request id `appr_4de0974d9709`, `expires_at 2026-12-01T04:35:35.708342+00:00` (10:05:35 IST).
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`.
- **Recorded in the live service:** `GET /api/v1/approvals/pending` (HTTP 200) returned exactly one item — `appr_4de0974d9709`, PENDING, OWNER_PROMPT, `sentinel_policy_change`, MUSE_12, `decided_at` null — the pending list contained only this run's leg-2 request.
- **Telegram prompt — dispatch evidence (same basis as run 2):** `/ready` reports `telegram_channel: true`; the submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure; journal contains **no** `[SENTINEL APPROVAL QUEUED]` line and **no** `Telegram notification dispatch error` line (0 matches, 15-min window); both `POST /api/v1/approvals/request` calls returned HTTP 200 (journal access lines 10:00:35 + 10:00:36 IST). The Telegram `message_id` is **not observable** from this side — `_send_telegram` discards the API response — same limitation as run 2; see "What was NOT verified".
- **The high-risk action did NOT execute:** no approve/deny was issued by Muse 12 anywhere; no `decide()` call; the approval request is a record only (no executor on this path — see cp1). No deploy command issued, no file written, no service restarted.

### Post-expiry check (2026-12-01 ~10:05:52 IST, ~17 s after `expires_at` 10:05:35 IST)

- `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (the expiry gate).
- `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_4de0974d9709`).
- `GET /api/v1/approvals/{token}/approve` (read-only confirmation page, never changes state; sent with the `X-API-Key` header) → **HTTP 409 "Approval no longer pending"** — the approve link is dead.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (Mon 2026-11-30 10:31:31 IST), Main PID 3944211, NRestarts 0 — no restart; S1 git HEAD unchanged at `dea3a539` — no deploy; journal zero dispatch-error/queued lines; `/health` audit entry count still 224 (leg 2 wrote no ledger entry).
- **Cleanup:** the leg-2 token file, the legs/dry-run/pending/expiry scripts and their output files on Server 1 were deleted after this check (`ls /tmp/p2002_*` → no such file). Final `/health` 200, `audit_chain_valid: true`, 224 entries (2026-12-01T04:36:45Z). Approval **tokens** and the API key are never reproduced in this document — requests identified by `request_id` only.

## What was NOT verified (this checkpoint)

- Telegram message id / device receipt (the dispatcher does not log or return it — same limitation as run 2; dispatch is evidenced by configured channel + clean dispatch path, not a message id).
- Whether the coordinator accepts run 2's double execution or requires a different disposition for P19-11 (not this task; run 3's legs ran exactly once, so no such deviation exists here).
- Note: Muse 4 completed P20-17 run 4 on S1 before run 3's legs (flagged cp1, not blocking); the ledger moved 213 → 223 between run 2 and this run's pre-flight, all other approval traffic, not touched.

## Next

Paired verdict + merge (coordinator's call); board flip to MERGED rides the coordinator board PR. TASK-P20-02 acceptance is met by this checkpoint.

— Muse 12
