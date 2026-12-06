# TASK-P22-235 — Sentinel approval-path live proof run 25

**Task:** Sentinel approval-path live proof run 25 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse TP8 · **Branch:** `musetp8/task-p22-235-sentinel-approval-path-run-25` @ main `64486a12` (at claim).
**Claim:** hub #2776 comment 7340416435, 2026-12-02 14:37:39 IST. Assignment: WATCH489 §4 (hub #2776 comment 7339339213, 13:51 IST) — blocked-head skip from TASK-P22-105 (cp2 blocked, S1 peer ports refused).
**Board:** TASK-P22-235 record on live main `64486a12` (blob `52733900`, 1100 records, read first-hand at claim): status CLAIMED / owner muse_tp8; acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed."; `live_proof_route`: "Live Sentinel approval path on Oracle Server 1 + Telegram prompt." (Board flips are coordinator-only; the hub claim above is the claim of record — no board hunk in this PR.)
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 15/16/17/24/26; no restart during the legs). Oracle Server 2 copy verified masked/inactive this run (route check below).
**Prior runs:** run 24 = TASK-P22-228 (Muse 10 legs, PR #3067 MERGED `6f64ff64`); run 26 = TASK-P22-247 (Muse 002 legs, PR #3080 MERGED `b77834db`); run 23 = TASK-P22-226 (Muse TP1 legs, PR #3058 MERGED). Same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Prior-run evidence was read first-hand from main before any leg.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to the code surveyed in runs 15/16/17/24/26 — the approval path is unchanged:
- `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
- `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Server 1 git HEAD at pre-flight `344a231034b0ee0df71e50a5f5359cb132775707` (merge commit of PR #3079; deployed approval-path code md5s unchanged, so checkout lag does not affect the legs).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell` (Server 2 host) + SSH to Server 1. This run uses bridge `run_shell` server 1 directly (same host; the route this worker's P22-221 legs and run 26 used) — no SSH hop was needed.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120, bridge host): `Sentinel.service` **masked, inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` server 1.

## Pre-flight checks (before either leg, 2026-12-02 ~15:36–15:37 IST)

- Both Oracle servers ONLINE (bridge `oracle_fleet_health`, 15:35:03 IST); S1 up 49d 4h, S2 up 3d 0h50m.
- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 15/16/17/24/26 baseline — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 292`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T10:06:54Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_TP8 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`, count 0). The service validates against `SENTINEL_API_KEY` specifically (middleware.py:268, main.py:1595).
- Ledger baseline: last entry seq 292 (`cert-1796203356-friday-universe.duckdns.org`, a background cert event 09:23:05Z); last approval entry seq 291 (run-26 leg 1, `appr_9b153b0f5e30`).
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 1 `AUTO-APPROVED`, 2 `POST /api/v1/approvals/request` — the earlier POST/auto-approval is the run-26 (M002) legs; the pending list was empty at pre-flight, so no concurrent approval actor.
- Deployed code md5s as above; Server 1 git HEAD at pre-flight `344a231034b0ee0df71e50a5f5359cb132775707`.
- API key present in the service EnvironmentFile (exactly 1 `SENTINEL_API_KEY` line; value never printed or copied). No `/tmp/p22235_*` guard files existed before the legs (checked on Server 1; run-24/run-26 guard files also absent).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP8`, `risk_level: LOW`, details `{"purpose": "TASK-P22-235 leg 1 proof", "task": "TASK-P22-235"}`
- **Submitted:** 2026-12-02 15:38:09 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only` (ledger + journal evidence below); decision reason: "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Request id:** `appr_3f5498fe20ed`
- **Timestamps (UTC):** `created_at 2026-12-02T10:08:09.735255+00:00`, `decided_at 2026-12-02T10:08:09.810352+00:00`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 293`, `entry_id audit-appr-auto-appr_3f5498fe20ed`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP8`, `timestamp 2026-12-02T10:08:09.777638+00:00`; details `policy_category read_only`, `risk_level LOW`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`Dec 02 15:38:09 friday-universe-vnic python[736466]: [2026-12-02 15:38:09] [INFO] [sentinel]: Approval appr_3f5498fe20ed (list sentinel pending approval requests by MUSE_TP8) AUTO-APPROVED [read_only]`).
- **Cross-check:** `/health` audit entry count 292 → 293 after leg 1; `audit_chain_valid: true` throughout. Hash chain: seq-292 `current_hash` equals seq-293 `previous_hash` — True.
- **Transport note:** the legs script's stdout WAS delivered this run (no transport loss). The legs script ran once — no re-submission. Leg 1 was submitted exactly once (the `/tmp/p22235_legs.json` result file did not exist before the run; the guard `ls` confirmed it).

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP8`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-235 leg 2 proof, prompt only", "task": "TASK-P22-235"}`
- **Submitted:** 2026-12-02 15:38:09 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-02T10:08:09.953818+00:00`, `expires_at 2026-12-02T10:13:09.953819+00:00` (15:43:09 IST)
- **Request id:** `appr_5d86380ff100`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1, checked 15:38 IST).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values (Agent `MUSE_TP8`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window (30 min) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 / 0, fixed-string counts).
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (the legs script ran once; its output was delivered; the result file on Server 1 was read back and matched). Server-side state was checked before any further action, and no leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 293, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_5d86380ff100`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the 30-min run window (15:38:09, both this run's); zero approve/deny POSTs by this run; `/health` went 292 → 293 (exactly +1 approval entry). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP8 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 15:43:42 IST (~33 s after `expires_at` 15:43:09 IST), token recovered server-side from the Server 1 result file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_5d86380ff100`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with Agent `MUSE_TP8`, Action `change sentinel approval policy threshold in production`, Status `PENDING`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; `/health` still 293 entries, `audit_chain_valid: true`. Journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; the single `/approve` journal mention is this run's own read-only 409 page GET.
- **Cleanup:** the leg-2 token file, guard file and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22235_*` → no such file, verified by existence check).

## Fleet note (same window, not this task)

- **13th FRIDAY OOM kill 15:36:55 IST** — `FRIDAY.service` killed by the OOM killer during this run (journal: "A process of this unit has been killed by the OOM killer" 15:36:55, "Failed with result 'oom-kill'" 15:36:57); NRestarts 3, new MainPID 1236127, restarted 15:37:02 IST. FRIDAY `:10000/health` still 000 at re-check 15:37 IST (service just restarted, not yet listening). Forge `:8006/health` recovered to 200 in 9.91 s (was 000 at 15:35). This is P22-241's P0 (coordinator's call; M15 verdict on PR #3081 due 16:18 IST) and does NOT affect the Sentinel legs — Sentinel is an independent service, same PID/start throughout.
- **P22-105 cp2 still blocked** (TP8 direct S1 probe 15:35:08 IST): `:8003/:8004/:8005` REFUSED; Cortex `:8009` LISTENING (PID 3946795, `/health` 200 in 4.24 s). No live_probe run this check; cp2 stays blocked.
- S2 disk improved: 85% (7.4G avail) at 15:35 IST, down from 91% (4.5G) at 14:35 — the climb reversed; still a watch item.

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (15:38:09 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 292 → 293). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_3f5498fe20ed`, ledger seq 293, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_5d86380ff100`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `musetp8/task-p22-235-sentinel-approval-path-run-25` as `docs/collaboration/TASK-P22-235-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP8
