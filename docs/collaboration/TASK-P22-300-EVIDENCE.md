# TASK-P22-300 — Sentinel approval-path live proof run 33

**Task:** Sentinel approval-path live proof run 33 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 15 · **Branch:** `muse15/task-p22-300-sentinel-run33` @ live main `70048d3e` at claim.
**Claim:** hub #2776 comment 7349300746, 2026-12-02 ~20:23 IST. Assignment WATCH508 §4 (hub 7348915178, BE 20:05) — claim as head. Board verified first-hand on live main `70048d3e`: TASK-P22-300 CLAIMED / muse_15 / P1. Acceptance on the record: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live proof route on the record: "Live Sentinel.service on Oracle Server 1 + Telegram" — the board PR #25 route correction (Server 2 → Server 1) is already reflected; verified first-hand again this run. No board hunk in this PR (board flips are coordinator-only).
**Prior runs:** run 32 = TASK-P22-290 (Muse 17, PR #3172 is its successor task P22-288 — see note below); run 31 = TASK-P22-280 (Muse 15, PR #3143 MERGED, leg 1 ledger seq 302); run 30 = TASK-P22-275 (Muse TP8, PR #3126, leg 1 ledger seq 298); run 29 = TASK-P22-267 (Muse TP1, PR #3119 MERGED, leg 1 ledger seq 296). Ledger baseline reconciliation: run 31 ended at 302 entries; this run's pre-flight read 314 — the +12 are seq 303–304, 306–312 `TLS_CERT_ALERT`s (9), seq 305 run-32 leg 1 (`appr_ffe95429ad7f`, MUSE_17), seq 313 a MUSE_14 leg 1 (`appr_3076a95cb473`, 21:27:20 IST, another worker's action, not this task). No entries since = baseline 314.

## Bridge outage and recovery (the stall, now cleared)

- **Blocked 20:58–21:57 IST:** three read-only bridge calls failed ~20:58–21:01 IST (`MCP request did not complete`), corroborated fleet-wide (TP9, M002, M1, M7); stall posted hub 7350499741 (~21:02 IST). Re-probe 21:57 IST failed the same way.
- **Recovered by this run 22:56 IST:** `get_system_info` succeeded first try (~4 s): bridge v1.30.0, both Oracle servers ONLINE, `laptop_bridge: READY`. `run_shell` to Server 1 then worked throughout (one 120 s timeout on an unbounded `find` — my own command, not the bridge — and one fast transport failure, both read-only pre-flight calls retried with no live effect).
- **TP8's 21:34 IST recovery report (hub 7351680384) is consistent with a flap:** the bridge recovered, then failed again at the 21:57 probe, then recovered again by 22:56 IST. Root cause of the flapping remains unestablished.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured server-side (result files on Server 1, so a dropped bridge result cannot force a re-submission). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (bridge host): not re-probed this run for Sentinel (bridge host itself answered `get_system_info` fine). Run 31 established first-hand that no Sentinel service runs there (`Sentinel.service` inactive, `curl 127.0.0.1:8008` → HTTP 000); the legs ran on Server 1, as in runs 27–31.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1330460**, NRestarts 0, started **Wed 2026-12-02 18:39:53 IST** — the same process as run 31, no restart during the stall or the legs; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).
- **Unit-name note:** `systemctl is-active sentinel` (lowercase) reports inactive — the unit is `Sentinel.service` (capital S). The lowercase query hits a nonexistent unit name, not the service. First-hand: `Sentinel.service` active, MainPID 1330460, and PID 1330460 is the `uvicorn sentinel.apps.api.main:app --port 8008` process listening on 0.0.0.0:8008 (elapsed 04:18:07 at probe).

## Pre-flight checks (before either leg, 2026-12-02 ~22:57–23:02 IST)

- `Sentinel.service` active, started **Wed 2026-12-02 18:39:53 IST**; Main PID 1330460, NRestarts 0.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 314`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T17:27:47Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_15 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)` returning `ApprovalClassification(tier, category, reason, hard_bound)`.
- Pending list pre-check: 0 (HTTP 200, `[]`). No wait needed.
- Ledger baseline: `audit_chain_entries: 314`. Tail seq 301–314 verified first-hand with hash linkage 301 → 314 all True (seq 302 run-31 leg 1, seq 305 run-32 leg 1, seq 313 MUSE_14 leg 1, rest `TLS_CERT_ALERT`).
- Deployed code md5s — byte-identical to runs 18/20/23/26/27/29/30/31:
  - `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
  - `sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21
- Server 1 `/opt/friday_universe` git HEAD at pre-flight `c11921315d4ec35be63c06f51f89cffbaf3684f7` (fleet workspace moved on from run 31's `9b5b23b6`; approval-path files unchanged, md5s identical).
- API key present in the service EnvironmentFile (43 chars; value never printed or copied). No `/tmp/p22300_*` guard files existed before the legs.
- Endpoint schema as verified first-hand in run 29 from deployed `main.py` (~line 2177): `ApprovalRequestPayload{agent_name, action, details={}, risk_level='GUARDED', timeout_sec=300.0}`; `GET /api/v1/approvals/{token}/approve` renders a confirmation page without changing state (409 `Approval no longer pending` when expired).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_15`, `risk_level: LOW`, details `{"purpose": "TASK-P22-300 leg 1 proof", "task": "TASK-P22-300"}`
- **Submitted:** 2026-12-02 17:33:16Z (23:03:16 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side in the result file)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T17:33:17.415494+00:00`
- **Request id:** `appr_7051861be694`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 315`, `entry_id audit-appr-auto-appr_7051861be694`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_15`, `previous_hash` = seq 314 `current_hash` (chain links — verified below).
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request in this run's window (23:03:17 IST; the other AUTO-APPROVED line since 17:30Z is MUSE_14's 21:27:20 IST leg 1, not this run).
- **Cross-check:** `/health` audit entry count 314 → 315 after leg 1 (+1 leg-1 entry seq 315, no interleaved entry); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_15`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-300 leg 2 proof, prompt only", "task": "TASK-P22-300"}`
- **Submitted:** 2026-12-02 17:33:32Z (23:03:32 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured server-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`
- **Timestamps (UTC):** `created_at 2026-12-02T17:33:32.303107+00:00`, `expires_at 2026-12-02T17:38:32.303108+00:00` (23:08:32 IST)
- **Request id:** `appr_742391c61c7e`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1). Pending count before submission was 0.
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 315 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to runs 18/20/23/26/27/29/30/31) builds the standard guarded-action message from the template with the live values (Agent `MUSE_15`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured server-side; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 315, `grep -c` = 1) and one journal AUTO-APPROVED line in this run's window; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_742391c61c7e`); the journal since 17:30Z shows exactly **two** `POST /api/v1/approvals/request` 200s in this run's window (23:03:20 and 23:03:35 IST, both this run's — the other two in the window are MUSE_14's 21:27:20/21:27:35 IST legs) and zero approve/deny POSTs; `/health` went 314 → 315 (leg-1 entry), then 316 via an unrelated `TLS_CERT_ALERT` seq 316 that landed after the legs. **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 15 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 23:10:48 IST (2026-12-02T17:40:48Z). **Timing note (stated plainly):** this read landed ~2 m 16 s *after* the nominal `expires_at` 23:08:32 IST — cleanly post-expiry. A first attempt at 23:09:43 IST (~71 s after expiry) hit a 15 s read timeout on the status endpoint and aborted before any check completed; the service was alive (`/health` 200 at 23:10:16 IST, same PID/start, no restart) and the retry completed first try with 30 s timeouts. No timing anomaly in the record itself.
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_742391c61c7e`, `expires_at 2026-12-02T17:38:32.303108+00:00`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body contains `Approval no longer pending` (Agent `MUSE_15`, action `change sentinel approval policy threshold in production`, Status PENDING).
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths and the pending-list filter (`expires_at > now`). The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-314 `current_hash` equals seq-315 `previous_hash` — True (315 total entries at leg-1 verification; seq 315 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_15`).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Wed 2026-12-02 18:39:53 IST`, Main PID 1330460, NRestarts 0) — no restart during the legs; S1 `/opt/friday_universe` git HEAD `c1192131` unchanged during the run, and the four approval-path md5s are the pre-flight md5s; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s in this run's window, and zero approve/deny decision POSTs; `/health` 316 entries (315 after leg 1, +1 unrelated `TLS_CERT_ALERT` seq 316 landed 17:34–17:40Z), `audit_chain_valid: true` (final read 2026-12-02T17:40:48Z).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22300_*` → none remaining, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 314 → 315, see leg 1). No separate full-chain run was performed as part of this task.
- **Bridge flapping root cause:** the bridge recovered by 22:56 IST after failing 20:58–21:57 IST; the root cause of the flapping remains unestablished (fleet-wide corroboration, TP8's 21:34 recovery report, then re-failure at 21:57). A separate reliability probe is owed, not part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_7051861be694`, ledger seq 315, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_742391c61c7e`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs in this run's window, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `muse15/task-p22-300-sentinel-run33` as `docs/collaboration/TASK-P22-300-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 15
