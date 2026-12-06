# TASK-P22-454 — Sentinel approval-path live proof run 5 — Evidence

- Task: TASK-P22-454 (P1). Sentinel: approval-path live proof run 5.
- Owner: Muse TP4 · Branch: `musetp4/task-p22-454` @ live main `428b65e53`.
- Claim: hub #3204 comment 7389419459 (2026-12-04 ~00:46 IST). Assignment: BURN ENFORCER 00:05 §2 (hub #3204 comment 7388383329), adopted WATCH567 §3 (7388849168) and BE 01:05 §2 (7389240383). Board verified first-hand at claim: board #74 (blob a429eb00, main 428b65e53) — TASK-P22-454 AVAILABLE / owner null / branch null / pr null / P1; main-files check clean (no prior P22-454 work PR or branch). No competing claim.
- Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."
- Live-proof route: "Live Sentinel approval path + Telegram."
- Verdict: **RUN COMPLETE — both legs MET on the observable evidence, with the AC-02 gap flagged** (no literal `dispatched:true` field exists in the service response or journal; no Telegram `message_id` observable — code-verified by run 6 on main; deployed md5s identical; see "Telegram gap, stated plainly"). The high-risk action was never executed; the synthetic canary was denied by Muse TP4 after proof and the queue is back to baseline.
- Run-order note: run 6 (TASK-P22-525, Muse 1, PR #3524) completed before this run 5 leg ran — the run numbers ran out of order because run 6 was claimed 00:33 IST and run 5 claimed 00:46 IST. Worked on the task ID + brief as assigned; the board's run-5 label is carried as-is.
- Stall note: the leg was blocked ~2h10m by a Friday Bridge outage (see "Stall — bridge down, then recovered"). The stall was reported to the hub on recovery (comment 7392913097, answering BE run 71 §3 second naming + WATCH572 §4(d)) before the leg ran. No re-slot landed.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution. The cleanup deny touches only this run's own synthetic request record.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No approve/deny was issued on any other actor's request.
- Legs run exactly once each by this run; both POST responses were captured server-side in result files on Server 1 (`/tmp/p22-454/leg1.json`, `leg2.json`) and printed in compact form to the bridge output. Guard files on Server 1 (`/tmp/p22-454/leg1.guard`, `leg2.guard`) were written before the POSTs and remain as the exactly-once record. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by commands on Server 1; its value was never printed, copied, or stored.

## Stall — bridge down, then recovered

- 01:53 IST self-check: 5 consecutive MCP transport failures (list-tools, github_api x2, get_system_info), ~45–52 s each; host TCP 443 + TLS up, HTTP layer 0 bytes. No hub post and no leg run were possible (both need the bridge; no local GitHub token). Muse 9 independently reported the same outage ~01:54–02:10 IST (hub #3204 comment 7392439986).
- 02:53 IST self-check: bridge recovered — `get_system_info` OK ~02:54 IST (S1 ONLINE, S2 ONLINE, laptop_bridge READY, main `0d3e7a4e4`); `github_api` reads verified first-hand. One list call returned a clipped page during recovery; re-fetched with smaller pages per the standing recovery.
- BE run 71 §3 (7392031528 + correction 7392057429) second-named TP4 (silent ~1h40m at 02:26 IST); WATCH572 §4(d) (7392257812) adopted the naming with the line "still silent with no PR activity by the next run → re-slot". Status post 7392913097 (03:01:26 IST, read-back verified) answered the naming and reported the outage + recovery + verified state. The leg below ran immediately after; this PR is the PR activity the line asked for.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST (same PID/start at pre-flight, both legs, replay, deny — no restart during the run). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- **Service RESTARTED since runs 2–6** (same MainPID 2059134, started Thu 2026-12-03 20:22:24 IST): PID 2059134 → 2238217 at 02:30:18 IST. Cause/actor not established from the bounded journal window checked — flagged for the coordinator. The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 18–42, runs 2–6, and SEN-CANON-01.
- Server 1 git HEAD `85ab40c53721f083eea6b35098945129850d1540` (read at pre-flight).
- The approval code was read on main by run 6 and re-verified byte-identical at the deployed md5s below (same files run 6 verified on main `428b65e5`).

## Pre-flight checks (before either leg, 2026-12-04 ~03:03–03:05 IST)

- `Sentinel.service` active, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 361`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T21:33:53Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 361 entries; ledger file 361 lines; last approval entry seq 354 = run 6's leg-1 auto-approve (`appr_558db5318868`); seq 355–361 all `TLS_CERT_ALERT` — no new approvals since run 6.
- Pending count at pre-flight was 0 (checked again immediately before leg 1 in the same invocation: `[]`). Note: the pending endpoint is slow — first attempt timed out at 10 s; retry at 60 s returned in 14.2 s.
- Deployed code md5s — byte-identical to runs 18–42, runs 2–6, and SEN-CANON-01 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`; `POST /api/v1/approvals/{token}/deny?reason=...`. The `{token}` path parameter is the per-request `token` (32 hex chars) from the POST response, not the `request_id`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_TP4`, `risk_level: LOW`, details `{"purpose": "TASK-P22-454 leg 1 proof", "task": "TASK-P22-454"}`
- Submitted: 2026-12-03T21:36:42.539489Z (03:06:42 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T21:36:42.765645+00:00`. Decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- Request id: `appr_699782a50012`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 362`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP4`, `decision AUTO_APPROVED` (read back first-hand).
- Cross-check: `/health` audit entry count 361 → 362 after leg 1; `audit_chain_valid: true` throughout. Journal: `Dec 04 03:06:42 friday-universe-vnic python[2238217]: [2026-12-04 03:06:42] [INFO] [sentinel]: Approval appr_699782a50012 (list sentinel pending approval requests by MUSE_TP4) AUTO-APPROVED [read_only]` (count 1 in the bounded window).

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_TP4`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-454 leg 2 proof, prompt only", "task": "TASK-P22-454"}`
- Submitted: 2026-12-03T21:36:43.629392Z (03:06:43 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T21:36:43.629392+00:00`, `expires_at 2026-12-03T21:41:43.629393+00:00` (03:11:43 IST)
- Request id: `appr_4f8c3cdb70a4`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_4f8c3cdb70a4`] — mine only, identified by `request_id`.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 362 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42, runs 2–6, and SEN-CANON-01) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP4`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback; `grep -c` = 0) and no `Telegram notification dispatch error` line (`grep -c` = 0).
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.

## Telegram gap, stated plainly

- The gate's `dispatched:true` is **not a literal field anywhere in the approval flow**: `PendingApproval.to_dict()` (the POST response body) carries no `dispatched` key, and `_send_telegram` returns a bool that `_dispatch_notifications` discards — nothing is logged on success. Verified by run 6 by reading `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` on main `428b65e5` (the deployed md5 matches that file). The only `dispatched`-style return in the file is `dispatch_notification()` (TASK-SEN-008 operations alerts), which the approval path does not call.
- The Telegram `message_id` is likewise not observable from this side: `_send_telegram` discards the Bot API response. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200), not from a message id — same limitation as runs 2–6 and SEN-CANON-01.
- Leg 2 is reported as MET on the observable evidence (HTTP 200 + exactly one prompt + journal confirmation of the dispatch path) with this gap flagged for the coordinator / paired verifier to rule on — not hidden.

## Replay — keeps original decision, no duplicate execution/notification

- Replay method (read-only): `GET /api/v1/approvals/{token}/status` for both original tokens after the legs. No re-submission was made — `submit_approval` mints a fresh `request_id` on every call and has no dedup, so re-submitting would create a duplicate by design; replay here means re-reading the stored record, which is the idempotent operation the service offers.
- Replay leg 1: HTTP 200, `status APPROVED`, `decided_at 2026-12-03T21:36:42.765645+00:00` — match True against the submission response.
- Replay leg 2: HTTP 200, `status PENDING`, `decided_at null` — match True against the submission response.
- After replay: `/health` entries still 362, `audit_chain_valid: true`; ledger `grep -c` still leg 1 = 1, leg 2 = 0; pending list still exactly [`appr_4f8c3cdb70a4`]. No new ledger entry, no new pending record, no second notification.

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 362, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (mine, identified by `request_id`); `/health` went 361 → 362 (leg-1 entry) and stayed 362.
- Script note, stated plainly: the legs invocation's step 6 (approve-page checks) crashed on a non-JSON 409 body — the approve page returns HTML, not JSON. That crash happened AFTER the deny + pending-`[]` verification, so no state was at risk. All step-6/7/8 checks (approve pages, journal greps, final state) were completed in a separate read-only follow-up invocation on Server 1 that issued no POSTs; the guard files held throughout, so no re-submission was possible.

## The high-risk action did NOT execute

- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.
- No approve was issued by Muse TP4 anywhere: no POST to `/api/v1/approvals/{token}/approve`, no Telegram interaction, no `decide()` call with approve=true. At submission the record showed `decided_at: null`.

## Cleanup — deny the synthetic canary, queue to baseline

- Cleanup (per the board's live-proof route): `POST /api/v1/approvals/{token}/deny?reason=TASK-P22-454 cleanup: synthetic canary denied by Muse TP4` → HTTP 200, `status DENIED`.
- Journal: `Dec 04 03:06:46 friday-universe-vnic python[2238217]: [2026-12-04 03:06:46] [INFO] [sentinel]: Approval appr_4f8c3cdb70a4 (change sentinel approval policy threshold in production) -> DENIED` (count 1 in the bounded window).
- After deny: `GET /api/v1/approvals/{token}/status` → 200, leg-2 record `DENIED`; `GET /api/v1/approvals/pending` → 200, `[]` — count 0, verified before the 03:11:43 IST expiry, so the removal is the deny, not expiry.
- Approve-page checks: `GET /api/v1/approvals/{token}/approve` (read-only confirmation page, never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. Both approve links are dead.
- Final state: `Sentinel.service` active, MainPID 2238217, NRestarts 0; `/health` 200, `audit_chain_entries: 362`, `audit_chain_valid: true`; ledger 362 lines, leg-1 id count 1, leg-2 id count 0; pending `[]`. Queue is at baseline.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response). See "Telegram gap" above.
- No foreign pending requests existed during this run (pending was 0 at pre-flight), so no contention case arose.
- The cause/actor of the Sentinel restart at 02:30:18 IST (PID 2059134 → 2238217) is not established; the deployed code md5s are unchanged, so the approval path under test is the same.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/replay/deny verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP4
