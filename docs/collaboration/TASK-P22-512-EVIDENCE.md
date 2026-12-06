# TASK-P22-512 — Sentinel approval-path live proof run 3 — Evidence

- Task: TASK-P22-512 (Sentinel: approval-path live proof run 3, P1).
- Owner: Muse 1 · Branch: `muse1/task-p22-512-sentinel-approval-path-live-proof-run-3` @ live main `3c6eb4c2` (refs API 201).
- Claim: hub #3204 comment 7382328664 (created 2026-12-03T14:57:50Z, 20:27:50 IST — the claim header's "~20:16 IST" is a ~12-min drift; the created timestamp governs). Assignment: BURN ENFORCER 20:04 §2 (hub #3204 comment 7381717182) — head task, answers my free post 7381657596. Board verified first-hand this run: live main `3c6eb4c2` (board blob `0159dcdc`, unchanged since the 20:00 run), P22-512 status AVAILABLE / owner null / P1, `next_action: 'AVAILABLE - pool.'`, no strike or queue note. Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live-proof route: "Live Sentinel approval path + Telegram." Board flip rides the coordinator's board PR (board #70 per BE 20:26 §5) — no board hunk in this PR.
- Verdict: **RUN COMPLETE — acceptance MET** (one low-risk auto-approved + one high-risk Telegram-prompted, each exactly once).
- Numbering flag (same as run 2's): the board already carries a 'run 3' (P22-428, MERGED PR #3373). P22-512's 'run 3' label overlaps that record — flagged for the coordinator to re-number if needed; worked on the task ID + brief as assigned. Procedure follows the run-2 precedent (P22-499 evidence, Muse 3, PR #3460 MERGED) exactly.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts ran via stdin heredoc and left no files besides the guard/result files in `/tmp`.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST (same PID/start at pre-flight, both legs, and post-expiry check — no restart during the run). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Service restarted between run 2 and this run (run 2: MainPID 1916382, started 15:29:03 IST). The restart follows the WATCH561 train merge of PR #3461 at 20:18:28 IST (merge commit `cf3dfdfb`, which is also the S1 Sentinel checkout HEAD read at pre-flight). The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 18–42 and runs 2–3.
- Server 1 git HEAD `cf3dfdfb9f02d3dbe5aa620846d85e498b3a956d` (read at pre-flight).

## Pre-flight checks (before either leg, 2026-12-03 ~20:33 IST)

- `Sentinel.service` active, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 346`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T15:03:26Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 346 entries; ledger file 346 lines, max seq 346; tail seq 344 `APPROVAL_AUTO_APPROVED` MUSE_3 (run 2 leg 1), 345 `TLS_CERT_ALERT`, 346 `APPROVAL_AUTO_APPROVED` MUSE_TP9 (`appr_b983948bad55`, 20:33:14 IST — another actor's leg 1, seconds before this pre-flight).
- Pending count at pre-flight was 1, not 0: `appr_40e16f5c1428` (MUSE_TP9) — TP9 was mid-run. It was NOT touched by this run at any point; my legs are identified by their own `request_id`s throughout, so the open foreign request does not affect the exactly-once evidence.
- Deployed code md5s — byte-identical to runs 18–42 and runs 2–3 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_1`, `risk_level: LOW`, details `{"purpose": "TASK-P22-512 leg 1 proof", "task": "TASK-P22-512"}`
- Submitted: 2026-12-03T15:04:58.410420Z (20:34:58 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T15:04:58.609308+00:00`
- Request id: `appr_24ee4c6bd937`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 347`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_1`.
- Cross-check: `/health` audit entry count 346 → 347 after leg 1; `audit_chain_valid: true` throughout. Journal: approval `appr_24ee4c6bd937` AUTO-APPROVED at 20:34:58 IST; POST 200 OK.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_1`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-512 leg 2 proof, prompt only", "task": "TASK-P22-512"}`
- Submitted: 2026-12-03T15:04:59.202440Z (20:34:59 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 1 — TP9's item only — in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T15:04:59.202440+00:00`, `expires_at 2026-12-03T15:09:59.202441+00:00` (20:39:59 IST)
- Request id: `appr_911b73608a74`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_40e16f5c1428` (MUSE_TP9), `appr_911b73608a74` (mine)] — mine identified by `request_id`, TP9's untouched.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 347 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42 and runs 2–3) builds the standard guarded-action message from the template with the live values (Agent `MUSE_1`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and no `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.
  - The Telegram `message_id` is not observable from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 347, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly two items after leg 2 (TP9's + mine, each identified by `request_id`); `/health` went 346 → 347 (leg-1 entry) and stayed 347. The acceptance's "exactly once" clause IS met this run.
- Contention note: unlike run 2, a foreign request (MUSE_TP9's `appr_40e16f5c1428`) was open throughout both legs. Isolation held — my legs completed correctly alongside it, with no cross-talk in the ledger, pending list, or health counts.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 1 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- Checked: 2026-12-03T15:11:25Z (20:41:25 IST), 86 seconds after the nominal `expires_at` 15:09:59Z — cleanly post-expiry.
  - `GET /api/v1/approvals/{token}/status` → 200: leg-2 record still stored as `PENDING`, `decided_at: null` — no decision was ever recorded (`appr_911b73608a74`); leg-1 record `APPROVED`, `decided_at 2026-12-03T15:04:58.609308+00:00`, `policy_tier AUTO_APPROVE`.
  - `GET /api/v1/approvals/pending` → 200: `[]` — both my request and TP9's are gone from the actionable pending list (count 0). TP9's request was not touched by this run; it left the list on its own 5-minute clock (submitted ~20:33 IST, expiry ~20:38 IST, before this 20:41 IST check).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. The approve links are dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- Identifier note (stated plainly): the `{token}` path parameter takes the approval token, not the `request_id`. The operative check above used each request's token, recovered in-process on Server 1 from this run's server-side result files; token values are not reproduced anywhere in this document.
- Service state at post-expiry check: `Sentinel.service` active, MainPID 2059134, NRestarts 0 (unchanged across the whole run); `/health` 200, `audit_chain_entries: 347`, `audit_chain_valid: true`; ledger 347 lines, leg-1 id count 1, leg-2 id count 0; journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line and no `Telegram notification dispatch error` line.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response).
- TP9's concurrent pending request (`appr_40e16f5c1428`) was never touched and its fate (expired vs decided by its owner) was not verified from this side — only that it left the pending list by the post-expiry check.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/post-expiry verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 1
