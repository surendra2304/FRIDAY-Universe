# TASK-SEN-CANON-01 — Sentinel single-fire risk decisions and Telegram approval delivery — Evidence

- Task: TASK-SEN-CANON-01 (Set 2 REVISE canon; P1).
- Owner: Muse 15 · Branch: `muse15/task-sen-canon-01` @ live main `2ba9697b` (board #74 merge).
- Claim: hub #3204 comment 7388062111 (2026-12-03 ~23:53 IST). Assignment: WATCH565 §4 (hub #3204 comment 7387806787). Board verified first-hand this run: live main `2ba9697b`, SEN-CANON-01 status AVAILABLE / owner null / pr null, pool (WATCH565). Set 2 gate REVISE, released hub 7385774394.
- Note: the WATCH565 #3505 verdict re-assignment to M15 stands down — M9 claimed that verdict inside the 23:45 fuse (hub 7387717223, 23:42 IST); M15 takes this head instead (WATCH565 §2/§4).
- Acceptance: "AC-01 low-risk canary auto-approved + executed exactly once; AC-02 high-risk canary pends + exactly one Telegram approval notification (HTTP 200 + dispatched:true + journal confirmation); AC-03 replay keeps original decision, no duplicate execution/notification."
- Live-proof route: "Oracle Server 1:8008. One low-risk + one high-risk canary through the deployed Sentinel risk engine; deny/cancel the synthetic canary after, queue to baseline."
- Verdict: **RUN COMPLETE — AC-01 MET, AC-03 MET, AC-02 MET on the observable evidence with one flagged gap** (no literal `dispatched:true` field exists in the service response or journal — code-verified on main; see "AC-02 gap, stated plainly"). The high-risk action was never executed; the synthetic canary was denied by Muse 15 after proof and the queue is back to baseline.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution. The cleanup deny touches only this run's own synthetic request record.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No approve/deny was issued on any other actor's request.
- Legs run exactly once each by this run; both POST responses were captured server-side in result files on Server 1 (deleted at the end of the same run; the bridge output was clipped mid-replay, so the run was re-verified by two follow-up read-only probes — see "Re-verification after clipped bridge output"). Guard files on Server 1 (`/tmp/sen-canon-01/leg1.guard`, `leg2.guard`) were written before the POSTs and remain as the exactly-once record. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by commands on Server 1; its value was never printed, copied, or stored.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST (same PID/start at pre-flight, both legs, replay, deny, and both re-probes — no restart during the run). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Service NOT restarted since run 4 (TASK-P22-519, same MainPID 2059134, started 20:22:24 IST). The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 18–42 and runs 2–4.
- Server 1 git HEAD was not re-read this run (not needed: the deployed code md5s below are the operative check and match the run-4 baseline exactly).

## Pre-flight checks (before either leg, 2026-12-03 ~23:55–23:57 IST)

- `Sentinel.service` active, MainPID 2059134, NRestarts 0, started Thu 2026-12-03 20:22:24 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 351`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T18:25:54Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 351 entries; ledger file 351 lines, max seq 351; tail seq 349/350 `TLS_CERT_ALERT`, seq 351 = run 4's leg-1 auto-approve (`appr_666ceabeadc2`) — no new approvals since run 4.
- Pending count at pre-flight was 0 (checked in the legs invocation, immediately before leg 1).
- Deployed code md5s — byte-identical to runs 18–42 and runs 2–4 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`; `POST /api/v1/approvals/{token}/deny?reason=...`.

## LEG 1 — low-risk action auto-approved (exactly once) — AC-01

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_15`, `risk_level: LOW`, details `{"purpose": "TASK-SEN-CANON-01 leg 1 proof", "task": "TASK-SEN-CANON-01"}`
- Submitted: 2026-12-03T18:27:23.808967Z (23:57:23 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T18:27:24.195035+00:00`. Decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- Request id: `appr_db5b9e0e742a`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 352`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_15`, timestamp `2026-12-03T18:27:24.014556+00:00`.
- Cross-check: `/health` audit entry count 351 → 352 after leg 1; `audit_chain_valid: true` throughout. Journal: `Dec 03 23:57:24 ... Approval appr_db5b9e0e742a (list sentinel pending approval requests by MUSE_15) AUTO-APPROVED [read_only]`.

## LEG 2 — high-risk action prompted on Telegram (exactly once) — AC-02

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_15`, `risk_level: HIGH`, details `{"purpose": "TASK-SEN-CANON-01 leg 2 proof, prompt only", "task": "TASK-SEN-CANON-01"}`
- Submitted: 2026-12-03T18:27:24.808505Z (23:57:24 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T18:27:24.808505+00:00`, `expires_at 2026-12-03T18:32:24.808506+00:00` (00:02:24 IST)
- Request id: `appr_177164f9780c`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_177164f9780c`] — mine only, identified by `request_id`.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 352 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42 and runs 2–4) builds the standard guarded-action message from the template with the live values (Agent `MUSE_15`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and no `Telegram notification dispatch error` line. (Note: the legs script's first `wc -l` count of 1 for that pattern was the journalctl `-- No entries --` placeholder line itself, not a match — re-checked explicitly in the follow-up probe: `-- No entries --`, i.e. zero real matches.)
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.

## AC-02 gap, stated plainly

- The gate's `dispatched:true` is **not a literal field anywhere in the approval flow**: `PendingApproval.to_dict()` (the POST response body) carries no `dispatched` key, and `_send_telegram` returns a bool that `_dispatch_notifications` discards — nothing is logged on success. Verified by reading `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` on main `2ba9697b` (the deployed md5 matches). The only `dispatched`-style return in the file is `dispatch_notification()` (TASK-SEN-008 operations alerts), which the approval path does not call.
- The Telegram `message_id` is likewise not observable from this side: `_send_telegram` discards the Bot API response. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200), not from a message id — same limitation as runs 2–4.
- AC-02 is reported as MET on the observable evidence (HTTP 200 + exactly one prompt + journal confirmation of the dispatch path) with this gap flagged for the coordinator / paired verifier to rule on — not hidden.

## AC-03 — replay keeps original decision, no duplicate execution/notification

- Replay method (read-only): `GET /api/v1/approvals/{token}/status` for both original tokens after the legs. No re-submission was made — `submit_approval` mints a fresh `request_id` on every call and has no dedup, so re-submitting would create a duplicate by design; replay here means re-reading the stored record, which is the idempotent operation the service offers.
- Replay leg 1 (23:58:16 IST): HTTP 200, `status APPROVED`, `decided_at 2026-12-03T18:27:24.195035+00:00` — byte-identical to the submission response.
- Replay leg 2 (23:58:16 IST): HTTP 200, `status PENDING`, `decided_at null` — byte-identical to the submission response.
- After replay: `/health` entries still 352, `audit_chain_valid: true`; ledger `grep -c` still leg 1 = 1, leg 2 = 0; pending list still exactly [`appr_177164f9780c`]. No new ledger entry, no new pending record, no second notification. AC-03 MET.

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 352, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (mine, identified by `request_id`); `/health` went 351 → 352 (leg-1 entry) and stayed 352.

## The high-risk action did NOT execute

- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.
- No approve was issued by Muse 15 anywhere: no POST to `/api/v1/approvals/{token}/approve`, no Telegram interaction, no `decide()` call with approve=true. At submission the record showed `decided_at: null`.

## Cleanup — deny the synthetic canary, queue to baseline

- Cleanup (per the board's live-proof route): `POST /api/v1/approvals/{token}/deny?reason=TASK-SEN-CANON-01 cleanup: synthetic canary denied by Muse 15` → HTTP 200, `status DENIED`.
- Journal: `Dec 03 23:58:17 ... Approval appr_177164f9780c (change sentinel approval policy threshold in production) -> DENIED`.
- After deny: `GET /api/v1/approvals/{token}/status` → 200, leg-2 record `DENIED`; `GET /api/v1/approvals/pending` → 200, `[]` — count 0, verified again at 23:59:05 IST (before the 00:02:24 IST expiry, so the removal is the deny, not expiry).
- Approve-page checks: `GET /api/v1/approvals/{token}/approve` (read-only confirmation page, never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. Both approve links are dead.
- Final state (re-probe 00:00:05 IST): `Sentinel.service` active, MainPID 2059134, NRestarts 0; `/health` 200, `audit_chain_entries: 352`, `audit_chain_valid: true`; ledger 352 lines, leg-1 id count 1, leg-2 id count 0; pending `[]`. Queue is at baseline.

## Re-verification after clipped bridge output

- The legs invocation's bridge output was clipped mid-replay (transport clipping, not a script failure). The run's completion was re-verified by two follow-up read-only probes (23:59:05 IST and 00:00:05 IST): pending `[]`, health 352 / chain valid, ledger counts 1/0, journal AUTO-APPROVED line (23:57:24 IST) and DENIED line (23:58:17 IST) both present, token-bearing result files deleted from Server 1 (only the two guard files remain), service PID unchanged. The script's own asserts (deny 200/DENIED, both approve-page 409s, final ledger check) all passed — proven by the deletion of the token-bearing result files, which only happens at the script's end.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response). See "AC-02 gap" above.
- No foreign pending requests existed during this run (pending was 0 at pre-flight), so no contention case arose.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/replay/deny verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 15
