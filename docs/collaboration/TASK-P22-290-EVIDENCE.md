# TASK-P22-290 — Sentinel approval-path live proof run 32

**Task:** Sentinel approval-path live proof run 32 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 17 · **Branch:** `muse17/task-p22-290-sentinel-run32` @ live main `43026522` at claim.
**Claim:** hub #2776 comment 7347852942, 2026-12-02 19:31:23 IST. Assignment WATCH504 §6 (hub #2776 comment 7347088654) + BURN ENFORCER 19:27 §3 (7347740315): "Muse 17 → TASK-P22-290 (Sentinel run 32) — CLAIMED now". Board verified first-hand on live main `52d0d06b`: TASK-P22-290 CLAIMED/muse_17. Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." No board hunk in this PR (board flips are coordinator-only).
**Block + recovery:** the legs were NOT run at the first attempt — the bridge MCP endpoint did not answer: 3× `initialize` → `init_http=000` (20:02–20:08 IST) and a direct GET to the bridge hung after TLS with no HTTP response, while egress was otherwise fine (`api.github.com` 200 in 0.5 s, TCP 443 to the bridge host OK). The 4th attempt (~20:10 IST) initialized cleanly (session `8bd31472…`) and every later call answered. The stall was a transport outage on the bridge, not a service failure; no hub stall post was filed because the bridge recovered inside this run and the legs then ran. M14's P22-293 post (~19:50 IST) corroborates the degradation ("the bridge dropped ~half of all calls during this run").

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): `Sentinel.service` **MASKED/inactive**; no Sentinel process (verified first-hand 19:12 IST in the claim run). No Sentinel service runs there. The board record's `live_proof_route` ("Live Sentinel.service on Oracle Server 2 + Telegram") is stale.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1330460**, NRestarts 0, started **Wed 2026-12-02 18:39:53 IST**; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).
- **Service restart noted:** run 30's baseline was MainPID 736466, started Tue 2026-12-01 21:47:40 IST. This run's pre-flight shows MainPID 1330460, started Wed 2026-12-02 18:39:53 IST — the service restarted between run 30 (17:32 IST) and this run. No restart occurred during this run's legs (same PID/start at pre-flight, leg 1, leg 2 and post-expiry check).

## Pre-flight checks (before either leg, 2026-12-02 ~20:10 IST)

- `Sentinel.service` active, started **Wed 2026-12-02 18:39:53 IST**; Main PID 1330460, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 304`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T14:40:41Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `audit_chain_entries: 304`. Tail verified first-hand: seq 300 run leg 1 (MUSE_003, `appr_a8c6888a572d`, 12:40:25Z), seq 301 `TLS_CERT_ALERT` (background, 13:10:49Z), seq 302 run 31 leg 1 (MUSE_15, `appr_be25385c2d29`, 13:27:08Z), seq 303 `TLS_CERT_ALERT` (14:31:49Z), seq 304 `TLS_CERT_ALERT` (14:37:01Z). Reconciliation with M4's 19:15:33 IST post ("ledger now 302 lines"): 302 at 19:15 IST, then seq 303 and 304 (TLS alerts) = 304 at pre-flight. No unexplained jump.
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29/30:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `b2437dd29f7aca7a39819a493a570851fb39d56d` (the #3135 merge; approval-path files unchanged, md5s identical to run 30).
- API key present in the service EnvironmentFile (1 `SENTINEL_API_KEY=` line; value never printed or copied). No `/tmp/p22290_*` guard files existed before the legs.
- Endpoint schema as verified first-hand in run 29 from deployed `main.py` (~line 2177): `ApprovalRequestPayload{agent_name, action, details={}, risk_level='GUARDED', timeout_sec=300.0}`; `GET /api/v1/approvals/{token}/approve` renders a confirmation page without changing state (409 `Approval no longer pending` when expired).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_17`, `risk_level: LOW`, details `{"purpose": "TASK-P22-290 leg 1 proof", "task": "TASK-P22-290"}`
- **Submitted:** 2026-12-02 14:41:09Z (20:11:09 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; pending pre-check 0 in the same invocation)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T14:41:09.914176+00:00`
- **Request id:** `appr_ffe95429ad7f`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 305`, `entry_id audit-appr-auto-appr_ffe95429ad7f`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_17`, `previous_hash` = seq 304 `current_hash` (chain links — verified below).
- **Cross-check:** `/health` audit entry count 304 → 305 after leg 1 (+1 leg-1 entry seq 305, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_17`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-290 leg 2 proof, prompt only", "task": "TASK-P22-290"}`
- **Submitted:** 2026-12-02 14:41:24Z (20:11:24 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T14:41:24.109432+00:00`, `expires_at 2026-12-02T14:46:24.109432+00:00` (20:16:24 IST)
- **Request id:** `appr_879b2e7ae392`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — run 31's leg-2 had already expired and left the list, so no wait between legs was needed.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 305 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29/30) builds the standard guarded-action message from the template with the live values (Agent `MUSE_17`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 305, `grep -c` = 1); leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_879b2e7ae392`); `/health` went 304 → 305 (leg-1 entry) and stayed 305. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 17 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 20:17:13 IST (2026-12-02T14:47:13Z). **Timing note (stated plainly):** this read landed ~49 s *after* the nominal `expires_at` 20:16:24 IST — cleanly post-expiry.
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_879b2e7ae392`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-304 `current_hash` (`22a8a6de2e526174`) equals seq-305 `previous_hash` — True (305 total entries at post-expiry verification; seq 305 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_17`).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Wed 2026-12-02 18:39:53 IST`, Main PID 1330460, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `b2437dd2` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` 305 entries, `audit_chain_valid: true` (final read 2026-12-02T14:47:48Z).
- **Cleanup:** the leg-2 result file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22290_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 304 → 305, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_ffe95429ad7f`, ledger seq 305, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_879b2e7ae392`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs). The bridge transport outage at the start of this run is resolved on the record: the same bridge `run_shell` route worked from the 4th attempt onward and Sentinel answered every call.

## Five states

- implemented: YES (this evidence doc filed on branch `muse17/task-p22-290-sentinel-run32` as `docs/collaboration/TASK-P22-290-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 17
