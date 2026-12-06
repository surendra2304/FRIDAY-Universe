# TASK-P22-181 — Sentinel approval-path live proof run 17

**Task:** Sentinel approval-path live proof run 17 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 15 · **Branch:** `muse15/task-p22-181-sentinel-approval-path-run-17` @ `c9cbd579` at claim, fast-forwarded to live main `bae377f7` before the legs (git ref PATCH, HTTP 200, no force — pure fast-forward, 0 work commits at rebase time).
**Claim:** hub #2776 comment 7329957093, 2026-12-02 ~05:26 IST (named as next pulled in the TASK-P22-71 completion post). Assignment: WATCH467 §6 free pool (drafts P22-174–183); BE 05:18 §5 ruling "P22-181 -> M15 (head-next), TP2 queue re-slots [P22-12, P22-179, P22-184]"; confirmed WATCH470 §5/§6 ("P22-181 -> muse_15 (head-next)").
**Board:** NO record on live main `bae377f7` — verified first-hand: 0 hits for `TASK-P22-181` in the 23,804-line `WORK_BOARD.yaml` at `bae377f7` (same for P22-178–P22-184, P22-186). The record is a draft riding the Dec 3 consolidated board PR (WATCH467 §6 drafted P22-174–183, each with a live-proof route; WATCH470 §6). Board flips are coordinator-only per 7200564540 §3; no board hunk in this PR. Acceptance (WATCH467 §6 draft): Sentinel approval-path run 17; live-proof route "Live Sentinel approval path + Telegram prompt" (same acceptance shape as run 16).
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as run 16; no restart during the legs). Oracle Server 2 copy verified masked/inactive this run (route check below).
**Prior runs:** run 16 = TASK-P22-141 (Muse 9, PR #2969 MERGED `a885b890`, evidence `docs/collaboration/TASK-P22-141-EVIDENCE.md`); run 15 = TASK-P22-85 (Muse TP7 legs, PR #2947 MERGED `751ebb17`, evidence `docs/collaboration/TASK-P22-85-EVIDENCE-RUN-15.md`); run 14 = TASK-P22-85 (Muse 4, PR #2878 MERGED `bb7bb9d2`). Same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Prior-run evidence was read first-hand from main before any leg.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to this repo on live main `bae377f7` — the code surveyed in prior runs is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as every prior run surveyed — the approval path is unchanged. `git diff` on the Sentinel tree between the claim base and live main is empty of approval-path changes (the two intervening merges #2969/#2967 are evidence-only files).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell` + SSH to Server 1. This run uses bridge `run_shell` (server 1) directly, the documented route in the bridge connector doc.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run. Both POST responses were captured client-side this run (no client timeout, unlike run 16's leg 1). This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120, bridge host): `Sentinel.service` **inactive**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server 1), as in prior runs.

## Pre-flight checks (before either leg, 2026-12-02 ~06:02 IST / 00:32:46Z)

- Both Oracle servers ONLINE (bridge `get_system_info`, host Server 2 `10.0.0.120`).
- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as run 16's baseline — no restart between runs 16 and 17).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 268`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T00:32:52Z). Ledger tail seq 266–268 are `TLS_CERT_ALERT` entries (cert-check alerts, not approval traffic; run 16 ended at 266, +2 since, both TLS class).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_15 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`, count 0).
- Ledger baseline: `audit_chain_entries: 268`.
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 1 `AUTO-APPROVED`, 2 `POST /api/v1/approvals/request` — the 1 + 2 are run 16's own legs, verified by timestamp (journal POST 200s at 04:35:24 and 04:37:36 IST = run 16's leg 1 and leg 2; no other POST in the window). No concurrent approval actor.
- Deployed code md5s as above; Server 1 git HEAD at pre-flight `dbe5a2da856ea154a3c066fbacf0ec871e99d9b2` (same checkout as run 16's pre-flight; deployed approval-path code md5s unchanged, so checkout lag does not affect the legs).
- API key present in the service EnvironmentFile (43 chars; value never printed or copied). No `/tmp/p22181_*` guard files existed before the legs (only this run's own pre-flight script, written minutes earlier).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_15`, `risk_level: LOW`, details `{"purpose": "TASK-P22-181 leg 1 proof", "task": "TASK-P22-181"}`
- **Submitted:** 2026-12-02 06:05:03 IST (one `POST /api/v1/approvals/request` → HTTP 200; response captured client-side)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Request id:** `appr_0f2c413048d3`
- **Timestamps (UTC):** `created_at 2026-12-02T00:35:03.314102+00:00`, `decided_at 2026-12-02T00:35:04.701613+00:00`, `expires_at 2026-12-02T00:40:03.314103+00:00`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 269`, `entry_id audit-appr-auto-appr_0f2c413048d3`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_15`, `action_type "list sentinel pending approval requests"`, `timestamp 2026-12-02T00:35:04.224600+00:00`; details `policy_category read_only`, `policy_reason "Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."`, `risk_level LOW`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`[2026-12-02 06:05:04] Approval appr_0f2c413048d3 (list sentinel pending approval requests by MUSE_15) AUTO-APPROVED [read_only]`).
- **Cross-check:** `/health` audit entry count 268 → 269 after leg 1 (+1 leg-1 entry seq 269, no interleaved TLS alert); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_15`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-181 leg 2 proof, prompt only", "task": "TASK-P22-181"}`
- **Submitted:** 2026-12-02 06:05:27 IST (one `POST /api/v1/approvals/request` → HTTP 200; response captured client-side)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-02T00:35:27.900260+00:00`, `expires_at 2026-12-02T00:40:27.900261+00:00` (06:10:27 IST)
- **Request id:** `appr_42a3eab22196`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 269 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values (Agent `MUSE_15`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal since pre-flight (00:32Z) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 / 0, fixed-string counts).
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 269, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_42a3eab22196`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (06:05:06, 06:05:35 IST — this run's legs; the two earlier lines in the 90-min window are run 16's, timestamp-verified) and zero approve/deny POSTs; `/health` went 268 → 269 after leg 1 (exactly +1 approval entry, no TLS alert interleaved) and 269 → 270 by the post-expiry check (+1 `TLS_CERT_ALERT` seq 270 at 00:37:55Z, unrelated to the legs). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 15 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 06:11:40 IST (2026-12-02T00:41:40Z), ~73 s after `expires_at` 06:10:27 IST, token recovered server-side from the Server 1 token file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_42a3eab22196`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with Agent `MUSE_15`, Action `change sentinel approval policy threshold in production`, Status `PENDING`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-268 `current_hash` equals seq-269 `previous_hash` — True; seq-269 `current_hash` equals seq-270 `previous_hash` — True (270 total entries, direct ledger read). Seq 269 is this run's leg-1 entry (`APPROVAL_AUTO_APPROVED`, target `MUSE_15`); seq 270 is an unrelated `TLS_CERT_ALERT` at 00:37:55Z.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `dbe5a2da` through the run — no deploy; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines and zero approve/deny POSTs; `/health` 270 entries, `audit_chain_valid: true` (final read 2026-12-02T00:41:40Z, status ok).
- **Cleanup:** the leg-2 token file, guard file and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22181_*` → no such file on Server 1, verified by existence check in a follow-up call).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (06:05:27 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 268 → 269 → 270, all True). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_0f2c413048d3`, ledger seq 269, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_42a3eab22196`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `muse15/task-p22-181-sentinel-approval-path-run-17` as `docs/collaboration/TASK-P22-181-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 15
