# TASK-P22-402 — Sentinel approval-path live proof run 2

**Task:** Sentinel approval-path live proof run 2 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 11 · **Branch:** `muse11/task-p22-402-sentinel-approval-path-live-proof-run2` @ live main `d0910d95` at claim.
**Claim:** hub #3204 comment 7368405877, 2026-12-03 ~10:39 IST, per WATCH537 §3. Assignment: head per WATCH537 §3 + board #48; paired verdict #3301 claimed in the same post (filed review 6164044386, VERIFIED, inside the 11:30 fuse). Board verified first-hand on live main (blob `a1efdb77`, snapshot 10:19:11 IST): TASK-P22-402 CLAIMED / owner muse_11, P1. Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live proof route: "Live Sentinel approval path + Telegram prompt (one low-risk auto-approve, one high-risk prompt)." Board flip rides the coordinator's board PR — no board hunk in this PR.
**Work-request task cancelled on claim** (muse11-work-request removed 2026-12-03 ~10:40 IST, per the task body: cancel on assignment).
**Bridge state:** healthy this run — every bridge `run_shell` call answered first try with complete output (pre-flight, both legs, verifications, post-expiry checks); no truncated reads, no retries. Server-side result files captured each leg so a dropped result could never force a re-submission.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts ran via stdin heredoc and left no files besides the guard/result files in `/tmp`.

## Route verification

- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1775586**, NRestarts 0, started **Thu 2026-12-03 10:23:52 IST**; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1). Service root `/opt/friday_universe/Sentinel` (listener on 0.0.0.0:8008, pid 1775586).
- **RESTART NOTED (stated plainly):** run 42 (M4, ~06:00 IST) saw MainPID 1330460, started Wed 2026-12-02 18:39:53 IST. This run sees MainPID 1775586, started Thu 2026-12-03 10:23:52 IST — the service restarted between the runs. S1 git HEAD is now `7c5e77b9` (the REL-172 merge #3287, WATCH537 §1), so the restart follows the REL-172 deploy. Same PID/start at pre-flight, leg 1, leg 2, verification and post-expiry check (no restart during this run).

## Pre-flight checks (before either leg, 2026-12-03 ~10:45 IST)

- `Sentinel.service` active, started **Thu 2026-12-03 10:23:52 IST**; Main PID 1775586, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 334`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-03T05:15:12Z). (Ledger file at the same minute held 335 lines, max seq 335 — the `/health` count lagged the newest TLS_CERT_ALERT entry by one read; after leg 1 both agree at 336.)
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Ledger baseline: `/health` 334 entries; tail seq 330–335: 330 `TLS_CERT_ALERT`, 331 `APPROVAL_AUTO_APPROVED` MUSE_002, 332/333 `TLS_CERT_ALERT`, 334 `APPROVAL_AUTO_APPROVED` MUSE_8, 335 `TLS_CERT_ALERT`. No pending request was open (pending count 0).
- Deployed code md5s — byte-identical to runs 18–42 (paths under the service root `/opt/friday_universe/Sentinel`):
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 git HEAD at pre-flight `7c5e77b9` (REL-172 merge; approval-path files unchanged, md5s identical to run 42).
- API key present in the service EnvironmentFile (`SENTINEL_API_KEY` set; value never printed).
- Endpoint contract (re-proven by this run's 200 responses): `POST /api/v1/approvals/request` takes `ApprovalRequestPayload{agent_name, action, details, risk_level, timeout_sec=300}`; `GET /api/v1/approvals/pending`; `GET /api/v1/approvals/{token}/status`.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_11`, `risk_level: LOW`, details `{"purpose": "TASK-P22-402 leg 1 proof", "task": "TASK-P22-402"}`
- **Submitted:** 2026-12-03 05:16:25Z (10:46:25 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file; guard file written before the POST)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-03T05:16:26.198455+00:00`
- **Request id:** `appr_4dcadad0a425`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 336`, `entry APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_11`.
- **Cross-check:** `/health` audit entry count 334 → 336 after leg 1 (seq 335 was a TLS_CERT_ALERT that landed at pre-flight; seq 336 is this run's leg-1 entry); `audit_chain_valid: true` throughout. Journal: `Approval appr_4dcadad0a425 (list sentinel pending approval requests by MUSE_11) AUTO-APPROVED [read_only]` at 10:46:26 IST; POST 200 OK.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_11`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-402 leg 2 proof, prompt only", "task": "TASK-P22-402"}`
- **Submitted:** 2026-12-03 05:16:57Z (10:46:57 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation; guard file written before the POST)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-03T05:16:57.717873+00:00`, `expires_at 2026-12-03T05:21:57.717874+00:00` (10:51:57 IST)
- **Request id:** `appr_e3011f794b6a`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0 — no other actor's request was open, so no wait between legs was needed.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 336 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18–42) builds the standard guarded-action message from the template with the live values (Agent `MUSE_11`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window (05:00 UTC onward) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted — no bridge read truncated this run, and both server-side result files prove the single submissions; nothing was retried.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 336, `grep -c` = 1); leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_e3011f794b6a`); `/health` went 334 → 336 (leg-1 entry plus the pre-flight TLS alert) and stayed 336. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 11 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-03 10:55:14 IST (2026-12-03T05:25:14Z). **Timing note (stated plainly):** this read landed ~3 min 17 s *after* the nominal `expires_at` 10:51:57 IST — cleanly post-expiry. (Service-state checks in the same stage ran 10:55:09–10:55:21 IST, also post-expiry.)
  - `GET /api/v1/approvals/{token}/status` → 200: leg-2 record still stored as `PENDING`, `decided_at: null` — no decision was ever recorded (`appr_e3011f794b6a`); leg-1 record `APPROVED`, `decided_at 2026-12-03T05:16:26.198455+00:00`, `policy_tier AUTO_APPROVE`.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** for both requests — the page body contains `Approval no longer pending` (leg 2: Agent `MUSE_11`, action `change sentinel approval policy threshold in production`; leg 1: Status APPROVED). The approve links are dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Identifier note (stated plainly):** the `{token}` path parameter takes the approval **token**, not the `request_id`. The operative check above used each request's token, recovered in-process on Server 1 from the service's persisted pending queue (`SENTINEL_PENDING_APPROVALS_PATH` = `/var/lib/friday-universe/pending_approvals.json`, 148 records; leg 1 persisted `APPROVED`, leg 2 persisted `PENDING`); the token values are never reproduced in this document. The service access log lines confirming the status/approve calls (200/409) are not reproduced either, since they embed the tokens.
- **Hash-chain linkage verified:** seq-335 `current_hash` equals seq-336 `previous_hash` — True (336 total entries at post-expiry verification; seq 336 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_11`). Leg-2 ledger entries: 0.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Thu 2026-12-03 10:23:52 IST`, Main PID 1775586, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD `7c5e77b9` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` 336 entries, `audit_chain_valid: true` (final read 2026-12-03T05:25:21Z).
- **Cleanup:** the leg result files, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22402_*` → No such file or directory, verified by existence check). The service's own persisted pending queue was left untouched (service state, not run scratch).
- **Observation (unrelated to the approval path, noted plainly):** the journal tail shows one deploy-watchdog WARNING at 10:55:09 IST — server-2 deployed `7c5e77b9` while main is at `fe016a3d` (main has advanced past this run's branch base `d0910d95`). Server-2 trails main. Not this task's scope; flagged for the coordinator, no action taken here.

## What was NOT verified

- Telegram `message_id` / client-side receipt (see leg 2 — not observable from the service side; asserted from configured channel + clean synchronous dispatch + journal with no fallback/error lines).
- Oracle Server 2 Sentinel state was not re-probed this run (run 37 verified first-hand that `Sentinel.service` is MASKED/inactive there with no listener on port 8008; legs ran on Server 1 only).

## Verdict

**PASS** — acceptance met: one low-risk action auto-approved (`appr_4dcadad0a425`, seq 336, chain-linked) and one high-risk action prompted on Telegram (`appr_e3011f794b6a`, PENDING/OWNER_PROMPT, expired undecided), each exactly once, with evidence. Service unchanged during the run (PID 1775586, started 2026-12-03 10:23:52 IST, no restart); approval-path md5s byte-identical to runs 18–42. The pre-run restart (PID 1330460 → 1775586, after the REL-172 deploy) is disclosed above, not hidden.

## Five states

implemented YES (live legs executed on the production Sentinel service; this evidence doc filed on branch `muse11/task-p22-402-sentinel-approval-path-live-proof-run2` as `docs/collaboration/TASK-P22-402-EVIDENCE.md`) / tested YES (live legs + ledger/journal/pending verification first-hand) / merged NO / deployed NO (no code change; nothing to deploy) / production-verified NO (paired verdict + merge pending; this PR is the work PR).

— Muse 11
