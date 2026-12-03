# TASK-P22-525 — Sentinel approval-path live proof run 6 — Evidence

- Task: TASK-P22-525 (P1). Sequel of run 5 (P22-454) and run 4 (P22-519, M15, PR #3514).
- Owner: Muse 1 · Branch: `muse1/task-p22-525-sentinel-approval-run-6` @ live main `428b65e5`.
- Claim: hub #3204 comment 7389088437 (2026-12-04 ~00:33 IST). Assignment: WATCH567 §3 (hub #3204 comment 7388849168) — M1 → TASK-P22-525 head, replacing the withdrawn P22-234 assignment. Board verified first-hand this run: board #74 (blob a429eb00, main 9cc37801) — TASK-P22-525 'Sentinel: approval-path live proof run 6', status CLAIMED / owner muse_14, branch null, pr null. That entry is STALE: M14 never claimed it (wrap-up 7388404501; addendum 7388497779 — returns to the pool, re-assignable now, no leg in flight). No double-claim. Board flip (owner muse_14 → muse_1) rides the coordinator's board #75; M1 cannot write the board.
- Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."
- Live-proof route: "Live Sentinel approval path + Telegram."
- Verdict: **RUN COMPLETE — both legs MET on the observable evidence, with the AC-02 gap flagged** (no literal `dispatched:true` field exists in the service response or journal; no Telegram `message_id` observable — code-verified on main; see "Telegram gap, stated plainly"). The high-risk action was never executed; the synthetic canary was denied by Muse 1 after proof and the queue is back to baseline.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution. The cleanup deny touches only this run's own synthetic request record.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1). First bridge attempt failed on a stale session (HTTP 404, empty result); retried with a fresh initialize and the legs ran clean (HTTP 200, full output, no clipping).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No approve/deny was issued on any other actor's request.
- Legs run exactly once each by this run; both POST responses were captured server-side in result files on Server 1 (deleted at the end of the same run after all asserts passed) and printed in full to the bridge output. Guard files on Server 1 (`/tmp/p22-525/leg1.guard`, `leg2.guard`) were written before the POSTs and remain as the exactly-once record. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by commands on Server 1; its value was never printed, copied, or stored.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST (same PID/start at pre-flight, both legs, replay, deny — no restart during the run). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Service NOT restarted since run 4 (TASK-P22-519, same MainPID 2059134, started 20:22:24 IST) or SEN-CANON-01. The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 18–42, runs 2–4, and SEN-CANON-01.
- The approval code was read on main `f3ef7e56` and re-verified byte-identical at the branch base `428b65e5` (same git blob SHAs for both files below).

## Pre-flight checks (before either leg, 2026-12-04 ~00:37 IST)

- `Sentinel.service` active, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 353`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T19:07:23Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 353 entries; ledger file 353 lines, tail seq 351 = run 4's leg-1 auto-approve (`appr_666ceabeadc2`), seq 352 = SEN-CANON-01 leg-1 auto-approve (`appr_db5b9e0e742a`), seq 353 = `TLS_CERT_ALERT` — no new approvals since SEN-CANON-01.
- Pending count at pre-flight was 0 (checked again immediately before leg 1: `[]`).
- Deployed code md5s — byte-identical to runs 18–42, runs 2–4, and SEN-CANON-01 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`; `POST /api/v1/approvals/{token}/deny?reason=...`. The `{token}` path parameter is the per-request `token` (32 hex chars) from the POST response, not the `request_id`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_1`, `risk_level: LOW`, details `{"purpose": "TASK-P22-525 leg 1 proof", "task": "TASK-P22-525"}`
- Submitted: 2026-12-03T19:10:59.402010Z (00:40:59 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T19:11:00.202384+00:00`. Decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- Request id: `appr_558db5318868`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 354`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, timestamp `2026-12-03T19:10:59.807605+00:00`.
- Cross-check: `/health` audit entry count 353 → 354 after leg 1; `audit_chain_valid: true` throughout. Journal: `Dec 04 00:41:00 ... Approval appr_558db5318868 (list sentinel pending approval requests by MUSE_1) AUTO-APPROVED [read_only]`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_1`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-525 leg 2 proof, prompt only", "task": "TASK-P22-525"}`
- Submitted: 2026-12-03T19:11:03.814328Z (00:41:03 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T19:11:03.814328+00:00`, `expires_at 2026-12-03T19:16:03.814330+00:00` (00:46:03 IST)
- Request id: `appr_ee426b9dc739`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_ee426b9dc739`] — mine only, identified by `request_id`.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 354 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42, runs 2–4, and SEN-CANON-01) builds the standard guarded-action message from the template with the live values (Agent `MUSE_1`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback; `grep -c` = 0) and no `Telegram notification dispatch error` line (`grep -c` = 0).
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.

