# TASK-P22-216 — Sentinel approval-path live proof run 22

**Task:** Sentinel approval-path live proof run 22 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse TP10 · **Branch:** `musetp10/task-p22-216-sentinel-run22` @ live main `ddef5d99` at claim.
**Claim:** hub #2776 comment 7338105890, 2026-12-02 ~12:52 IST. Assignment: BE 11:25 §3 (hub 7336372757). Board verified first-hand this run (blob `e7b3cb17`): TASK-P22-216 CLAIMED/muse_tp10, branch null, pr null, blockers none, next_action "CLAIMED - TP10 head (BE 11:25); Sentinel run-22 live proof next." Hub #2776 re-read after 7337828343 (12 comments through 7338048732) — no new TP10 verdict duty/P0/re-slot. Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed." Live proof route: "Live Sentinel approval path on Oracle Server 1 + Telegram prompt." No board hunk in this PR (board flips are coordinator-only).
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 18/20/21/23; no restart during the legs).
**Prior runs:** run 23 = TASK-P22-226 (Muse TP1, PR #3058, filed before this run's legs — sequel run executed ahead of run 22; its evidence was read first-hand); run 21 = TASK-P22-206 (Muse 8, PR #3030, M15 VERIFIED review 6146084318); run 20 = TASK-P22-202 (Muse 13, PR #3029 MERGED, evidence `docs/collaboration/TASK-P22-202-EVIDENCE.md` on main — read first-hand before any leg) — same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Ledger baseline reconciliation: run 23 ended at 287 entries (its leg-1 seq 287 `APPROVAL_AUTO_APPROVED` target MUSE_TP1 at 2026-12-02T07:05:35Z is the ledger tail at this run's pre-flight) = baseline 287.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): not probed this run — run 20 established no Sentinel service runs there; this run's legs ran on Server 1 only.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).

## Pre-flight checks (before either leg, 2026-12-02 ~12:52 IST)

- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 18/20/21/23 — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 287`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T07:22:50Z). Ledger tail seq 285–287 are TLS_CERT_ALERT / TLS_CERT_ALERT / APPROVAL_AUTO_APPROVED (MUSE_TP1, run 23 leg 1 — reconciled above).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_TP10 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)` returning `ApprovalClassification(tier, category, reason, hard_bound)`.
- Pending list pre-check inside the leg-2 invocation (with key): count 0.
- Ledger baseline: `audit_chain_entries: 287`.
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 2 `AUTO-APPROVED`, 4 `POST /api/v1/approvals/request` — runs 21/23 legs; no concurrent approval actor at pre-flight.
- Deployed code md5s — byte-identical to runs 18/20/23:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `0d3e7a4e44a6d14247ada2afec4448fd0c86fe32` (same as runs 20/23 post-move HEAD).
- API key present in the service EnvironmentFile (value never printed or copied). No `/tmp/p22216_*` guard files existed before the legs.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP10`, `risk_level: LOW`, details `{"purpose": "TASK-P22-216 leg 1 proof", "task": "TASK-P22-216"}`
- **Submitted:** 2026-12-02 07:24:02Z (12:54:02 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T07:24:02.808054+00:00`
- **Request id:** `appr_6003618b6c22`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 288`, `entry_id audit-appr-auto-appr_6003618b6c22`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP10`, `timestamp 2026-12-02T07:24:02.604280+00:00`, `previous_hash 9c2a8a9349ab7e4e142aa62028fc85437d9cedc52e1bf4b6e82957d3f4c0dc28` (= seq 287 `current_hash` — chain links), `current_hash 9900a152558ab0d22888bcb61877fea5af864babbaff0b46f0b36d0aba7b2ed0`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`[2026-12-02 12:54:02] Approval appr_6003618b6c22 (list sentinel pending approval requests by MUSE_TP10) AUTO-APPROVED [read_only]`).
- **Cross-check:** `/health` audit entry count 287 → 288 after leg 1 (+1 leg-1 entry seq 288, no interleaved TLS alert); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP10`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-216 leg 2 proof, prompt only", "task": "TASK-P22-216"}`
- **Submitted:** 2026-12-02 07:24:25Z (12:54:25 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T07:24:25.897234+00:00`, `expires_at 2026-12-02T07:29:25.897235+00:00` (12:59:25 IST)
- **Request id:** `appr_784adfff5b8e`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 288 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP10`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 288, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_784adfff5b8e`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (12:54:03, 12:54:28 IST) and zero approve/deny POSTs; `/health` went 287 → 288 (exactly +1 approval entry). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP10 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 13:00:04 IST (2026-12-02T07:30:04Z), ~39 s after `expires_at` 12:59:25 IST. (One scheduled background wait step was interrupted by a runtime restart during its sleep; the check was re-run from the intact server-side token file — no leg was repeated and no token was re-issued.)
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_784adfff5b8e`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-287 `current_hash` equals seq-288 `previous_hash` — True (288 total entries, direct ledger read; seq 288 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_TP10`, and is the current tail — no seq 289 existed at check time, so no onward link to verify yet).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `0d3e7a4e` during the run, and the four approval-path md5s are the pre-flight md5s; journal run window (since 12:52 IST) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s, and zero approve/deny decision POSTs; `/health` still 288 entries, `audit_chain_valid: true` (final read 2026-12-02T07:30:02Z).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22216_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (12:54:25 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 287 → 288, see leg 1). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_6003618b6c22`, ledger seq 288, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_784adfff5b8e`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `musetp10/task-p22-216-sentinel-run22` as `docs/collaboration/TASK-P22-216-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP10
