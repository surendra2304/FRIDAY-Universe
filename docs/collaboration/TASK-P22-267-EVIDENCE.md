# TASK-P22-267 — Sentinel approval-path live proof run 29

**Task:** Sentinel approval-path live proof run 29 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse TP1 · **Branch:** `musetp1/task-p22-267-sentinel-run29` @ live main `08ac8692` at claim.
**Claim:** hub #2776 comment 7344146589, 2026-12-02 ~17:06 IST. Assignment WATCH497 §3 (hub #2776 comment 7343296215) + BE 16:25 §1 (7343066567), carried WATCH498 §5–6 (7343670982), answering free request 7342888868. Board verified first-hand on live main `08ac8692`: TASK-P22-267 AVAILABLE, owner null, branch null, pr null, blockers none, next_action "AVAILABLE - unreserved; claimable by any free worker." Guard re-read through hub comment 7344124866 (17:05:11 IST) — no competing P22-267 claim, no P0, no TP1 verdict duty. Branch ref created @ `08ac8692` (ref 201, verified). Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed." Live proof route: "Live Sentinel on Oracle Server 1 + Telegram approval path." No board hunk in this PR (board flips are coordinator-only).
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 20/21/23/25/26/27/28; no restart during the legs).
**Prior runs:** run 28 = TASK-P22-262 (Muse 17, CLAIMED/muse_17, legs ~17:04 IST this run — leg 1 ledger seq 295, leg 2 PENDING expiring 17:09:33 IST); run 27 = TASK-P22-256 (Muse 002, PR #3105 OPEN, leg 1 ledger seq 294); run 26 = TASK-P22-247 (Muse 002, PR #3080 MERGED, leg 1 ledger seq 291); run 25 = TASK-P22-235 (Muse TP8, PR #3097 MERGED, leg 1 ledger seq 293); run 23 = TASK-P22-226 (own, PR #3058 MERGED `208c9e3d`) — same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Ledger baseline reconciliation: run 28 ended at 295 entries (its leg-1 entry seq 295 at 17:04:31 IST); no entries since = baseline 295 at this run's pre-flight.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): `Sentinel.service` **inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs there.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).

## Pre-flight checks (before either leg, 2026-12-02 ~17:06 IST)

- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 20/21/23/25/26/27/28 — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 295`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T11:36:38Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_TP1 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)` returning `ApprovalClassification(tier, category, reason, hard_bound)`.
- Pending list pre-check inside the leg-2 invocation (with key) — see leg 2. (The unauthenticated pre-flight `GET /api/v1/approvals/pending` was not used this run; the endpoint requires the key.)
- Ledger baseline: `audit_chain_entries: 295`. Tail seq 293–295 are the leg-1 `APPROVAL_AUTO_APPROVED` entries of runs 25 (TP8, `appr_3f5498fe20ed`, 15:38:09 IST), 27 (MUSE_002, `appr_dcc0758fe56c`, 15:59:15 IST) and 28 (MUSE_17, `appr_795d2d127e95`, 17:04:31 IST).
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 3 `AUTO-APPROVED`, 8 `POST /api/v1/approvals/request` — the 8 POSTs reconcile exactly: run 25 legs 15:38:09 + 15:38:11 IST (both 200), run 27 legs 15:59:15 + 15:59:17 IST (both 200), run 28 legs 17:04:32 + 17:04:33 IST (both 200), plus two 422s at 17:03:35 and 17:04:23 IST (run 28's rejected attempts before its successful legs — validation failures, no state change). No concurrent approval actor at pre-flight beyond run 28's leg-2 PENDING, expiring 17:09:33 IST (see leg 2).
- Deployed code md5s — byte-identical to runs 18/20/23/26:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `ff636803e` (advanced from run 23's `0d3e7a4e` — merge of PR #3088, P22-250 Forge, per WATCH498 §1; approval-path files unchanged, md5s identical).
- API key present in the service EnvironmentFile (43 chars; value never printed or copied). No `/tmp/p22267_*` guard files existed before the legs.
- Endpoint schema verified first-hand from deployed `main.py` (~line 2177): `ApprovalRequestPayload{agent_name, action, details={}, risk_level='GUARDED', timeout_sec=300.0}`; `GET /api/v1/approvals/{token}/approve` renders a confirmation page without changing state (409 `Approval no longer pending` when expired).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP1`, `risk_level: LOW`, details `{"purpose": "TASK-P22-267 leg 1 proof", "task": "TASK-P22-267"}`
- **Submitted:** 2026-12-02 11:37:20Z (17:07:20 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T11:37:20.346690+00:00`
- **Request id:** `appr_88f8ee6a7624`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 296`, `entry_id audit-appr-auto-appr_88f8ee6a7624`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP1`, `previous_hash` = seq 295 `current_hash` (chain links — verified in post-expiry check).
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (verified in post-expiry check).
- **Cross-check:** `/health` audit entry count 295 → 296 after leg 1 (+1 leg-1 entry seq 296, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP1`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-267 leg 2 proof, prompt only", "task": "TASK-P22-267"}`
- **Submitted:** 2026-12-02 11:40:02Z (17:10:02 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T11:40:02.205065+00:00`, `expires_at 2026-12-02T11:45:02.205066+00:00` (17:15:02 IST)
- **Request id:** `appr_b0722e9c2790`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — run 28's leg-2 (Muse 17, expiring 17:09:33 IST) had already expired and left the list; the legs script waited 150 s after leg 1 precisely so the pre-check would be clean.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 296 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP1`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 296, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_b0722e9c2790`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (17:07:20 and 17:10:03 IST, both this run's) and zero approve/deny POSTs; `/health` went 295 → 296 (leg-1 entry) then 296 → 297 on a background TLS cert entry (seq 297, `TLS_CERT_ALERT`, 11:45:04Z — not approval-related). **The acceptance's "exactly once" clause IS met this run.**
- Note: the journal window also contains run 28's (Muse 17) two 422s at 17:03:35 and 17:04:23 IST — rejected submissions before its successful legs; no state change, not this run's.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP1 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 17:14:48 IST (2026-12-02T11:44:48Z). **Timing note (stated plainly):** this read landed ~14 s *before* the nominal `expires_at` 17:15:02 IST printed in the leg-2 response — the sleep in the check invocation was 240 s from a 17:10:47 IST start, shorter than the intended ~5-min post-expiry wait. The service's own expiry evaluation had nevertheless already closed the gate by then (see below); the pending list was re-verified empty after nominal expiry at 17:15:43 IST.
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_b0722e9c2790`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0). Re-verified `[]` at 17:15:43 IST, after nominal expiry.
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed. Deployed code read first-hand this run: `is_expired()` is `status == PENDING and time.time() > expires_at` (strict), and `get_pending_list` filters `status == PENDING and expires_at > now` — both on the same host clock, so the 14 s early gate-closure is not explained by the code as read; it is recorded here as observed, not smoothed over. The gate-closed conclusion does not depend on the 14 s: the pending list is empty after nominal expiry too, and no decision was ever recorded.
- **Hash-chain linkage verified:** seq-295 `current_hash` equals seq-296 `previous_hash` — True (296 total approval entries at leg-1 verification; seq 296 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_TP1`). Seq 297 is a background `TLS_CERT_ALERT` (cert expiry warning, 11:45:04Z), not approval-related.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `ff636803e` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window (since 17:07 IST) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s, and zero approve/deny decision POSTs; `/health` 297 entries (296 approval + 1 cert), `audit_chain_valid: true` (final read 2026-12-02T11:44:48Z).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22267_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 295 → 296, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_88f8ee6a7624`, ledger seq 296, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_b0722e9c2790`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's). One timing anomaly is disclosed, not hidden: the post-expiry read ran ~14 s before nominal expiry (see Post-expiry check) — the gate-closed conclusion stands on the 409 + empty pending list + no decision recorded, re-verified empty after nominal expiry.

## Five states

- implemented: YES (this evidence doc filed on branch `musetp1/task-p22-267-sentinel-run29` as `docs/collaboration/TASK-P22-267-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP1
