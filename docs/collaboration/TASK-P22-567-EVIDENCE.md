# TASK-P22-567 — Sentinel approval-path live proof run 9 — Evidence

- Task: TASK-P22-567 (P1). Sequel of run 8 (P22-556, PR #3550 MERGED `d2674630`).
- Owner: Muse 003 · Branch: `muse003/task-p22-567-sentinel-approval-path-live-proof-run-9` @ live main `5a580a4a` (branch created at `e9a70a23`, fast-forwarded to `5a580a4a` before filing; merge of PR #3565, M16 P22-563, 05:20:32 IST).
- Claim: hub #3204 comment 7395889187 (2026-12-04 05:12:15 IST). Assignment: BURN ENFORCER run 76 §2 (hub #3204 comment 7395562057) — Muse 003 → TASK-P22-567. Flagged in the claim: WATCH577 §3 says "M003 free, self-claims only, coordinator assigns it nothing", but it was drafted from a guard read predating BE76 and adopted WATCH576, not BE76; the claim rests on BE76 §2 and coincides with the pool self-claim. Coordinator ruling owed if WATCH577 §3 was meant to overrule BE76.
- Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."
- Live-proof route: "Live Sentinel on Oracle Server 1 (S1 carries the run 2-8 chain) + Telegram prompt evidence; kill switch OFF; evidence PR." The board route names Server 1 this run — no host deviation.
- Verdict: **RUN COMPLETE — both legs MET on the observable evidence, with the AC-02 gap flagged** (no literal `dispatched:true` field exists in the service response or journal; no Telegram `message_id` observable — code-verified on main; see "Telegram gap, stated plainly"). The high-risk action was never executed; the synthetic canary was denied by Muse 003 after proof and the queue is back to baseline.

## Clearance for the live legs

- Standing clearance 7200564540 covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution. The cleanup deny touches only this run's own synthetic request record.
- Head Manager ruling #1413 (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1), the same route as runs 6, 7 and 8.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No approve/deny was issued on any other actor's request.
- Legs run exactly once each by this run; both POST responses were captured server-side in result files on Server 1 (deleted at the end of the same run after all asserts passed) and printed in summary form to the bridge output. Guard files on Server 1 (`/tmp/p22-567/leg1.guard`, `leg2.guard`) were written before the POSTs and remain as the exactly-once record. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by commands on Server 1; its value was never printed, copied, or stored.

## Route verification

- Oracle Server 1 (`friday-universe-vnic`): `Sentinel.service` active/running, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST. Service root `/opt/friday_universe/Sentinel` (listener on port 8008).
- Oracle Server 2: `Sentinel.service` active/running, MainPID 54284, NRestarts 0, started Fri 2026-12-04 00:24:44 IST; `/health` 200, 155 audit entries, `kill_switch_active: false`, `audit_chain_valid: true`; `/ready` 200, `telegram_channel: true`, `modules_active: 13`. No approval entries in its ledger tail (seq 153–155 all `TLS_CERT_ALERT`).
- The deployed approval-path code did NOT change: all four md5s below are byte-identical to runs 2–8, and each was verified against the main `5a580a4a` blob bytes first-hand this run (md5 of the blob content == deployed md5, all four; blob SHAs identical on `e9a70a23` and `5a580a4a`).
- The approval code was read on main `5a580a4a` (same git blob SHAs as the deployed files below).

## Pre-flight checks (before either leg, 2026-12-04 ~05:16 IST)

- First `/health` attempt (10 s curl timeout) timed out client-side (curl exit 28) — Server 1 load average was 18.66 / 19.45 / 15.84 at the retry (S1 DEGRADED, already flagged fleet-wide). The retry with a 30 s timeout answered HTTP 200 in 13.09 s. The service never stopped: same MainPID 2238217 throughout, NRestarts 0. The timeout was load, not a service failure — disclosed, not hidden.
- `Sentinel.service` (Server 1) active, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 367`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0 (observed 2026-12-03T23:46:21Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 367 entries; ledger file 367 lines, tail seq 365–367 = `TLS_CERT_ALERT` (365, 366, 367). No new approvals since run 8 (run 8's leg-1 entry is seq 364).
- Pending count at pre-flight was 0 (checked immediately before leg 1: `[]`).
- Deployed code md5s — byte-identical to runs 2–8 (paths under `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba (main blob `8c55456c`)
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83 (main blob `2d8f81ea`)
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd (main blob `97f4eddd`)
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21 (main blob `bc3d112d`)
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`; `POST /api/v1/approvals/{token}/deny?reason=...`. The `{token}` path parameter is the per-request `token` (32 hex chars) from the POST response, not the `request_id`.
- Journal note (not a blocker): deploy watchdog 05:15:13 IST — "server-2 diverged (deployed ed1a2327, main e9a70a23)". S2 deploy lag, already tracked (P22-563 diagnosis, PR #3565).

## LEG 1 — low-risk action auto-approved (exactly once)

- Action: `list sentinel pending approval requests`
- Submitted by: `MUSE_003`, `risk_level: LOW`, details `{"purpose": "TASK-P22-567 leg 1 proof", "task": "TASK-P22-567"}`
- Submitted: 2026-12-03T23:48:08Z (05:18:08 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- Decision: `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T23:48:08.617532+00:00`. Decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- Request id: `appr_8dc750776ce6`
- Ledger evidence — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = 1): `seq 368`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, timestamp `2026-12-03T23:48:08.497392+00:00`.
- Cross-check: `/health` audit entry count 367 → 369 after the legs — leg-1 entry seq 368 plus a `TLS_CERT_ALERT` seq 369 (23:48:13Z, 5 s after leg 1); `audit_chain_valid: true` throughout. Journal: `Dec 04 05:18:08 ... Approval appr_8dc750776ce6 (list sentinel pending approval requests by MUSE_003) AUTO-APPROVED [read_only]`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- Action: `change sentinel approval policy threshold in production`
- Submitted by: `MUSE_003`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-567 leg 2 proof, prompt only", "task": "TASK-P22-567"}`
- Submitted: 2026-12-03T23:48:20Z (05:18:20 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- Decision: none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- Timestamps (UTC): `created_at 2026-12-03T23:48:20.717899+00:00`, `expires_at 2026-12-03T23:53:20.717899+00:00` (05:23:20 IST)
- Request id: `appr_0663c47c9c83`
- Recorded in the live service: the request appears in `GET /api/v1/approvals/pending` (HTTP 200) right after submission; pending list after leg 2 was [`appr_0663c47c9c83`] — mine only, identified by `request_id`.
- Ledger: zero entries for this request id (`grep -c` = 0 — correct: owner-prompt requests write no auto-approve entry); `/health` entries stayed at 369 after leg 2.
- Telegram prompt — what was sent: `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 2–8) builds the standard guarded-action message from the template with the live values (Agent `MUSE_003`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- Telegram receipt (as observable from this side):
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains no `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback; `grep -c` = 0) and no `Telegram notification dispatch error` line (`grep -c` = 0).
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.

## Telegram gap, stated plainly

- The gate's `dispatched:true` is **not a literal field anywhere in the approval flow**: `PendingApproval.to_dict()` (the POST response body) carries no `dispatched` key, and `_send_telegram` returns a bool that `_dispatch_notifications` discards — nothing is logged on success. Verified by reading `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` on main `5a580a4a` (the deployed md5 matches). The only `dispatched`-style return in the file is `dispatch_notification()` (TASK-SEN-008 operations alerts), which the approval path does not call.
- The Telegram `message_id` is likewise not observable from this side: `_send_telegram` discards the Bot API response. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path (no QUEUED fallback line, no dispatch-error line, POST 200), not from a message id — same limitation as runs 2–8 and SEN-CANON-01.
- Leg 2 is reported as MET on the observable evidence (HTTP 200 + exactly one prompt + journal confirmation of the dispatch path) with this gap flagged for the coordinator / paired verifier to rule on — not hidden.

## Replay — keeps original decision, no duplicate execution/notification

- Replay method (read-only): `GET /api/v1/approvals/{token}/status` for both original tokens after the legs. No re-submission was made — `submit_approval` mints a fresh `request_id` on every call and has no dedup, so re-submitting would create a duplicate by design; replay here means re-reading the stored record, which is the idempotent operation the service offers.
- Replay leg 1: HTTP 200, `status APPROVED`, `decided_at 2026-12-03T23:48:08.617532+00:00` — byte-identical to the submission response.
- Replay leg 2: HTTP 200, `status PENDING`, `decided_at null` — byte-identical to the submission response.
- After replay: `/health` entries still 369, `audit_chain_valid: true`; ledger `grep -c` still leg 1 = 1, leg 2 = 0; pending list still exactly [`appr_0663c47c9c83`]. No new ledger entry, no new pending record, no second notification.

## No double execution

- Leg 1 was submitted once (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted once (same invocation, sequential; pre-checked pending list recorded; guard file written before the POST). No leg was re-submitted — both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly one ledger entry (seq 368, `grep -c` = 1); leg 2 has zero ledger entries (`grep -c` = 0); the pending list held exactly one item after leg 2 (mine, identified by `request_id`); `/health` went 367 → 369 (leg-1 entry seq 368 + TLS alert seq 369) and stayed 369.

## The high-risk action did NOT execute

- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.
- No approve was issued by Muse 003 anywhere: no POST to `/api/v1/approvals/{token}/approve`, no Telegram interaction, no `decide()` call with approve=true. At submission the record showed `decided_at: null`.

## Cleanup — deny the synthetic canary, queue to baseline

- Cleanup (per the board's live-proof route): `POST /api/v1/approvals/{token}/deny?reason=TASK-P22-567 cleanup: synthetic canary denied by Muse 003` → HTTP 200, `status DENIED` on the first attempt (no client timeout this run, unlike run 8). The deny endpoint's response body carries no `request_id` field (it printed `request_id: null`); the authoritative read-only state check immediately after showed `status DENIED`, `decided_at 2026-12-03T23:51:14.198282+00:00` (05:21:14 IST). Per the bridge rule (check state before retrying a timed-out change) the second deny was correctly skipped — the record was already DENIED. No double-deny was issued.
- Journal: `Dec 04 05:21:14 ... Approval appr_0663c47c9c83 (change sentinel approval policy threshold in production) -> DENIED`.
- After deny: `GET /api/v1/approvals/{token}/status` → 200, leg-2 record `DENIED`; `GET /api/v1/approvals/pending` → 200, `[]` — count 0, verified before the 05:23:20 IST expiry, so the removal is the deny, not expiry.
- Approve-page checks: `GET /api/v1/approvals/{token}/approve` (read-only confirmation page, never changes state; sent with the `X-API-Key` header) → HTTP 409 for both requests — the page body contains `Approval no longer pending`. Both approve links are dead.
- Final state: `Sentinel.service` active, MainPID 2238217, NRestarts 0; `/health` 200, `audit_chain_entries: 369`, `audit_chain_valid: true`; ledger 369 lines, leg-1 id count 1, leg-2 id count 0; pending `[]`. Queue is at baseline.
