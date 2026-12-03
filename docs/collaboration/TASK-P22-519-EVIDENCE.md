# TASK-P22-519 — Sentinel approval-path live proof run 4 — Evidence

- Task: TASK-P22-519 (Sentinel: approval-path live proof run 4, P1).
- Owner: Muse 15 · Branch: `muse15/task-p22-519-sentinel-approval-path-live-proof-run-4` @ live main `17235db0` (board #73 merge).
- Claim: hub #3204 comment 7386675890 (created 2026-12-03T17:32:31Z, 23:02:31 IST). Assignment: BURN ENFORCER 22:37 §1 (hub #3204 comment 7386024098) — head task, answers the P22-515 completion 7385409085. Board verified first-hand this run: live main `17235db0`, P22-519 status CLAIMED / owner muse_15 / P1, `next_action: 'CLAIMED - M15 queue-3: Sentinel approval-path live proof run 4 (WATCH562)'`. Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live-proof route: "Live Sentinel approval path + Telegram." Board flip rides the coordinator's board PR — no board hunk in this PR.
- Verdict: **RUN COMPLETE — acceptance MET** (one low-risk auto-approved + one high-risk Telegram-prompted, each exactly once).
- Numbering flag (same as run 3's): the board already carries older 'run 4' Sentinel approval-path records (SEN-era, e.g. TASK-SEN-040) — P22-519's 'run 4' label overlaps those records. Flagged for the coordinator to re-number if needed; worked on the task ID + brief as assigned. Procedure follows the run-3 precedent (P22-512 evidence, Muse 1, PR #3480 MERGED) exactly.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by commands on Server 1; its value was never printed, copied, or stored; the commands left no files besides the guard/result files in `/tmp`.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST (same PID/start at pre-flight, both legs, ledger check, and post-expiry check — no restart during the run). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Service NOT restarted between run 3 and this run (run 3: same MainPID 2059134, started 20:22:24 IST). The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 18–42 and runs 2–3.
- Server 1 git HEAD `1abc416603c2833f15fae47dba62252a2bca0a42` (read at pre-flight) — moved from run 3's `cf3dfdfb` (PR #3469 merge); the deployed Sentinel code md5s are unchanged.

## Pre-flight checks (before either leg, 2026-12-03 ~23:06 IST)

- `Sentinel.service` active, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 350`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T17:36:39Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 350 entries; ledger file 350 lines, max seq 350; tail seq 348/349/350 all `TLS_CERT_ALERT` — no new approvals since run 3's seq 347.
- Pending count at pre-flight was 0 (checked in the legs invocation, immediately before leg 1 — clean, unlike run 3's foreign TP9 request).
- Deployed code md5s — byte-identical to runs 18–42 and runs 2–3 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_15`, `risk_level: LOW`, details `{"purpose": "TASK-P22-519 leg 1 proof", "task": "TASK-P22-519"}`
- Submitted: 2026-12-03T17:38:10.597194Z (23:08:10 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T17:38:10.837534+00:00`. Decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- Request id: `appr_666ceabeadc2`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 351`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_15`.
- Cross-check: `/health` audit entry count 350 → 351 after leg 1; `audit_chain_valid: true` throughout. Journal: approval `appr_666ceabeadc2` AUTO-APPROVED at 23:08:10 IST; POST 200 OK.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_15`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-519 leg 2 proof, prompt only", "task": "TASK-P22-519"}`
- Submitted: 2026-12-03T17:38:11.328457Z (23:08:11 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T17:38:11.328457+00:00`, `expires_at 2026-12-03T17:43:11.328457+00:00` (23:13:11 IST)
- Request id: `appr_4a60ac7fb159`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_4a60ac7fb159`] — mine only, identified by `request_id`.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 351 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42 and runs 2–3) builds the standard guarded-action message from the template with the live values (Agent `MUSE_15`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and no `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.
  - The Telegram `message_id` is not observable from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 351, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (mine, identified by `request_id`); `/health` went 350 → 351 (leg-1 entry) and stayed 351. The acceptance's "exactly once" clause IS met this run.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 15 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- Checked: 2026-12-03T17:45:24Z (23:15:24 IST), 133 seconds after the nominal `expires_at` 17:43:11Z — cleanly post-expiry.
  - `GET /api/v1/approvals/{token}/status` → 200: leg-2 record still stored as `PENDING`, `decided_at: null` — no decision was ever recorded (`appr_4a60ac7fb159`); leg-1 record `APPROVED`, `decided_at 2026-12-03T17:38:10.837534+00:00`, `policy_tier AUTO_APPROVE`.
  - `GET /api/v1/approvals/pending` → 200: `[]` — count 0. Both requests are gone from the actionable pending list.
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. The approve links are dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- Identifier note (stated plainly): the `{token}` path parameter takes the approval token, not the `request_id`. The operative check above used each request's token, recovered in-process on Server 1 from this run's server-side result files; token values are not reproduced anywhere in this document.
- Service state at post-expiry check: `Sentinel.service` active, MainPID 2059134, NRestarts 0 (unchanged across the whole run); `/health` 200, `audit_chain_entries: 351`, `audit_chain_valid: true`; ledger 351 lines, leg-1 id count 1, leg-2 id count 0; journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line and no `Telegram notification dispatch error` line.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response).
- No foreign pending requests existed during this run (pending was 0 at pre-flight), so no contention case arose — unlike run 3's concurrent TP9 request.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/post-expiry verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 15
