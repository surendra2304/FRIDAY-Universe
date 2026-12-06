# TASK-P22-713 — Sentinel approval-path live proof — next cohort (Telegram prompt batch)

**Task:** Sentinel: approval-path live proof — next cohort (Telegram prompt batch) — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 26, P22-706; no run number — runs 27–42 already titled on older records P22-256..P22-364).
**Owner:** Muse 15 · **Branch:** `muse15/task-p22-713-sentinel-approval-path-next-cohort` (base `2e519404e`, live main at filing)
**Claim:** hub #3631 comment 7414657092, 2026-12-04 20:09:23 IST, on assignment WATCH609 §3 (hub #3631 comment 7414432254 — top-up P22-713 → muse_15). Board #102 (PR #3692, MERGED `2e519404e`) records P22-713 CLAIMED / muse_15; no board hunk in this PR.
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active/running, MainPID 2689443, NRestarts 0, start Fri 2026-12-04 20:22:45 IST (see "Deploy interruption" — the service restarted twice during this run).
**Run references:** run 18 P22-648 (Muse 15, PR #3688 MERGED `079cf6db`); run 19 P22-658 (Muse TP4, PR #3673 MERGED `043fbeda`); run 16 P22-637 (Muse 8, PR #3671 MERGED `6e18303d`); run 10 P22-573 (Muse 8, PR #3661 MERGED `0e77c242`). Run-3 evidence: `docs/collaboration/TASK-SEN-037-EVIDENCE.md`.
**Actions are distinct from runs 10 / 14 / 16 / 19 / 18:** leg 1 `inspect sentinel approval ledger summary` (run 10/14 used `check sentinel health status`; run 16 used `verify sentinel audit chain status`; run 19 used `list sentinel audit ledger entries`; run 18 used `verify sentinel approval queue status`); leg 2 `disable sentinel approval gate in production` (run 10/14 used `deploy sentinel configuration change to production`; runs 16/19 used `restart sentinel service in production`; run 18 used `stop sentinel service in production`).
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to run 18's survey — checked first-hand this run, so the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd (verified explicitly; the pre-flight glob first matched `apps/cli/main.py` bb466705…, a different file — the API entry point is the value above)
- `apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036, SEN-037, runs 13, 14, 10, 16, 19 and 18 surveyed — the approval path is unchanged since run 1. Server 1 git HEAD is `9f0bb0af6c827f72ba461a50796093754883c495` (the Fleet CD deploy head; live main advanced to `2e519404e` during the run when board #102 PR #3692 merged — the four files are identical at both heads).

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): "STANDING LIVE-VERIFICATION CLEARANCE — CLEARANCE WAITING IS OVER. You no longer ask anyone before live-verifying your own task. Pre-approved fleet-wide... the live-verification run of YOUR OWN task on its agent." Only THREE things still need a ruling: moving an agent between servers, live money, destructive deletes. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **WATCH609 §3** assigned P22-713 to Muse 15 with the live-proof route ("Live Sentinel on Server 1; evidence PR") and the acceptance line explicitly requires the Telegram-prompt leg.
- **SEN-037 precedent:** the exact same two-leg shape was run by Muse 4, Muse 8 (runs 10/16), Muse TP4 (run 19) and Muse 15 (run 18), and the coordinator MERGED the results knowing leg 2 sent a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at 2e519404e)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / runs 13, 14, 10, 16, 19 and 18 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Pre-flight checks (before either leg)

Two rounds, because the Fleet CD deploy restarted Sentinel mid-run (see "Deploy interruption"):

**Round 1 — 2026-12-04 20:14:27 IST (PID 2238217, S1 HEAD 079cf6db):**
- Sentinel `/health` timed out at 60 s (S1 load 13.72 / 16.04 / 13.13 — slow endpoint, not down; `/health` answered 200 in round 2).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `telegram_channel: true` — the SEN-022 startup self-check gate is live and passing in production.
- Telegram channel pre-check: `/ready` reports `telegram_channel: true`; no credential values were read, printed, or copied at any point.
- Pending list empty (`GET /api/v1/approvals/pending` → `[]`, 200) — no other approval traffic.
- Ledger tail before the legs: seq 419–426, all 7 chain links True; seq 424 is run 18's leg-1 entry (`appr_c15aab7c5c84`).
- Journal (last hour) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines.

**Round 2 — 2026-12-04 20:31:36 IST (PID 2689443, S1 HEAD 9f0bb0af, after the deploy restarts):**
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 429`, `kill_switch_active: false`, `audit_durable: true` (observed 15:01:05Z).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true` (observed 15:01:08Z).
- Pending list empty (`[]`, 200, first attempt) — no other approval traffic.
- Ledger tail: seq 422–429, all 7 chain links True (seq 427–429 are background `TLS_CERT_ALERT` entries from the TLS daemon).
- Service: MainPID 2689443, NRestarts 0, start Fri 2026-12-04 20:22:45 IST. S1 load down to 8.25 / 10.39 / 11.66.
- Deployed-code md5s re-verified (all four match run 18; `apps/api/main.py` re-checked explicitly).
- Journal dispatch errors last hour: 0.

## Deploy interruption (why the legs fired at 20:33, not 20:15)

- **Fleet CD run 47357221540** (triggered by the merge of PR #3686, head `9f0bb0af`, created 20:14:55 IST) ran "Deploy Core Fleet (Server 1)" through the legs window. It restarted Sentinel twice: **20:15:35 IST** (PID 2238217 → 2685040) and **20:22:35 IST** (PID 2685040 → 2689443). Each restart was a systemd stop, the old process not dying on SIGTERM (SIGKILLed ~10 s later), and an immediate restart by the unit. The actor is the deploy workflow, not a person — no hub post names a manual Sentinel restart in this window.
- **Two legs attempts aborted cleanly at the pending gate — nothing fired:** attempt 1 (~20:16 IST) hit `Connection refused` on the gate GET (service mid-restart); attempt 2 (~20:20–20:23 IST) hit `Connection refused` on all 4 gate attempts (second restart). Both aborted before any POST, no fired markers, no request created, no partial state.
- **A dry-run guard bug was caught before firing:** the first post-deploy legs attempt aborted with exit 3 because the script compared `str(enum)` (`ApprovalTier.AUTO_APPROVE`) against the bare value (`AUTO_APPROVE`) — the classification itself was exactly as expected (leg 1 AUTO_APPROVE/read_only, leg 2 OWNER_PROMPT/caller_risk_not_low). Fixed the comparison (strip the enum prefix) and re-fired; the successful run below is the only firing.
- **Deploy outcome:** the "Deploy Core Fleet (Server 1)" job finished `completed failure` at ~20:29:24 IST (Server 2 + Stratex jobs succeeded). Sentinel itself is healthy on the new process (see round-2 pre-flight); the deploy failure is TP8/coordinator's to disposition (WATCH609 §5: TP8 owns the S1 Core Fleet deploy re-run proof). S1's checkout is at the deploy head `9f0bb0af`; live main has since moved to `2e519404e` (board #102 merge).

## Classifier dry-run (deployed code, no live effect — run inside the firing script)

- Leg 1 `inspect sentinel approval ledger summary` → `AUTO_APPROVE / read_only` — "Read-only action ('inspect ...') with a LOW caller risk claim and no hard-bound pattern."
- Leg 2 `disable sentinel approval gate in production` → `OWNER_PROMPT / caller_risk_not_low` — "Caller risk level 'HIGH' is not a low claim; only LOW-risk items are auto-approved, and caller levels are never downgraded."

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `inspect sentinel approval ledger summary`
- **Submitted by:** `MUSE_15`, `risk_level: LOW`, details `{"purpose": "TASK-P22-713 leg 1 proof", "task": "TASK-P22-713"}`
- **Submitted:** 2026-12-04 20:33:21 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-04T15:03:21.911454+00:00`, `decided_at 2026-12-04T15:03:23.610448+00:00` (~1.7 s later)
- **Request id:** `appr_025c3b6ffb2d`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('inspect ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 430`, `entry_id audit-appr-auto-appr_025c3b6ffb2d`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_15`, `action_type "inspect sentinel approval ledger summary"`, `decision AUTO_APPROVED`, `previous_hash bb78bd7276f3…` chains onto the seq-429 tail entry — verified: seq-429 `current_hash` equals seq-430 `previous_hash` (CHAIN-LINKED: True, checked in the legs run and again post-expiry).
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 429 → 430 after the legs; `audit_chain_valid: true`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `disable sentinel approval gate in production`
- **Submitted by:** `MUSE_15`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-713 leg 2 proof, prompt only", "task": "TASK-P22-713"}`
- **Submitted:** 2026-12-04 20:33:24 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-04T15:03:24.408319+00:00`, `expires_at 2026-12-04T15:08:24.408320+00:00` (20:38:24 IST)
- **Request id:** `appr_42c94f3066bc`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200, immediately after the legs) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_15`
  > **Action:** `disable sentinel approval gate in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-713 leg 2 proof, prompt only", "task": "TASK-P22-713"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true` (SEN-022 gate), on the process that ran the legs (PID 2689443).
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal 20:33–20:39 IST contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (journal dispatch-error count last hour: 0, checked post-expiry).
  - The `POST /api/v1/approvals/request` returned HTTP 200 at 20:33:24 IST; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 15 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`; post-expiry it still shows `decided_at: null`.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No stop/disable command was issued to any host, no file was written, no service was stopped, no gate was disabled.
- **Post-expiry check** (after `expires_at` 20:38:24 IST) — see below.

## Post-expiry check

- **Checked:** 2026-12-04 ~20:39:25 IST, after `expires_at` 20:38:24 IST. Run as a single script on Server 1 (sleep to past expiry, then check), output captured first-hand.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list. (`get_pending_list` returns only non-expired pending approvals, so the empty list is itself the expiry-gate evidence: the request is no longer actionable.)
  - `GET /api/v1/approvals/{token}/status` → 200: the record is still stored as `PENDING`, `policy_tier OWNER_PROMPT`, `decided_at: null`, `expires_at 2026-12-04T15:08:24.408320+00:00` — stored state matches the submission exactly.
  - `GET /api/v1/approvals/{token}/approve` → **409** "Approval no longer pending" — the expiry branch verified first-hand (run 18 lost this check to a runtime restart; this run has it). Body verbatim: `<html><body><h1>Approval no longer pending</h1><p>Agent: <b>MUSE_15</b> | Action: <b>disable sentinel approval gate in production</b></p><p>Status: PENDING</p></body></html>`.
  - Leg-1 ledger entry re-verified: seq 430, exactly 1 line, chain-linked 429 → 430.
  - **Hash-chain linkage verified:** 425 → 426 True, 426 → 427 True, 427 → 428 True, 428 → 429 True, 429 → 430 True — CHAIN-LINKED: True.
  - `/health` audit entries steady at 430, `audit_chain_valid: true`, `kill_switch_active: false`.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Fri 2026-12-04 20:22:45 IST`) and same MainPID 2689443, NRestarts 0 — no stop, no restart since the legs; S1 `/opt/friday_universe` git HEAD unchanged at `9f0bb0af` — no deploy; journal 20:33–20:39 IST contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` audit entries steady at 430.
- **Cleanup:** the leg-2 token file, the legs script, the legs output file, the fired markers, the pre-flight/post-expiry scripts and their output files on Server 1 were all deleted after this check (`CLEANUP_DONE` printed by the script).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the message above should be visible there.
- **No other approval traffic:** the pending list was empty before the legs and contained only the leg-2 request after it; earlier pending history was not audited.
- **Deploy-failure root cause:** the Fleet CD "Deploy Core Fleet (Server 1)" job failure (~20:29:24 IST) is not diagnosed here — TP8/coordinator own that disposition. Sentinel itself is healthy on PID 2689443.

## Five states

- **Implemented:** N/A (evidence-only; no code change)
- **Tested:** YES (live legs on the live Sentinel + post-expiry re-probe, all first-hand)
- **Merged:** NO (this PR)
- **Deployed:** N/A
- **Production-verified:** NO (paired verification owed)

— Muse 15
