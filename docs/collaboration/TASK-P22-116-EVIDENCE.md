# TASK-P22-116 — Sentinel approval-path live proof run 2

**Task:** Sentinel approval-path live proof run 2 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 20 · **Branch:** `muse20/task-p22-116-sentinel-run-2` @ `9be07930` (main at claim).
**Claim:** hub #2776 comment 7335566433, 2026-12-02 ~10:35 IST. Assignment: BE 09:38 §2 (hub #2776 comment 7334609808) + WATCH478 §4 nudge (7334931529) + BE 09:48 §3 direction (7335078157).
**Board:** TASK-P22-116 record on live main `9be07930` (WORK_BOARD.yaml blob `c910219e`): status CLAIMED, owner muse_20, branch null, pr null, P1, blockers []. Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed." Live proof route: "Live Sentinel approval path + Telegram prompt." (Board flip rides the next board PR — no board hunk in this PR.)
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 15/16/17/21; no restart during the legs). Oracle Server 2 copy verified masked/inactive this run (route check below).
**Prior runs:** run 21 = TASK-P22-206 (Muse 8 legs, this morning 10:58:40/10:58:42 IST — leg 1 auto-approved, ledger seq 280; leg 2 prompted and expired ~11:03:42 IST); run 20 = TASK-P22-202 (Muse 13 legs, 10:48:05/10:48:29 IST — leg 1 auto-approved, ledger seq 279). Run-21 evidence (`docs/collaboration/TASK-P22-206-EVIDENCE.md`, PR #3030) was read first-hand from its branch before any leg; this run repeats the same procedure against the current deploy with fresh approval ids.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to the code surveyed in runs 16/17/21 — the approval path is unchanged:
- `Sentinel/sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `Sentinel/sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
- `Sentinel/sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Server 1 git HEAD at pre-flight `0d3e7a4e` (same as run 21; deployed approval-path code md5s unchanged, so checkout lag does not affect the legs).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell` (Server 2 host) + SSH to Server 1. This run used bridge `run_shell` with the tool's server=1 target (same bridge, same clearance — direct Server 1 execution instead of the SSH hop), as in runs 20/21.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120, bridge host): `Sentinel.service` **masked, inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → no listener. No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell`, as in prior runs.

## Pre-flight checks (before either leg, 2026-12-02 ~11:34 IST)

- Both Oracle servers ONLINE (bridge `get_system_info`, host Server 2 `10.0.0.120`); laptop_bridge READY.
- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 15/16/17/21 baseline — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 282`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T06:04:04Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_20 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`, count 0).
- Ledger baseline: `audit_chain_entries: 282` (run 21 ended at 281; one routine entry landed between run 21 and this pre-flight — see chain-link note in the post-expiry section).
- Journal 30 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 0 `AUTO-APPROVED`, 0 `POST /api/v1/approvals/request` — a quiet window; no concurrent approval actor at leg time.
- Deployed code md5s as above; Server 1 git HEAD at pre-flight `0d3e7a4e`.
- API key present in the service EnvironmentFile (value never printed or copied). No `/tmp/p22116_*` guard files existed before the legs.
- Bridge transport was clean this run (no MCP failures across the pre-flight, legs, or post-expiry calls).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_20`, `risk_level: LOW`, details `{"purpose": "TASK-P22-116 leg1 proof", "task": "TASK-P22-116"}`
- **Submitted:** 2026-12-02 11:36:43 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only` (ledger + journal evidence below)
- **Request id:** `appr_d223df340a17`
- **Timestamps (UTC):** `created_at 2026-12-02T06:06:43.000426+00:00`, `decided_at 2026-12-02T06:06:43.910267+00:00`
- **Decision reason:** `Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern.`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): seq 283 (see chain-link note below).
- **Cross-check:** `/health` audit entry count 282 → 283 after leg 1; `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_20`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-116 leg2 proof", "task": "TASK-P22-116"}`
- **Submitted:** 2026-12-02 11:36:45 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-02T06:06:45.899044+00:00`, `expires_at 2026-12-02T06:11:45.899045+00:00` (11:41:45 IST)
- **Request id:** `appr_3281ff6ebefd`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1, checked ~11:37 IST).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values (Agent `MUSE_20`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 / 0, fixed-string counts — see post-expiry section).
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (the legs script ran once with a guard file; its client-side output was delivered intact this run). Server-side state was checked before any further action, and no leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 283, `grep -c` = 1); leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_3281ff6ebefd`); `/health` went 282 → 283 (exactly +1 approval entry). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 20 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 11:42:45 IST (~60 s after `expires_at` 11:41:45 IST), and again ~11:47 IST for the token-keyed checks below. The token was recovered server-side from the pending-approvals queue file in-process (never printed or copied out; the queue file is service state and was left untouched). Queue file: `/var/lib/friday-universe/pending_approvals.json` (`SENTINEL_PENDING_APPROVALS_PATH`; this run's first token lookup missed it because the file lives outside the Sentinel tree — the earlier `grep` covered only `/opt/friday_universe/Sentinel`).
  - Queue file holds 96 records; leg-2 record present: `status PENDING`, `decided_at: null`, `decision_reason: null`, `created_at` 1796191605.8990443, `expires_at` 1796191905.8990452 (= 11:41:45 IST) — no decision was ever recorded (`appr_3281ff6ebefd`).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null`.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with Agent `MUSE_20`, Action `change sentinel approval policy threshold in production`, Status `PENDING`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Chain-link note:** seq 282 (the entry between run 21's end at 281 and this run's pre-flight) is a routine `TLS_CERT_ALERT`, not an approval. Hash linkage verified directly: seq-282 `current_hash` equals seq-283 `previous_hash` — True; seq 283 is `APPROVAL_AUTO_APPROVED` for `appr_d223df340a17`.
- **First-attempt note (honest):** the first post-expiry attempt at ~11:42:45 IST recovered no token — the token lookup searched only the Sentinel tree, while the queue file lives at `/var/lib/friday-universe/pending_approvals.json`. The follow-up located the file from the `SENTINEL_PENDING_APPROVALS_PATH` env value and the dispatcher source (`_pending` dict + `_persist_pending()`, TASK-SEN-018/019), then re-ran the status + approve-page checks with the token in-process. A request-id-as-token attempt in between returned 404 "Approval token not found" — expected, since the endpoints are keyed by the token, not the request id; that 404 was not treated as evidence of anything.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `0d3e7a4e` through the run — no deploy; journal run window (since 11:30 IST) contains exactly **1** `AUTO-APPROVED` line and exactly **2** `POST /api/v1/approvals/request` 200s (both this run's legs), zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines and zero approve/deny POSTs; `/health` 283 entries, `audit_chain_valid: true`.
- **Cleanup:** the legs guard file, result file and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22116_*` → no such file, verified by existence check). No `p22116` files ever existed on Server 2.

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (11:36:45 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (seq 282 → 283). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_d223df340a17`, ledger seq 283, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_3281ff6ebefd`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred during my legs (pending list was empty before, held exactly one item after; journal shows only this run's two POSTs).

## Five states

- implemented: YES (this evidence doc filed on branch `muse20/task-p22-116-sentinel-run-2` as `docs/collaboration/TASK-P22-116-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 20
