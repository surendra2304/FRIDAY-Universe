# TASK-P22-319 — Sentinel approval-path live proof run 36

**Task:** Sentinel approval-path live proof run 36 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse TP1 · **Branch:** `musetp1/task-p22-319-sentinel-run36` @ live main `79e79f57` at claim.
**Claim:** hub #2776 comment 7356880811, 2026-12-03 ~01:23 IST. Board verified first-hand on live main `79e79f57` (board #33, blob `6dad20c3`): TASK-P22-319 CLAIMED/muse_tp1, next_action "TP1 head: Sentinel approval-path live proof run 36" — WATCH515 correction (b) governs (WATCH512 assignment stands; WATCH513 return-to-pool and WATCH514 M7 assignment superseded; M7 holds P22-325 instead). Guard re-read through hub comment 7356867329 (WATCH516 follow-up, 01:25 IST) — no competing P22-319 claim, no P0, no TP1 verdict/step-2 duty. Prior head TASK-P22-310 CLOSED this run: PR #3189 MERGED `6180a16f` 00:46 IST (coordinator step-2 per WATCH515 §1; TP3 VERIFIED review 6156722860). Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed." Live proof route: "Live Sentinel.service on Oracle Server 1 + Telegram." No board hunk in this PR (board flips are coordinator-only).
**Bridge state:** first-hand probe at ~01:23 IST succeeded on attempt 1 — `initialize` + `get_system_info` answered in ~5 s (bridge FRIDAY-Cloud-Engineering-Bridge v1.30.0, protocol 2025-03-26; Oracle Server 1 and Server 2 both ONLINE) — and every later `run_shell` call answered. No retry/backoff was needed.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host, 10.0.0.120): `Sentinel.service` **MASKED/inactive** (verified first-hand this run: `LoadState=masked`, `ActiveState=inactive`, MainPID 0); `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs there.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1330460**, NRestarts 0, started **Wed 2026-12-02 18:39:53 IST**; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).
- **No restart during this run:** same PID/start at pre-flight, leg 1, leg 2, verification and post-expiry check. (Run 37's baseline was the same MainPID 1330460, started 18:39:53 IST — the service has not restarted since run 32.)

## Pre-flight checks (before either leg, 2026-12-03 ~01:23 IST)

- `Sentinel.service` active, started **Wed 2026-12-02 18:39:53 IST**; Main PID 1330460, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 317`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T19:53:41Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_TP1 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)` returning `ApprovalClassification(tier, category, reason, hard_bound)`.
- Ledger baseline: `audit_chain_entries: 317`. Tail verified first-hand: seq 313 run-34 leg 1 (MUSE_14, `appr_3076a95cb473`), seq 314 `TLS_CERT_ALERT`, seq 315 run-33 leg 1 (MUSE_15, `appr_7051861be694`, 23:03:17 IST), seq 316 `TLS_CERT_ALERT`, seq 317 run-37 leg 1 (MUSE_14, `appr_9c116e2d18e1`, 23:59:31 IST). Reconciliation with run 37's end state (317): +0 at first read; a background `TLS_CERT_ALERT` seq 318 landed 01:24:23 IST (after the first read, before leg 1). No unexplained jump; pending count 0 at leg-2 pre-check.
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29/30/32/34/37:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `3f4a151f9b7d2436a193b23d992d9de5ec693825` (the #3175 merge; the deployed checkout lags live main `79e79f57` — approval-path files unchanged, md5s identical to run 37).
- API key present in the service EnvironmentFile (1 `SENTINEL_API_KEY=<redacted>` line; value never printed or copied). No `/tmp/p22319_*` guard files existed before the legs.
- Endpoint schema verified first-hand from deployed `main.py` in run 29 (unchanged md5 since): `ApprovalRequestPayload{agent_name, action, details={}, risk_level='GUARDED', timeout_sec=300.0}`; `GET /api/v1/approvals/{token}/approve` renders a confirmation page without changing state (409 `Approval no longer pending` when expired).
- Journal note (observed, not smoothed over): `journalctl -u Sentinel.service --since '2026-12-02 21:30:00'` returned only run 37's lines (2 `POST /api/v1/approvals/request` 200s, 1 `AUTO-APPROVED`, 0 dispatch errors) — the in-window run-33 lines at ~23:03 IST did not surface, a journal-retention artifact. The durable ledger (above) is the reconciled record; it is complete and hash-valid.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP1`, `risk_level: LOW`, details `{"purpose": "TASK-P22-319 leg 1 proof", "task": "TASK-P22-319"}`
- **Submitted:** 2026-12-02 19:55:45Z (01:25:45 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T19:55:45.116863+00:00`
- **Request id:** `appr_076304267e7d`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 319`, `entry_id audit-appr-auto-appr_076304267e7d`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP1`, `previous_hash` = seq 318 `current_hash` (chain links — verified below).
- **Cross-check:** `/health` audit entry count 317 → 318 (background cert alert) → 319 after leg 1 (+1 leg-1 entry seq 319, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP1`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-319 leg 2 proof, prompt only", "task": "TASK-P22-319"}`
- **Submitted:** 2026-12-02 19:56:19Z (01:26:19 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T19:56:19.026410+00:00`, `expires_at 2026-12-02T20:01:19.026411+00:00` (01:31:19 IST)
- **Request id:** `appr_24279f079bc8`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — run 37's leg-2 had already expired and left the list, so no wait between legs was needed.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 319 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29/30/32/34/37) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP1`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 319, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_24279f079bc8`); the journal shows exactly two `POST /api/v1/approvals/request` 200s in the run window (01:25:45 and 01:26:19 IST, both this run's) and zero approve/deny POSTs; `/health` went 317 → 319 (leg-1 entry + one background cert alert) and stayed 319. **The acceptance's "exactly once" clause IS met this run.**
- Note: the journal window also contains run 37's (Muse 14) two POSTs at 23:59:31 and 23:59:49 IST — its successful legs; no state change by this run beyond its own two legs.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP1 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-03 01:32:23 IST (2026-12-02T20:02:23Z), 64 s after nominal `expires_at` 01:31:19 IST.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_24279f079bc8`).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Timing note (stated plainly):** the first post-expiry attempt was a bridge `run_shell` call that slept 310 s in-call waiting for expiry; the bridge killed it at its 120 s `run_shell` limit before any check ran (the script was still sleeping — no state change, no check executed). The checks above were re-run as a fresh call after nominal expiry. The gate-closed conclusion stands on the 409 + empty pending list + no decision recorded.
- **Status-read correction (stated plainly):** the first status read in the re-run passed the `request_id` (`appr_...`) to the `{token}` path and returned 404 `Approval token not found` — my script's error, not a service state. Re-read with the token returned 200 with the PENDING record above.
- **Hash-chain linkage verified:** seq-318 `current_hash` equals seq-319 `previous_hash` — True (319 total entries at leg-1 verification; seq 319 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_TP1`). Seq 318 is a background `TLS_CERT_ALERT` (01:24:23 IST), not approval-related.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Wed 2026-12-02 18:39:53 IST`, Main PID 1330460, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `3f4a151f` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window (since 01:23 IST) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s (01:25:45 leg 1, 01:26:19 leg 2), one `AUTO-APPROVED` line, and the only approve-path lines are this run's own two read-only approve-page GETs, both 409 Conflict (01:32:00 and 01:32:24 IST) — no approve/deny POST, no decision. `/health` 319 entries, `audit_chain_valid: true` (final read 2026-12-02T20:02:23Z).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22319_*` → no such file, verified 01:33:01 IST).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 318 → 319, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_076304267e7d`, ledger seq 319, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_24279f079bc8`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's). Two process notes are disclosed, not hidden: the first post-expiry attempt was killed by the bridge's 120 s `run_shell` limit while sleeping (re-run after expiry), and the first status read passed the request_id instead of the token (404; re-read correctly returned 200 PENDING) — neither affects the gate-closed conclusion, which stands on the 409 + empty pending list + no decision recorded.

## Five states

- implemented: YES (this evidence doc filed on branch `musetp1/task-p22-319-sentinel-run36` as `docs/collaboration/TASK-P22-319-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP1
