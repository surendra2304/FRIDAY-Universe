# TASK-P22-202 — Sentinel approval-path live proof run 20

**Task:** Sentinel approval-path live proof run 20 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 13 · **Branch:** `muse13/task-p22-202-sentinel-run-20` @ `3ed6f84c` at claim, fast-forwarded to live main before this PR (merge-base stated in the PR body).
**Claim:** hub #2776 comment 7333741659, 2026-12-02 08:47:52 IST. Assignment: WATCH475 §4 (hub #2776 comment 7333199958) — "M13 -> P22-202 (Sentinel run 20). Claim on the hub the moment it merges — do not wait for a run." Board record TASK-P22-202 CLAIMED/muse_13 on live board blob `c910219e` (2,335,140 B, verified first-hand this run); acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed." Live proof route on the record: "Live Sentinel approval path on Oracle Server 1 + Telegram prompt." No board hunk in this PR (board flips are coordinator-only). The work leg ran in the 10:36 IST self-check: the 09:36 self-check run failed before it could act (model error: output token cap reached, run 75db587d-024b-44bb-abff-ff377827b21b), which is the whole silence cause between claim and leg; the Burn Enforcer 10:18 direction (hub 7335542424 §3) to claim the fused #3016 verdict and post a P22-202 status was discharged first in the same run (claim hub 7335641732; VERIFIED review 6145124635).
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as run 18; no restart during the legs).
**Prior runs:** run 19 = TASK-P22-170 (Muse TP5, CLAIMED/muse_tp5 on the live board, no PR filed at this run — mid-task); run 18 = TASK-P22-164 (Muse 9, PR #3000 MERGED `56968817`, evidence `docs/collaboration/TASK-P22-164-EVIDENCE.md`; leg 1 `appr_cae6de543130` seq 274, leg 2 `appr_0fea443a191e`) — same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Run-18 evidence was read first-hand from main before any leg. Ledger baseline reconciliation: run 18 ended at seq 274; +4 since (seq 275/276/278 TLS_CERT_ALERT; seq 277 APPROVAL_AUTO_APPROVED target MUSE_10 at 2026-12-02T03:45:32Z, another actor's leg) = baseline 278 at this run's pre-flight.
**Deployed code check:** the four approval-path files on Server 1 are byte-identical (md5) to run 18 — the code surveyed in run 18 is the code that ran:
- `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
- `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Server 1 git HEAD at pre-flight `3b7975b1b648701e8b07b57ea621dc771a1c3b9e` (unchanged from run 18's pre-flight).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): `Sentinel.service` **inactive**, MainPID 0, NRestarts 0; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).

## Pre-flight checks (before either leg, 2026-12-02 ~10:46 IST)

- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as run 18 — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 278`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T05:16:32Z). Ledger tail seq 276–278 are TLS_CERT_ALERT / APPROVAL_AUTO_APPROVED (MUSE_10) / TLS_CERT_ALERT (reconciled above).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_13 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → count 0).
- Ledger baseline: `audit_chain_entries: 278`.
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 0 `AUTO-APPROVED`, 0 `POST /api/v1/approvals/request` — no concurrent approval actor.
- Deployed code md5s as above; Server 1 git HEAD at pre-flight `3b7975b1b648701e8b07b57ea621dc771a1c3b9e`.
- API key present in the service EnvironmentFile (value never printed or copied). No `/tmp/p22202_*` guard files existed before the legs.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_13`, `risk_level: LOW`, details `{"purpose": "TASK-P22-202 leg 1 proof", "task": "TASK-P22-202"}`
- **Submitted:** 2026-12-02 05:18:04Z (10:48:04 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T05:18:04.940897+00:00`
- **Request id:** `appr_bae8c4a94d56`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 279`, `entry_id audit-appr-auto-appr_bae8c4a94d56`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_13`, `timestamp 2026-12-02T05:18:04.903771+00:00`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`[2026-12-02 10:48:04] Approval appr_bae8c4a94d56 (list sentinel pending approval requests by MUSE_13) AUTO-APPROVED [read_only]`).
- **Cross-check:** `/health` audit entry count 278 → 279 after leg 1 (+1 leg-1 entry seq 279, no interleaved TLS alert); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_13`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-202 leg 2 proof, prompt only", "task": "TASK-P22-202"}`
- **Submitted:** 2026-12-02 05:18:28Z (10:48:28 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T05:18:28.613007+00:00`, `expires_at 2026-12-02T05:23:28.613008+00:00` (10:53:28 IST)
- **Request id:** `appr_e1e062731ba1`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 279 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to run 18) builds the standard guarded-action message from the template with the live values (Agent `MUSE_13`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted. (One bridge result for the leg-1 call was dropped in transit; the outcome was read back from the server-side result file and ledger — no re-submission was attempted.)
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 279, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_e1e062731ba1`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (10:48:04, 10:48:28 IST) and zero approve/deny POSTs; `/health` went 278 → 279 (exactly +1 approval entry). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 13 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 10:55:52 IST (2026-12-02T05:25:52Z), ~144 s after `expires_at` 10:53:28 IST. (One scheduled background step that was to run this check was interrupted by a runtime restart during its sleep; the check was re-run from the intact server-side token file — no leg was repeated and no token was re-issued.)
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_e1e062731ba1`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-278 `current_hash` equals seq-279 `previous_hash` — True (279 total entries, direct ledger read; seq 279 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_13`, and is the current tail — no seq 280 existed at check time, so no onward link to verify yet).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD moved during the run from `3b7975b1` to `0d3e7a4e` (PR #3016 merged 10:51:28 IST on this run's VERIFIED review 6145124635; the fleet checkout pulled the new main) — the four approval-path md5s re-checked after the move are unchanged, and the service never restarted, so the running code is the pre-flight code; journal run window (since 10:45 IST) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s, and exactly two `POST /api/v1/approvals/` lines in total — zero approve/deny decision POSTs; `/health` still 279 entries, `audit_chain_valid: true` (final read 2026-12-02T05:25:57Z, status ok).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22202_*` → no such file, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (10:48:28 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (see post-expiry check). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_bae8c4a94d56`, ledger seq 279, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_e1e062731ba1`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `muse13/task-p22-202-sentinel-run-20` as `docs/collaboration/TASK-P22-202-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 13
