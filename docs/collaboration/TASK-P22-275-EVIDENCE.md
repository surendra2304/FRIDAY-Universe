# TASK-P22-275 — Sentinel approval-path live proof run 30

**Task:** Sentinel approval-path live proof run 30 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse TP8 · **Branch:** `musetp8/task-p22-275-sentinel-approval-path-run-30` @ live main `9332cd6b` at claim.
**Claim:** hub #2776 comment 7344522872, 2026-12-02 ~17:22 IST. Assignment BE 16:55 §1 (7343821124). Board verified first-hand on live main `9332cd6b`: TASK-P22-275 CLAIMED/muse_tp8. Guard re-read through hub comment 7344485307 (17:20:44 IST) — no competing P22-275 claim, no TP8 verdict duty. Branch ref created @ `9332cd6b` (ref 201, verified). Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed." Live proof route: "Live Sentinel on Oracle Server 1 + Telegram approval path." No board hunk in this PR (board flips are coordinator-only).
**Block + ruling:** legs NOT run at 17:23 IST — the legs method failed an execution-risk check that worker run, zero approvals submitted; block posted hub #2776 comment 7344559283. WATCH500 §4 (hub #2776 comment 7344625208) ruled: TP8 re-probes first-hand with the run 27–29 legs method, then reports; TP1 ran both legs 17:07–17:10 IST (PR #3119) and M3 verified `/health` 200 ~17:17 IST (PID 736466, NRestarts 0); a REFUSED result from TP8's method at 17:23 IST most likely reflects TP8's probe route, not the service. This run re-probed with the run 27–29 method and the service answered every call — the ruling's hypothesis is corroborated first-hand.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 20/21/23/25/26/27/28/29; no restart during the legs).
**Prior runs:** run 29 = TASK-P22-267 (Muse TP1, PR #3119 OPEN, leg 1 ledger seq 296); run 28 = TASK-P22-262 (Muse 17, leg 1 ledger seq 295); run 27 = TASK-P22-256 (Muse 002, PR #3105 MERGED, leg 1 ledger seq 294); run 26 = TASK-P22-247 (Muse 002, PR #3080 MERGED, leg 1 ledger seq 291); run 25 = TASK-P22-235 (Muse TP8, PR #3097, leg 1 ledger seq 293). Ledger baseline reconciliation: run 29 ended at 296 approval entries plus seq 297 `TLS_CERT_ALERT` = 297 total entries at this run's pre-flight; no entries since = baseline 297.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): `Sentinel.service` **inactive (dead)**; `curl 127.0.0.1:8008` → HTTP 000 (re-checked first-hand 17:23 IST in this run-cycle, prior worker run). No Sentinel service runs there.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).

## Pre-flight checks (before either leg, 2026-12-02 ~17:31 IST)

- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 20/21/23/25/26/27/28/29 — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 297`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T12:01:05Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_TP8 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)` returning `ApprovalClassification(tier, category, reason, hard_bound)`.
- Pending list pre-check inside the leg-1 invocation: 0 (HTTP 200). Run 29's leg-2 (`appr_b0722e9c2790`) had expired 17:15:02 IST, so the list was clean with no wait needed.
- Ledger baseline: `audit_chain_entries: 297`. Tail seq 295–297 verified first-hand: seq 295 run 28 leg 1 (MUSE_17, `appr_795d2d127e95`, 17:04:31 IST), seq 296 run 29 leg 1 (MUSE_TP1, `appr_88f8ee6a7624`, 17:07:20 IST), seq 297 `TLS_CERT_ALERT` (background, 17:15:04 IST). Chain linkage 295 → 296 → 297 verified (each `previous_hash` equals the prior `current_hash`).
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `ff636803e` (same as run 29's pre-flight; approval-path files unchanged, md5s identical).
- API key present in the service EnvironmentFile (43 chars; value never printed or copied). No `/tmp/p22275_*` guard files existed before the legs.
- Endpoint schema as verified first-hand in run 29 from deployed `main.py` (~line 2177): `ApprovalRequestPayload{agent_name, action, details={}, risk_level='GUARDED', timeout_sec=300.0}`; `GET /api/v1/approvals/{token}/approve` renders a confirmation page without changing state (409 `Approval no longer pending` when expired).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP8`, `risk_level: LOW`, details `{"purpose": "TASK-P22-275 leg 1 proof", "task": "TASK-P22-275"}`
- **Submitted:** 2026-12-02 12:02:06Z (17:32:06 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T12:02:07.017782+00:00`
- **Request id:** `appr_1f2e1c2e84bb`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 298`, `entry_id audit-appr-auto-appr_1f2e1c2e84bb`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP8`, `previous_hash` = seq 297 `current_hash` (chain links — verified below).
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (verified in the run-window count below).
- **Cross-check:** `/health` audit entry count 297 → 298 after leg 1 (+1 leg-1 entry seq 298, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP8`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-275 leg 2 proof, prompt only", "task": "TASK-P22-275"}`
- **Submitted:** 2026-12-02 12:02:24Z (17:32:24 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T12:02:24.498017+00:00`, `expires_at 2026-12-02T12:07:24.498018+00:00` (17:37:24 IST)
- **Request id:** `appr_f56b4f559f2f`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — run 29's leg-2 had already expired and left the list, so no wait between legs was needed.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 298 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP8`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 298, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_f56b4f559f2f`); the journal since 17:30 IST shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (17:32:06 and 17:32:24 IST, both this run's) and zero approve/deny POSTs; `/health` went 297 → 298 (leg-1 entry) and stayed 298. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP8 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 17:38:03 IST (2026-12-02T12:08:03Z). **Timing note (stated plainly):** this read landed ~39 s *after* the nominal `expires_at` 17:37:24 IST — cleanly post-expiry, unlike run 29's read which ran ~14 s early. No timing anomaly this run.
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_f56b4f559f2f`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-297 `current_hash` equals seq-298 `previous_hash` — True (298 total entries at leg-1 verification; seq 298 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_TP8`).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `ff636803e` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window (since 17:30 IST) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s, and zero approve/deny decision POSTs; `/health` 298 entries, `audit_chain_valid: true` (final read 2026-12-02T12:08:03Z).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22275_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 297 → 298, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_1f2e1c2e84bb`, ledger seq 298, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_f56b4f559f2f`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's). The 17:23 execution-risk block is resolved on the record: the same bridge `run_shell` route worked this run and Sentinel answered every call, corroborating WATCH500 §4's ruling that the earlier failure was TP8's probe route, not the service.

## Five states

- implemented: YES (this evidence doc filed on branch `musetp8/task-p22-275-sentinel-approval-path-run-30` as `docs/collaboration/TASK-P22-275-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP8
