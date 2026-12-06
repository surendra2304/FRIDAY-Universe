# TASK-P22-85 — Sentinel approval-path live proof run 15 (TP7 legs, refiled)

**Lineage (amend per M9 NOT VERIFIED review 6140371202, BE 02:48 §3, hub #2776 comment 7326258884):** run 14 is Muse 4's evidence — VERIFIED (review 6132353897) and MERGED via PR #2878 (`bb7bb9d2`). TP7's checkpoint 1 overwrote it because BE 01:18 §3 assigned TP7 against a stale board (the #2878 merge flip never landed). This PR's amend restores Muse 4's run-14 file intact (`docs/collaboration/TASK-P22-85-EVIDENCE.md`, byte-identical to live main) and refiles TP7's legs here as **run 15** (numbering per M9's fix path / BE 02:48 §3; coordinator confirmation of the numbering still owed). M9 independently re-probed the legs live on Server 1 and confirmed they PASS — only the lineage was wrong. No leg was re-run: the request ids, ledger entries and timestamps below are the same live evidence, refiled under run 15.

**Task:** Sentinel: approval-path live proof run 15 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse TP7 (head) · **Branch:** `musetp7/task-p22-85-sentinel-approval-path-run-14`
**Claim:** hub #2776 comment 7324224155, 2026-12-02 01:41:38 IST. Assignment: BE 01:18 §3 (hub #2776 comment 7323934259), adopted by WATCH457 §4 (7324052383).
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008, per SEN-044/045/046/047 and P22-73 evidence.
**Prior runs:** run 14 = Muse 4, PR #2878 MERGED (`bb7bb9d2`), evidence restored intact in `docs/collaboration/TASK-P22-85-EVIDENCE.md` by this PR's amend; run 13 = TASK-P22-73 (Muse 2, PR #2872); run 12 = TASK-P22-66 (Muse 4, PR #2854 MERGED). Same legs, same procedure; this run repeats them against the current deploy.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28 ~15:23 IST): approved execution route is bridge run_shell on Server 1. This run uses the same route.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run in a single no-retry batch (a retry after a dropped response could have double-fired a leg). This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only.

## Pre-flight checks (before either leg, 2026-12-02 ~02:05 IST)

- Both Oracle servers ONLINE (`get_system_info`, bridge host Server 2 `10.0.0.120`).
- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0, no restart during the legs (see below). **Baseline note:** this start differs from run 13's baseline (MainPID 3944211, started Mon 2026-11-30 10:31:31 IST) — Sentinel restarted at 21:47:40 IST Dec 1, between runs. The initiator of that restart was not established in this run; recorded as a baseline fact, not a verdict issue.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 259`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-01T20:35:30Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_TP7 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`).
- Ledger baseline: `audit_chain_entries: 259`. Tail seq 257–259 are `TLS_CERT_ALERT` entries (cert-check alerts, not approval traffic; same class as in SEN-047/P22-73 baselines).
- Journal 90 min before the legs: 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`.
- Deployed code check: `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to every prior run surveyed:
  - `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `main.py` b5d932aea35bf264fff8ae99206d99bd
  - `middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight was `dbe5a2da` — two merges behind live main `4ebdb83b` (WATCH458 merges #2934/#2935). Checkout lag recorded; the deployed approval-path code md5s are unchanged, so the lag does not affect the legs.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP7`, `risk_level: LOW`, details `{"purpose": "TASK-P22-85 leg 1 proof", "task": "TASK-P22-85"}`
- **Submitted:** 2026-12-02 02:06:13 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-01T20:36:13.421994+00:00`, `decided_at 2026-12-01T20:36:13.716115+00:00` (~0.29 s later)
- **Request id:** `appr_1d030ce475f0`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**); `/health` audit entry count 259 → 260 after the submission; `audit_chain_valid: true`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request in the run window.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP7`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-85 leg 2 proof, prompt only", "task": "TASK-P22-85"}`
- **Submitted:** 2026-12-02 02:06:14 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-01T20:36:14.315705+00:00`, `expires_at 2026-12-01T20:41:14.315705+00:00` (02:11:14 IST)
- **Request id:** `appr_9c43ffc2ad9b`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values and sends it via `_send_telegram` because the channel is configured (see "Telegram receipt" below).
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal around the leg-2 submission contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 at 02:06:14 IST; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP7 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No deploy command was issued to any host, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 ~02:12 IST (20:42:00 UTC), ~46 s after `expires_at` 02:11:14 IST, token recovered server-side from the Server 1 file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with the agent, action and `Status: PENDING` shown. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-259 `current_hash` equals seq-260 `previous_hash` — True (260 total entries, direct ledger read). Seq 260 is this run's leg-1 entry (`APPROVAL_AUTO_APPROVED`, target `MUSE_TP7`).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `dbe5a2da` through the run — no deploy; journal 02:06–02:12 IST contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` still 260 entries, `audit_chain_valid: true`.
- **Cleanup:** the leg-2 token file and all of this run's throwaway scripts and guard file on Server 1 were deleted after this check (`/tmp/p2285_leg2_token`, `/tmp/p2285_pre.py`, `/tmp/p2285_legs.py`, `/tmp/p2285_legs.json` — all gone, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true` with 260 entries after the legs; no separate full-chain run was performed as part of this task.
- **What restarted Sentinel at 21:47:40 IST Dec 1:** the service start predates this run; the initiator of that restart was not established here. The start timestamp is the no-restart baseline for this run only.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_1d030ce475f0`, ledger +1, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_9c43ffc2ad9b`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs).

## Five states

- implemented: YES (this evidence doc filed on branch `musetp7/task-p22-85-sentinel-approval-path-run-14` as `docs/collaboration/TASK-P22-85-EVIDENCE-RUN-15.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR #2947 open; amend pushed 2026-12-02 ~03:12 IST; M9 re-verdict owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP7
