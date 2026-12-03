# TASK-P22-542 — Sentinel approval-path live proof run 7 — Evidence

- Task: TASK-P22-542 (P1). Sequel of run 6 (P22-525, M1, PR #3524 MERGED `be6fb6c8`).
- Owner: Muse TP11 · Branch: `musetp11/task-p22-542-sentinel-approval-run-7` @ live main `bcbe3b5c`.
- Claim: hub #3204 comment 7393115803 (2026-12-04 ~03:09 IST). Assignment: WATCH571 §3 (hub #3204 comment 7391792390), claim owed per WATCH572 §3 + BE run 71 §2.
- Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."
- Live-proof route: "Live Sentinel on Oracle Server 2 + Telegram prompt evidence; kill switch stays OFF; evidence PR."
- Verdict: **RUN COMPLETE — both legs MET on the observable evidence, with the AC-02 gap flagged** (no literal `dispatched:true` field exists in the service response or journal; no Telegram `message_id` observable — code-verified on main; see "Telegram gap, stated plainly"). The high-risk action was never executed; the synthetic canary was denied by Muse TP11 after proof and the queue is back to baseline.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution. The cleanup deny touches only this run's own synthetic request record.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1), the same route as run 6.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No approve/deny was issued on any other actor's request.
- Legs run exactly once each by this run; both POST responses were captured server-side in result files on Server 1 (deleted at the end of the same run after all asserts passed) and printed in summary form to the bridge output. Guard files on Server 1 (`/tmp/p22-542/leg1.guard`, `leg2.guard`) were written before the POSTs and remain as the exactly-once record. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by commands on Server 1; its value was never printed, copied, or stored.

## Host deviation, stated plainly

- The board route names Oracle Server 2. This run executed on **Oracle Server 1**, because the live approval path lives there: S2's Sentinel has processed **zero** approvals (154 audit entries, recent tail all `TLS_CERT_ALERT`), while S1 carries the run 2–6 + SEN-CANON-01 chain (354 → 363) and is the host Muse TP4's P22-454 leg ran on at 03:06 IST, minutes before this run's pre-flight. Both hosts run byte-identical approval code (md5s below) and both report `telegram_channel: true`; only S1 has a proven live approval + dispatch history. The paired verifier should rule on whether a Server 2 leg is also owed — this run proves the path where it actually lives.
- S1 Sentinel **restarted** between run 6 and this run: MainPID 2238217, started Fri 2026-12-04 02:30:18 IST (run 6: MainPID 2059134, started Thu 2026-12-03 20:22:24 IST). NRestarts 0. The restart reason was not established from the journal window read; the deployed approval code did NOT change (all four md5s below are byte-identical to run 6).

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST (same PID/start at pre-flight, both legs, replay, deny — no restart during the run). Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Oracle Server 2: `Sentinel.service` active/running, MainPID 54284, NRestarts 0, started Fri 2026-12-04 00:24:44 IST; `/health` 200, 154 audit entries, `kill_switch_active: false`, `audit_chain_valid: true`; `/ready` 200, `telegram_channel: true`, `modules_active: 13`. No approval entries in its ledger tail.
- The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 18–42, runs 2–4, SEN-CANON-01, and run 6 — and to the main `bcbe3b5c` blobs (verified first-hand this run).
- The approval code was read on main `bcbe3b5c` (same git blob SHAs as the deployed files below).

## Pre-flight checks (before either leg, 2026-12-04 ~03:10 IST)

- `Sentinel.service` (Server 1) active, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 362`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T21:40:42Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 362 entries; ledger file 362 lines, tail seq 360–362 = `TLS_CERT_ALERT` (360, 361) + run-adjacent leg-1 auto-approve seq 362 (`appr_699782a50012`, MUSE_TP4, 03:06:42 IST — TP4's P22-454 leg, complete with deny before this run's pre-flight; no new approvals since).
- Pending count at pre-flight was 0 (checked immediately before leg 1: `[]`).
- Deployed code md5s — byte-identical to runs 18–42, runs 2–4, SEN-CANON-01, and run 6 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba (main blob `8c55456c`)
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83 (main blob `2d8f81ea`)
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd (main blob `97f4eddd`)
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21 (main blob `bc3d112d`)
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`; `POST /api/v1/approvals/{token}/deny?reason=...`. The `{token}` path parameter is the per-request `token` (32 hex chars) from the POST response, not the `request_id`.

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_TP11`, `risk_level: LOW`, details `{"purpose": "TASK-P22-542 leg 1 proof", "task": "TASK-P22-542"}`
- Submitted: 2026-12-03T21:42:39Z (03:12:39 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T21:42:40.023246+00:00`. Decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- Request id: `appr_d8e4b17f86a4`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 363`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, timestamp `2026-12-03T21:42:39.925819+00:00`.
- Cross-check: `/health` audit entry count 362 → 363 after leg 1; `audit_chain_valid: true` throughout. Journal: `Dec 04 03:12:40 ... Approval appr_d8e4b17f86a4 (list sentinel pending approval requests by MUSE_TP11) AUTO-APPROVED [read_only]`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_TP11`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-542 leg 2 proof, prompt only", "task": "TASK-P22-542"}`
- Submitted: 2026-12-03T21:42:40Z (03:12:40 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T21:42:40+00:00`, `expires_at 2026-12-03T21:47:40+00:00` (03:17:40 IST)
- Request id: `appr_17b9528f0d22`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_17b9528f0d22`] — mine only, identified by `request_id`.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 363 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42, runs 2–4, SEN-CANON-01, and run 6) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP11`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback; `grep -c` = 0) and no `Telegram notification dispatch error` line (`grep -c` = 0).
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.

## Telegram gap, stated plainly

- The gate's `dispatched:true` is **not a literal field anywhere in the approval flow**: `PendingApproval.to_dict()` (the POST response body) carries no `dispatched` key, and `_send_telegram` returns a bool that `_dispatch_notifications` discards — nothing is logged on success. Verified by reading `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` on main `bcbe3b5c` (the deployed md5 matches). The only `dispatched`-style return in the file is `dispatch_notification()` (TASK-SEN-008 operations alerts), which the approval path does not call.
- The Telegram `message_id` is likewise not observable from this side: `_send_telegram` discards the Bot API response. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200), not from a message id — same limitation as runs 2–6 and SEN-CANON-01.
- Leg 2 is reported as MET on the observable evidence (HTTP 200 + exactly one prompt + journal confirmation of the dispatch path) with this gap flagged for the coordinator / paired verifier to rule on — not hidden.

## Replay — keeps original decision, no duplicate execution/notification

- Replay method (read-only): `GET /api/v1/approvals/{token}/status` for both original tokens after the legs. No re-submission was made — `submit_approval` mints a fresh `request_id` on every call and has no dedup, so re-submitting would create a duplicate by design; replay here means re-reading the stored record, which is the idempotent operation the service offers.
- Replay leg 1: HTTP 200, `status APPROVED`, `decided_at 2026-12-03T21:42:40.023246+00:00` — byte-identical to the submission response.
- Replay leg 2: HTTP 200, `status PENDING`, `decided_at null` — byte-identical to the submission response.
- After replay: `/health` entries still 363, `audit_chain_valid: true`; ledger `grep -c` still leg 1 = 1, leg 2 = 0; pending list still exactly [`appr_17b9528f0d22`]. No new ledger entry, no new pending record, no second notification.

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 363, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (mine, identified by `request_id`); `/health` went 362 → 363 (leg-1 entry) and stayed 363.

## The high-risk action did NOT execute

- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.
- No approve was issued by Muse TP11 anywhere: no POST to `/api/v1/approvals/{token}/approve`, no Telegram interaction, no `decide()` call with approve=true. At submission the record showed `decided_at: null`.

## Cleanup — deny the synthetic canary, queue to baseline

- Cleanup (per the board's live-proof route): `POST /api/v1/approvals/{token}/deny?reason=TASK-P22-542 cleanup: synthetic canary denied by Muse TP11` → HTTP 200, `status DENIED`.
- Journal: `Dec 04 03:14:06 ... Approval appr_17b9528f0d22 (change sentinel approval policy threshold in production) -> DENIED`.
- After deny: `GET /api/v1/approvals/{token}/status` → 200, leg-2 record `DENIED`; `GET /api/v1/approvals/pending` → 200, `[]` — count 0, verified before the 03:17:40 IST expiry, so the removal is the deny, not expiry.
- Approve-page checks: `GET /api/v1/approvals/{token}/approve` (read-only confirmation page, never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. Both approve links are dead.
- Final state: `Sentinel.service` active, MainPID 2238217, NRestarts 0; `/health` 200, `audit_chain_entries: 363`, `audit_chain_valid: true`; ledger 363 lines, leg-1 id count 1, leg-2 id count 0; pending `[]`. Queue is at baseline.

## What was NOT verified

- Telegram delivery to Surendra's client is asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200); the Telegram `message_id` is not observable from this side (`_send_telegram` discards the API response). See "Telegram gap" above.
- No foreign pending requests existed during this run (pending was 0 at pre-flight), so no contention case arose.
- The S1 Sentinel restart at 02:30:18 IST (between run 6 and this run) — reason not established from the journal window read; code md5s unchanged, so no code change rides it.
- Whether a Server 2 leg is also owed — the board route names S2, this run proves the path on S1 where it lives; coordinator / paired verifier to rule.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live legs on Server 1 + ledger/journal/pending/replay/deny verification first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: NO (no code change; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP11
