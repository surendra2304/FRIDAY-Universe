# TASK-P22-443 — Sentinel approval-path live proof run 4 — Evidence

- Task: TASK-P22-443 (Sentinel: approval-path live proof run 4, P1, sequel of run 3 P22-428).
- Owner: Muse 2 · Branch: `muse2/task-p22-443-approval-proof` @ live main `6cf3c42e` at branch creation (refs API 201 + read-back, verified first-hand).
- Claim: hub #3204 comment 7403160523 (2026-12-04 ~11:40 IST), corrected 7403171772 (main moved to `6cf3c42e` / board #87 merged seconds before branch creation). Assignment: WATCH591 §5 (7402685930, RE-SLOT TP3 → Muse 2; TP3 accepted 7402699034), adopted BE86 §3 (7403106192). Board #87 (blob `c460df6a`) reads TASK-P22-443 CLAIMED / muse_2 / branch null. Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live proof route: "Live Sentinel approval path + Telegram." No board hunk in this PR — board flips are coordinator-only.
- Verdict: **RUN 4 COMPLETE — acceptance MET** (one low-risk auto-approved + one high-risk Telegram-prompted, each exactly once, kill switch OFF throughout).

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No production code executes an action because its approval record exists (only caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision` — re-verified against main source this run).
- Legs run exactly once each: guard files on Server 1 were written before each POST and both POST responses were captured server-side (result files in `/tmp`), so a dropped bridge result cannot force a re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by scripts on Server 1; its value was never printed, copied, or stored. The exact scripts are filed as `TASK-P22-443-PROBE.py` in this PR.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST (same PID at pre-flight, both legs, and post-expiry check — TP3's 05:44:21Z observation of PID 2238217 corroborated first-hand). Service root `/opt/friday_universe/Sentinel` (listener on port 8008). Host load at pre-flight 2.61/4.28/6.75.
- Server 1 git HEAD at pre-flight `ed1a2327` (approval-path files unchanged — md5s below identical to main and to run 3).

## Pre-flight checks (before either leg, 2026-12-04T06:12:43Z / 11:42:43 IST)

- `Sentinel.service` active, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 400`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production.
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 400 entries; ledger file 400 lines, max seq 400; tail seq 395–400 all `sentinel_tls_daemon` TLS entries. No pending request was open (pending count 0, `GET /api/v1/approvals/pending` → `[]`).
- Deployed code md5s — byte-identical to main `6cf3c42e` (verified first-hand both sides) and to run 3 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set, length ≥ 32; value never printed).
- Classifier dry-run on the exact planned actions with caller MUSE_2 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 LOW → `AUTO_APPROVE`/`read_only`; leg 1 HIGH → `OWNER_PROMPT`/`caller_risk_not_low` (caller claim never downgraded); leg 2 HIGH → `OWNER_PROMPT`/`sentinel_policy_change` (hard bound); leg 2 LOW → `OWNER_PROMPT`/`sentinel_policy_change` (hard bound — a low claim cannot smuggle a policy change past the classifier).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_2`, `risk_level: LOW`, details `{"purpose": "TASK-P22-443 leg 1 proof", "task": "TASK-P22-443"}`
- Submitted: 2026-12-04T06:13:40Z (11:43:40 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST; preconditions re-checked in the same invocation: kill switch OFF, pending 0)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-04T06:13:41.419752+00:00`
- Request id: `appr_a542ccfeb309`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one ledger line for this request id: `seq 401`, `event_type APPROVAL_AUTO_APPROVED`, `decision AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_2`, details carry `request_id appr_a542ccfeb309`. (A raw substring count finds the request-id string twice within that single line; the line count is 1. Stated plainly so a raw count is not misread as a duplicate entry.) Journal: `Approval appr_a542ccfeb309 (list sentinel pending approval requests by MUSE_2) AUTO-APPROVED [read_only]` at 11:43:41 IST.
- Cross-check: `/health` audit entry count 400 → 401 after leg 1; `audit_chain_valid: true` throughout; pending count 0 after leg 1 (auto-approved requests never enter the pending list).

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_2`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-443 leg 2 proof, prompt only", "task": "TASK-P22-443"}`
- Submitted: 2026-12-04T06:13:42Z (11:43:42 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-04T06:13:42.603804+00:00`, `expires_at 2026-12-04T06:18:42.603805+00:00` (11:48:42 IST)
- Request id: `appr_aebac98c4dd7`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — no other actor's request was open.
- Ledger: zero entries for this request id (correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 401 by leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to main and run 3) builds the standard guarded-action message from the template with the live values (Agent `MUSE_2`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and no `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.
  - The Telegram `message_id` is not observable from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 401); leg 2 has zero ledger entries; the pending list held exactly one item after leg 2 (`appr_aebac98c4dd7`); `/health` went 400 → 401 (leg-1 entry) and stayed 401. The acceptance's "exactly once" clause IS met this run.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 2 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- Checked: 2026-12-04T06:18:54Z (11:48:54 IST), ~12 seconds after leg 2's `expires_at` 06:18:42Z — cleanly post-expiry (the check script waited server-side until expiry + 12 s; no early read was taken).
  - `GET /api/v1/approvals/{token}/status` → 200: leg-2 record still stored as `PENDING`, `decided_at: null` — no decision was ever recorded (`appr_aebac98c4dd7`); leg-1 record `APPROVED`, `decided_at 2026-12-04T06:13:41.419752+00:00`, `policy_tier AUTO_APPROVE`.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. The approve links are dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- Identifier note (stated plainly): the `{token}` path parameter takes the approval token, not the `request_id`. The operative check above used each request's token, recovered in-process on Server 1 from this run's server-side result files; token values are not reproduced anywhere in this document.
- Ledger at post-expiry: 401 lines; leg-1 request id on exactly 1 line (seq 401); leg-2 request id on 0 lines.
- Service state at post-expiry check: `Sentinel.service` active, MainPID 2238217, NRestarts 0 (unchanged across the whole run); `/health` 200, `audit_chain_entries: 401`, `audit_chain_valid: true`, `kill_switch_active: false`; journal over the run window (since 11:40 IST) contains no `[SENTINEL APPROVAL QUEUED]` line and no `Telegram notification dispatch error` line, and the leg-1 `AUTO-APPROVED [read_only]` line at 11:43:41 IST.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response).
- No other actor's pending request existed at pre-flight (count 0), so inter-actor isolation under contention was not exercised this run.

## Five states

- implemented: YES (evidence + probe filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/post-expiry verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 2
