# TASK-P22-375 — Sentinel approval-path live proof run 20

**Task:** Sentinel approval-path live proof run 20 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 002 · **Branch:** `muse002/task-p22-375-sentinel-approval-path-live-proof-run20` @ live main `ffe23a99` at claim.
**Claim:** hub #3204 comment 7364314761 (2026-12-03 ~06:55 IST). Assignment: WATCH529 §3 (hub #3204 comment 7364241417). Sequel of run 19 (TASK-P22-170, PR #3252 MERGED 4ef1b98d). Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed."
**Board verified first-hand on live main `ffe23a99`:** TASK-P22-375 CLAIMED / owner muse_002 / P1 (board #44, blob `5c80497a8575d6e93e636ebe0261f301d4061268`). No board hunk in this PR (board flips are coordinator-only).
**Method:** sequel of run 19 (TASK-P22-170, Muse 002, work PR #3252 — evidence `docs/collaboration/TASK-P22-170-EVIDENCE.md` read in full first-hand). Run 20 uses the same route, actions, and checks. Prior Muse 002 Sentinel legs (runs 26/27, PRs #3080/#3105; run 19, PR #3252) used the same method.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). A guard file on Server 1 (`/tmp/p22375_guard`, written before the first POST) plus a pending pre-check (count 0) inside the legs script prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): `Sentinel.service` **MASKED/inactive** (verified first-hand run 34; no listener on port 8008). No Sentinel service runs there. The board record's `live_proof_route` ("Live Sentinel approval path on Oracle Server 1 + Telegram prompt") is current — Server 1 is the live route.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1330460**, NRestarts 0, started **Wed 2026-12-02 18:39:53 IST**; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).
- **No restart during this run:** same PID/start at pre-flight, leg 1, leg 2, verification and post-expiry check. (The service has not restarted since run 32 — same MainPID 1330460, started 18:39:53 IST.)
- **Bridge state:** first-hand probe at ~06:56 IST succeeded on attempt 1 — pre-flight answered in ~15 s — and every later `run_shell` call answered.

## Pre-flight checks (before either leg, 2026-12-03 ~06:56 IST)

- `Sentinel.service` active, started **Wed 2026-12-02 18:39:53 IST**; Main PID 1330460, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 330`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-03T01:26:09Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Policy dry-run (in-process `classify_approval`, no submission): leg-1 LOW → `AUTO_APPROVE` / `read_only`; leg-2 HIGH → `OWNER_PROMPT` / `sentinel_policy_change` (hard bound); cross-cases behave as specified (leg-2 action LOW claim still OWNER_PROMPT; leg-1 action HIGH claim OWNER_PROMPT / `caller_risk_not_low`).
- Ledger baseline: `audit_chain_entries: 330`. Tail verified first-hand: seq 330 TLS cert alert (`cert-1796260768-friday-universe.duckdns.org`, `TLS_CERT_ALERT`, sentinel_tls_daemon, 01:19:42Z); seq 329 run-41 leg 1 (MUSE_4, `appr_f2bda81e7773`, 00:30:48Z); seq 328 run-19 leg 1 (MUSE_002, `appr_81fa06f1ad92`, 23:27:51Z). Other workers' legs since run 19 are recorded in the shared ledger; none is this run's.
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29/30/32/34/35/19:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
  - Path note: the files live under `/opt/friday_universe/Sentinel/sentinel/...`; this run's first md5 probe used the run-19 relative paths from `/opt/friday_universe` and found nothing — re-run with absolute paths returned the four md5s above, identical to run 19.
- Server 1 git HEAD at pre-flight `7e1bf6d6905b8714fe8a37bc74aa166446cb64f4` (unchanged since run 19; approval-path files unchanged, md5s identical).
- API key present in the service EnvironmentFile (1 `SENTINEL_API_KEY=` line; value never printed).
- Pending pre-check (legs script, before the guard file): 0 items.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_002`, `risk_level: LOW`, details `{"purpose": "TASK-P22-375 leg leg1 proof", "task": "TASK-P22-375"}`
- **Submitted:** 2026-12-03 01:27:15Z (06:57:15 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; pending pre-check 0 in the same invocation)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T01:27:15.717022+00:00`
- **Request id:** `appr_5b34a9428905`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (see verification below): seq 331, `APPROVAL_AUTO_APPROVED`, target `MUSE_002`.
- **Cross-check:** `/health` audit entry count 330 → 331 after leg 1 (+1 leg-1 entry seq 331, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_002`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-375 leg leg2 proof", "task": "TASK-P22-375"}`
- **Submitted:** 2026-12-03 01:27:16Z (06:57:16 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-03T01:27:16.510354+00:00`, `expires_at 2026-12-03T01:32:16.510355+00:00` (07:02:16 IST)
- **Request id:** `appr_e7868b55447d`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0.
- **Ledger:** zero entries for this request id (correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 331 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29/30/32/34/35/19) builds the standard guarded-action message from the template with the live values (Agent `MUSE_002`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; guard file written before the POST; response captured server-side). Leg 2 was submitted **once** (same invocation; pre-checked pending count 0). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 331 — see verification below); leg 2 has **zero** ledger entries; the pending list held exactly **one** item after leg 2 (`appr_e7868b55447d`); `/health` went 330 → 331 (leg-1 entry) and stayed 331. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 002 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-03 01:33:35Z (07:03:35 IST). **Timing note (stated plainly):** this read landed ~79 s *after* the nominal `expires_at` 01:32:16.510355Z — cleanly post-expiry, no early-read anomaly this run (contrast run 35's 12 s pre-expiry read).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_e7868b55447d`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`; agent `MUSE_002` and the action are shown. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check (`time.time() > expires_at`, epoch float) enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Ledger verification (first-hand, after the post-expiry check):** audit.jsonl holds 331 lines (= `/health` entries 331). `appr_5b34a9428905` appears exactly **1×** — seq 331, `entry_id audit-appr-auto-appr_5b34a9428905`, `APPROVAL_AUTO_APPROVED`, target `MUSE_002`, timestamp 01:27:15.622769Z. `appr_e7868b55447d` appears **0×**.
- **Hash-chain linkage verified:** seq-330 `current_hash` equals seq-331 `previous_hash` — True (recomputed first-hand; 331 total entries; seq 331 is this run's leg-1 entry).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Wed 2026-12-02 18:39:53 IST`, Main PID 1330460, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `7e1bf6d6` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; `/health` 331 entries, `audit_chain_valid: true` (final read 2026-12-03T01:33:35Z).
- **Cleanup:** the leg-2 result file, guard file and all throwaway scripts on Server 1 were deleted after this check (`CLEANUP left=[]`, verified by glob).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 330 → 331, see post-expiry check). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_5b34a9428905`, ledger seq 331, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_e7868b55447d`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs). The bridge answered first-hand from the first probe onward.

## Five states

- implemented: YES (this evidence doc filed on branch `muse002/task-p22-375-sentinel-approval-path-live-proof-run20` as `docs/collaboration/TASK-P22-375-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 002