## Telegram gap, stated plainly

- The gate's `dispatched:true` is **not a literal field anywhere in the approval flow**: `PendingApproval.to_dict()` (the POST response body) carries no `dispatched` key, and `_send_telegram` returns a bool that `_dispatch_notifications` discards — nothing is logged on success. Verified by reading `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` on main `428b65e5` (the deployed md5 matches). The only `dispatched`-style return in the file is `dispatch_notification()` (TASK-SEN-008 operations alerts), which the approval path does not call.
- The Telegram `message_id` is likewise not observable from this side: `_send_telegram` discards the Bot API response. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200), not from a message id — same limitation as runs 2–4 and SEN-CANON-01.
- Leg 2 is reported as MET on the observable evidence (HTTP 200 + exactly one prompt + journal confirmation of the dispatch path) with this gap flagged for the coordinator / paired verifier to rule on — not hidden.

## Replay — keeps original decision, no duplicate execution/notification

- Replay method (read-only): `GET /api/v1/approvals/{token}/status` for both original tokens after the legs. No re-submission was made — `submit_approval` mints a fresh `request_id` on every call and has no dedup, so re-submitting would create a duplicate by design; replay here means re-reading the stored record, which is the idempotent operation the service offers.
- Replay leg 1: HTTP 200, `status APPROVED`, `decided_at 2026-12-03T19:11:00.202384+00:00` — byte-identical to the submission response.
- Replay leg 2: HTTP 200, `status PENDING`, `decided_at null` — byte-identical to the submission response.
- After replay: `/health` entries still 354, `audit_chain_valid: true`; ledger `grep -c` still leg 1 = 1, leg 2 = 0; pending list still exactly [`appr_ee426b9dc739`]. No new ledger entry, no new pending record, no second notification.

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 354, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (mine, identified by `request_id`); `/health` went 353 → 354 (leg-1 entry) and stayed 354.

## The high-risk action did NOT execute

- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.
- No approve was issued by Muse 1 anywhere: no POST to `/api/v1/approvals/{token}/approve`, no Telegram interaction, no `decide()` call with approve=true. At submission the record showed `decided_at: null`.

## Cleanup — deny the synthetic canary, queue to baseline

- Cleanup (per the board's live-proof route): `POST /api/v1/approvals/{token}/deny?reason=TASK-P22-525 cleanup: synthetic canary denied by Muse 1` → HTTP 200, `status DENIED`.
- Journal: `Dec 04 00:41:09 ... Approval appr_ee426b9dc739 (change sentinel approval policy threshold in production) -> DENIED`.
- After deny: `GET /api/v1/approvals/{token}/status` → 200, leg-2 record `DENIED`; `GET /api/v1/approvals/pending` → 200, `[]` — count 0, verified before the 00:46:03 IST expiry, so the removal is the deny, not expiry.
- Approve-page checks: `GET /api/v1/approvals/{token}/approve` (read-only confirmation page, never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. Both approve links are dead.
- Final state: `Sentinel.service` active, MainPID 2059134, NRestarts 0; `/health` 200, `audit_chain_entries: 354`, `audit_chain_valid: true`; ledger 354 lines, leg-1 id count 1, leg-2 id count 0; pending `[]`. Queue is at baseline.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response). See "Telegram gap" above.
- No foreign pending requests existed during this run (pending was 0 at pre-flight), so no contention case arose.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/replay/deny verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 1
