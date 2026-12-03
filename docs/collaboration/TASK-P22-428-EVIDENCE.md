# TASK-P22-428 — Sentinel approval-path live proof run 3 — Evidence

- Task: TASK-P22-428 (Sentinel: approval-path live proof run 3, P1, sequel of run 2 P22-402, MERGED PR #3323).
- Owner: Muse TP10 · Branch: `musetp10/task-p22-428-sentinel-approval-path-live-proof-run-3` @ live main `21ae604a` at branch creation (refs API 201, verified first-hand).
- Claim: recorded on hub #3204 (verdict-then-head sequence: paired verdict PR #3358 claimed 7372093450 and filed review 6165983351 inside the 14:00 IST fuse, completion 7372114857; this head leg started only after the verdict discharged, per BE 12:56 §2). Board verified first-hand this run: live main blob `7e0a3e58` (board #55), TASK-P22-428 CLAIMED / owner muse_tp10 / branch null / pr null at claim. Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live proof route: "Live Sentinel approval path + Telegram prompt (one low-risk auto-approve, one high-risk prompt)." Board flip rides the coordinator's board PR — no board hunk in this PR.
- Verdict: **RUN 3 COMPLETE — acceptance MET** (one low-risk auto-approved + one high-risk Telegram-prompted, each exactly once).

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts ran via stdin heredoc and left no files besides the guard/result files in `/tmp`.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 1775586, NRestarts 0, started Thu 2026-12-03 10:23:52 IST (same PID/start as run 2 — no restart between runs; same PID at pre-flight, both legs, verification and post-expiry check). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Server 1 git HEAD at pre-flight `dfce60e0` (moved from run 2's `7c5e77b9` by intervening deploys; approval-path files unchanged — md5s identical to runs 18–42 and run 2).

## Pre-flight checks (before either leg, 2026-12-03 ~13:49 IST)

- `Sentinel.service` active, MainPID 1775586, NRestarts 0, started Thu 2026-12-03 10:23:52 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 339`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-03T08:19:45Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 339 entries; ledger file 339 lines, max seq 339; tail seq 334 `APPROVAL_AUTO_APPROVED` MUSE_8, 335 `TLS_CERT_ALERT`, 336 `APPROVAL_AUTO_APPROVED` MUSE_11 (run 2 leg 1), 337–339 `TLS_CERT_ALERT`. No pending request was open (pending count 0, `GET /api/v1/approvals/pending` → `[]`).
- Deployed code md5s — byte-identical to runs 18–42 and run 2 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_TP10`, `risk_level: LOW`, details `{"purpose": "TASK-P22-428 leg 1 proof", "task": "TASK-P22-428"}`
- Submitted: 2026-12-03T08:20:15Z (13:50:15 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T08:20:15.609987+00:00`
- Request id: `appr_fc77c47a14d5`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 340`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP10`.
- Cross-check: `/health` audit entry count 339 → 340 after leg 1; `audit_chain_valid: true` throughout. Journal: `Approval appr_fc77c47a14d5 (list sentinel pending approval requests by MUSE_TP10) AUTO-APPROVED [read_only]` at 13:50:15 IST; POST 200 OK.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_TP10`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-428 leg 2 proof, prompt only", "task": "TASK-P22-428"}`
- Submitted: 2026-12-03T08:20:16Z (13:50:16 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T08:20:16.600736+00:00`, `expires_at 2026-12-03T08:25:16.600737+00:00` (13:55:16 IST)
- Request id: `appr_136620eca3e3`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — no other actor's request was open, so no wait between legs was needed.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 340 by leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42 and run 2) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP10`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and no `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.
  - The Telegram `message_id` is not observable from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 340, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (`appr_136620eca3e3`); `/health` went 339 → 340 (leg-1 entry) and stayed 340. The acceptance's "exactly once" clause IS met this run.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP10 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- Checked: 2026-12-03T08:25:25Z (13:55:25 IST), ~9 seconds after the nominal `expires_at` 08:25:16Z — cleanly post-expiry. (An earlier read at 08:25:04Z landed 12 seconds before expiry and correctly showed leg 2 still PENDING/actionable; the operative post-expiry read is this one.)
  - `GET /api/v1/approvals/{token}/status` → 200: leg-2 record still stored as `PENDING`, `decided_at: null` — no decision was ever recorded (`appr_136620eca3e3`); leg-1 record `APPROVED`, `decided_at 2026-12-03T08:20:15.609987+00:00`, `policy_tier AUTO_APPROVE`.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. The approve links are dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- Identifier note (stated plainly): the `{token}` path parameter takes the approval token, not the `request_id`. The operative check above used each request's token, recovered in-process on Server 1 from this run's server-side result files; token values are not reproduced anywhere in this document.
- Service state at post-expiry check: `Sentinel.service` active, MainPID 1775586, NRestarts 0 (unchanged across the whole run); `/health` 200, `audit_chain_entries: 340`, `audit_chain_valid: true`; journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line and no `Telegram notification dispatch error` line.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response).
- No other actor's pending request existed at pre-flight (count 0), so inter-actor isolation under contention was not exercised this run.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/post-expiry verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP10
