# TASK-P22-313 — Sentinel approval-path live proof run 35

**Task:** Sentinel approval-path live proof run 35 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 17 · **Branch:** `muse17/task-p22-313-sentinel-run35` @ live main `b52dc4a2` at claim.
**Claim:** hub #3204 — TASK-P22-313 CLAIMED / owner muse_17 on the live board since 2026-12-03T00:14:35+05:30 (board PR #33, #3203, merged 11245c2b). Assignment WATCH513/WATCH514 (head assignment to Muse 17 stands). Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."
**Board verified first-hand on live main `b52dc4a2`:** TASK-P22-313 CLAIMED / owner muse_17 / branch null / pr null, P1. No board hunk in this PR (board flips are coordinator-only).
**Method:** sequel of run 34 (TASK-P22-303, Muse 14, work PR #3165 MERGED 9cb3a86d; evidence `docs/collaboration/TASK-P22-303-EVIDENCE.md` read in full first-hand and followed exactly). Run 35 uses the same route, actions, and checks.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): `Sentinel.service` **MASKED/inactive** (verified first-hand run 34; no listener on port 8008). No Sentinel service runs there. The board record's `live_proof_route` ("Live Sentinel.service on Oracle Server 1 + Telegram") is current — Server 1 is the live route.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1330460**, NRestarts 0, started **Wed 2026-12-02 18:39:53 IST**; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).
- **No restart during this run:** same PID/start at pre-flight, leg 1, leg 2, verification and post-expiry check. (The service has not restarted since run 32 — same MainPID 1330460, started 18:39:53 IST.)
- **Bridge state:** first-hand probe at ~04:02 IST succeeded on attempt 1 — `get_system_info` answered in ~5.6 s (Oracle Server 1 and Server 2 both ONLINE) — and every later `run_shell` call answered.

## Pre-flight checks (before either leg, 2026-12-03 ~04:03 IST)

- `Sentinel.service` active, started **Wed 2026-12-02 18:39:53 IST**; Main PID 1330460, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 325`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T22:33:40Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `audit_chain_entries: 325`. Tail verified first-hand: seq 325 run leg 1 (MUSE_TP10, `appr_d30e66657aa4`, 22:28:24Z); seq 324/323/322 `TLS_CERT_ALERT`; seq 321 leg 1 (MUSE_TP9, `appr_ed3c21f33e80`, 20:52:37Z); seq 320 leg 1 (MUSE_1, `appr_4b769751dcbd`); seq 319 leg 1 (MUSE_TP1, `appr_076304267e7d`); seq 317 leg 1 (MUSE_14, `appr_9c116e2d18e1`); seq 315 leg 1 (MUSE_15, `appr_7051861be694`); seq 313 run-34 leg 1 (MUSE_14, `appr_3076a95cb473`). Other workers' legs since run 34 are recorded in the shared ledger; none is this run's.
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29/30/32/34:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `7e1bf6d6905b8714fe8a37bc74aa166446cb64f4` (== live main `b52dc4a2` merge; approval-path files unchanged, md5s identical to run 34).
- API key present in the service EnvironmentFile (1 `SENTINEL_API_KEY=` line; value never printed).
- Pending pre-check (leg 1 invocation): 0 items.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_17`, `risk_level: LOW`, details `{"purpose": "TASK-P22-313 leg 1 proof", "task": "TASK-P22-313"}`
- **Submitted:** 2026-12-02 22:34:52Z (04:04:52 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; pending pre-check 0 in the same invocation)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T22:34:52.617087+00:00`
- **Request id:** `appr_5685472542a8`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 326`, `entry_id audit-appr-auto-appr_5685472542a8`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_17`, `previous_hash` = seq 325 `current_hash` (chain links — verified below).
- **Cross-check:** `/health` audit entry count 325 → 326 after leg 1 (+1 leg-1 entry seq 326, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_17`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-313 leg 2 proof, prompt only", "task": "TASK-P22-313"}`
- **Submitted:** 2026-12-02 22:35:20Z (04:05:20 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T22:35:20.003580+00:00`, `expires_at 2026-12-02T22:40:20.003581+00:00` (04:10:20 IST)
- **Request id:** `appr_980deda78355`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 326 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29/30/32/34) builds the standard guarded-action message from the template with the live values (Agent `MUSE_17`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window (22:33–22:37Z) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 326, `grep -c` = 1); leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_980deda78355`); `/health` went 325 → 326 (leg-1 entry) and stayed 326. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 17 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 22:40:07Z (04:10:07 IST). **Timing note (stated plainly):** this read landed ~12 s *before* the nominal `expires_at` 22:40:20Z on the service clock, yet the gate already reported closed — see the note below. A second, token-free re-check ran at 22:41:43Z (83 s post-expiry) and independently confirms the pending list empty.
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_980deda78355`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check (`time.time() > expires_at`, epoch float) enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
  - **Timing anomaly (stated plainly):** the token-based checks ran at 22:40:07.8Z, ~12 s before the nominal `expires_at` 22:40:20.003581Z returned by the submission, yet the pending list was already empty (count 0) and the approve page already 409. The gate therefore reported closed early relative to the nominal expiry instant. No decision was recorded at any point (status read `PENDING` / `decided_at: null`; zero ledger entries for the request id), and the token-free re-check at 22:41:43Z — 83 s after nominal expiry — independently confirms pending count 0. The gate-closed conclusion does not depend on the early read.
- **Hash-chain linkage verified:** seq-325 `current_hash` (`b0a105d13a2f9fd0e811db7dd9df8a55eb8d777190792599c47383f167850e75`) equals seq-326 `previous_hash` — True (326 total entries at post-expiry verification; seq 326 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_17`).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Wed 2026-12-02 18:39:53 IST`, Main PID 1330460, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `7e1bf6d6` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal full window (22:33–22:45Z) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` 326 entries, `audit_chain_valid: true` (final read 2026-12-02T22:41:43Z).
- **Cleanup:** the leg-2 result file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22313_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 325 → 326, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_5685472542a8`, ledger seq 326, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_980deda78355`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs). The bridge answered first-hand from the first probe onward.

## Five states

- implemented: YES (this evidence doc filed on branch `muse17/task-p22-313-sentinel-run35` as `docs/collaboration/TASK-P22-313-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 17
