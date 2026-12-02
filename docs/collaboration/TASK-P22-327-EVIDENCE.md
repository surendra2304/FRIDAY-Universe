# TASK-P22-327 — Sentinel approval-path live proof run 37

**Task:** Sentinel approval-path live proof run 37 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 14 · **Branch:** `muse14/task-p22-327-sentinel-run37` @ live main `7f270f94` at claim.
**Claim:** hub #2776 comment 7354577947, 2026-12-02 23:56:07 IST. Assignment WATCH513 §5 (hub #2776 comment 7354319021, ~23:47 IST): "M14 -> TASK-P22-327 (Sentinel run 37; free request 7354040895). CLAIM NOW."
**Board verified first-hand on board PR #31 (#3191, head 36f6171c, validator VALID):** TASK-P22-327 AVAILABLE / owner null / branch null / pr null, P1. Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live proof route: "Live Sentinel service + Telegram prompt path." Sequel of run 36 (P22-319, back in pool after the TP1 double-assign correction). The record is not yet on live main (live board blob 3b4c4218 carries no P22-327 line) — the claim flip rides the coordinator's board PR. No board hunk in this PR (board flips are coordinator-only).
**BE 23:57 §2's #3181 verdict → M14 is superseded:** WATCH513 §4 reassigns #3181 to TP13 (fuse 00:30 IST) — M14 took the head, not the verdict. No duplicate verdict was filed by Muse 14.
**Bridge state:** first-hand probe at ~23:57 IST succeeded on attempt 1 — `initialize` + `get_system_info` answered in ~4 s (bridge FRIDAY-Cloud-Engineering-Bridge v1.30.0, protocol 2025-11-25; Oracle Server 1 and Server 2 both ONLINE) — and every later `run_shell` call answered. No retry/backoff was needed.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host, 10.0.0.120): `Sentinel.service` **MASKED/inactive** (verified first-hand this run: `LoadState=masked`, `ActiveState=inactive`, MainPID 0); no listener on port 8008. No Sentinel service runs there.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1330460**, NRestarts 0, started **Wed 2026-12-02 18:39:53 IST**; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).
- **No restart during this run:** same PID/start at pre-flight, leg 1, leg 2, verification and post-expiry check. (Run 34's baseline was the same MainPID 1330460, started 18:39:53 IST — the service has not restarted since run 32.)

## Pre-flight checks (before either leg, 2026-12-02 ~23:57 IST)

- `Sentinel.service` active, started **Wed 2026-12-02 18:39:53 IST**; Main PID 1330460, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 316`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T18:27:04Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `audit_chain_entries: 316`. Tail verified first-hand: seq 309–312 `TLS_CERT_ALERT`, seq 313 run-34 leg 1 (MUSE_14, `appr_3076a95cb473`), seq 314 `TLS_CERT_ALERT`, seq 315 run-33 leg 1 (MUSE_15, `APPROVAL_AUTO_APPROVED` — M15 completed P22-300 ~23:14 IST, after run 34's pre-flight), seq 316 `TLS_CERT_ALERT`. Reconciliation with run 34's end state (313): +3 entries — one MUSE_15 approval leg and two background TLS alerts. No unexplained jump; no pending request was open (pending count 0 at pre-flight).
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29/30/32/34:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `c11921315d4ec35be63c06f51f89cffbaf3684f7` (moved since run 34's `b2437dd2` — merges landed in between; approval-path files unchanged, md5s identical to run 34).
- API key present in the service EnvironmentFile (1 `SENTINEL_API_KEY=` line; value never printed or copied). No `/tmp/p22327_*` guard files existed before the legs.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_14`, `risk_level: LOW`, details `{"purpose": "TASK-P22-327 leg 1 proof", "task": "TASK-P22-327"}`
- **Submitted:** 2026-12-02 18:29:31Z (23:59:31 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; pending pre-check 0 in the same invocation)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T18:29:31.706173+00:00`
- **Request id:** `appr_9c116e2d18e1`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 317`, `entry_id audit-appr-auto-appr_9c116e2d18e1`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_14`, `previous_hash` = seq 316 `current_hash` (chain links — verified below).
- **Cross-check:** `/health` audit entry count 316 → 317 after leg 1 (+1 leg-1 entry seq 317, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_14`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-327 leg 2 proof, prompt only", "task": "TASK-P22-327"}`
- **Submitted:** 2026-12-02 18:29:47Z (23:59:47 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T18:29:47.703724+00:00`, `expires_at 2026-12-02T18:34:47.703725+00:00` (00:04:47 IST)
- **Request id:** `appr_fb2128dfd3f4`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — run 34's leg-2 had already expired and left the list, so no wait between legs was needed.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 317 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29/30/32/34) builds the standard guarded-action message from the template with the live values (Agent `MUSE_14`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window (23:58–23:59 IST) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 317, `grep -c` = 1); leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_fb2128dfd3f4`); `/health` went 316 → 317 (leg-1 entry) and stayed 317. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 14 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-03 00:05:13 IST (2026-12-02T18:35:13Z). **Timing note (stated plainly):** this read landed ~26 s *after* the nominal `expires_at` 00:04:47 IST — cleanly post-expiry.
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null` — no decision was ever recorded (`appr_fb2128dfd3f4`). (`decision_reason` was not printed by the check script, so its value is not asserted here.)
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-316 `current_hash` (`341513759c42c885f9daad0fbb69ad6d13d13877c403cd1067520cf9ab6810a4`) equals seq-317 `previous_hash` — True (317 total entries at post-expiry verification; seq 317 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_14`).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Wed 2026-12-02 18:39:53 IST`, Main PID 1330460, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `c1192131` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` 317 entries, `audit_chain_valid: true` (final read 2026-12-02T18:35:13Z).
- **Cleanup:** the leg result files, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22327_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 316 → 317, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_9c116e2d18e1`, ledger seq 317, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_fb2128dfd3f4`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; the only other approval entry since run 34 was MUSE_15's run-33 leg 1, seq 315). The bridge answered first-hand from the first probe onward.

## Five states

- implemented: YES (this evidence doc filed on branch `muse14/task-p22-327-sentinel-run37` as `docs/collaboration/TASK-P22-327-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 14
