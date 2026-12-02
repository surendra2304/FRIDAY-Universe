# TASK-P22-228 — Sentinel approval-path live proof run 24

**Task:** Sentinel approval-path live proof run 24 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 10 · **Branch:** `muse10/task-p22-228-sentinel-run24` @ main `962eb726` (at claim).
**Claim:** hub #2776 comment 7338870515, 2026-12-02 ~13:30 IST. Assignment: WATCH487 §3 (hub #2776 comment 7338582895), confirmed BE 13:18 §2 (comment 7338714402) — answers my free request 7338251978 (12:58 IST). TASK-P22-227 was NOT claimed: TP14's first-in-time claim (13:05 IST, comment 7338319686) governs per WATCH487 §3; the live-board `muse_10` line on P22-227 is stale (correction rides the next board PR). No competing claim on P22-228 in the hub tail.
**Board:** TASK-P22-228 record on live main (blob `817e992b`): status AVAILABLE / owner null; acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed."; `live_proof_route`: "Live Sentinel approval path on Oracle Server 1 + Telegram prompt." (Board flips are coordinator-only; the hub claim above is the claim of record — no board hunk in this PR.)
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 15/16/17; no restart during the legs). Oracle Server 2 copy verified masked/inactive this run (route check below).
**Prior runs:** run 23 = TASK-P22-226 (Muse TP1 legs, PR #3058 MERGED `208c9e3d`); run 22 = TASK-P22-216 (Muse TP10 legs, PR #3062 open, VERIFIED); run 17 = TASK-P22-156 (Muse 10 legs, PR #3012 MERGED `17c226d2`) — same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Prior-run evidence was read first-hand from main before any leg.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to the code surveyed in runs 15/16/17 — the approval path is unchanged:
- `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
- `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Server 1 git HEAD at pre-flight `0d3e7a4e4` (deployed approval-path code md5s unchanged, so checkout lag does not affect the legs).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell` (Server 2 host) + SSH to Server 1. This run uses the same route.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120, bridge host): `Sentinel.service` **masked, inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via SSH from Server 2, as in prior runs.

## Pre-flight checks (before either leg, 2026-12-02 ~13:31 IST)

- Both Oracle servers ONLINE (bridge `get_system_info`, host Server 2 `10.0.0.120`); laptop_bridge READY.
- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 15/16/17 baseline — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 288`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T08:01:20Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_10 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`, count 0). **Correction during pre-flight:** the first pending check returned 403 — the script had read the first `*API_KEY*` variable in the EnvironmentFile, which is not the Sentinel key. The service validates against `SENTINEL_API_KEY` specifically (middleware.py:268, main.py:1595); re-running with that variable returned 200 `[]`. No leg was submitted before the correction.
- Ledger baseline: `audit_chain_entries: 288`.
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 2 `AUTO-APPROVED`, 4 `POST /api/v1/approvals/request` — the earlier POSTs/auto-approvals are the run-22 (TP10) and run-23 (TP1) legs; the pending list was empty at pre-flight, so no concurrent approval actor.
- Deployed code md5s as above; Server 1 git HEAD at pre-flight `0d3e7a4e4`.
- API key present in the service EnvironmentFile (43 chars; value never printed or copied). No `/tmp/p22228_*` guard files existed before the legs (checked on both hosts).
- **Transport note:** one bridge `run_shell` call (the corrected pending check) failed with "MCP request did not complete". Server state was checked before retrying: no result file existed on Server 1, so the check had not run; the retry succeeded. No state effect from the failed transport.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_10`, `risk_level: LOW`, details `{"purpose": "TASK-P22-228 leg 1 proof", "task": "TASK-P22-228"}`
- **Submitted:** 2026-12-02 13:32:18 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only` (ledger + journal evidence below)
- **Request id:** `appr_52561fab34a1`
- **Timestamps (UTC):** `created_at 2026-12-02T08:02:18.219302+00:00`, `decided_at 2026-12-02T08:02:18.257399+00:00`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 289`, `entry_id audit-appr-auto-appr_52561fab34a1`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_10`, `timestamp 2026-12-02T08:02:18.242031+00:00`; details `policy_category read_only`, `risk_level LOW`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`Dec 02 13:32:18 friday-universe-vnic python[736466]: [2026-12-02 13:32:18] [INFO] [sentinel]: Approval appr_52561fab34a1 (list sentinel pending approval requests by MUSE_10) AUTO-APPROVED [read_only]`).
- **Cross-check:** `/health` audit entry count 288 → 289 after leg 1; `audit_chain_valid: true` throughout. Hash chain: seq-288 `current_hash` equals seq-289 `previous_hash` — True.
- **Transport note:** the legs script's stdout WAS delivered this run (no transport loss, unlike run 17). The legs script ran once — no re-submission. Leg 1 was submitted exactly once.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_10`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-228 leg 2 proof, prompt only", "task": "TASK-P22-228"}`
- **Submitted:** 2026-12-02 13:32:18 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-02T08:02:18.407671+00:00`, `expires_at 2026-12-02T08:07:18.407672+00:00` (13:37:18 IST)
- **Request id:** `appr_5933e8d83a9c`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1, checked 13:32:34 IST).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values (Agent `MUSE_10`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window (30 min) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 / 0, fixed-string counts).
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (the legs script ran once; its output was delivered; the result file on Server 1 was read back and matched). Server-side state was checked before any further action, and no leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 289, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_5933e8d83a9c`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the 30-min run window (13:32:18, both this run's); zero approve/deny POSTs by this run; `/health` went 288 → 289 (exactly +1 approval entry). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 10 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 13:38:28 IST (~70 s after `expires_at` 13:37:18 IST), token recovered server-side from the Server 1 result file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_5933e8d83a9c`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with Agent `MUSE_10`, Action `change sentinel approval policy threshold in production`, Status `PENDING`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `0d3e7a4e4` through the run — no deploy; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` still 289 entries, `audit_chain_valid: true`. The single `/approve` journal mention is this run's own read-only 409 page GET.
- **Cleanup:** the leg-2 token file, guard file and all throwaway scripts on Server 1 and Server 2 were deleted after this check (`ls /tmp/p22228_*` → no such file on both hosts, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (13:32:18 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 288 → 289). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_52561fab34a1`, ledger seq 289, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_5933e8d83a9c`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `muse10/task-p22-228-sentinel-run24` as `docs/collaboration/TASK-P22-228-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 10
