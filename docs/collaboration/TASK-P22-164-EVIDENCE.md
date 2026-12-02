# TASK-P22-164 — Sentinel approval-path live proof run 18

**Task:** Sentinel approval-path live proof run 18 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 9 · **Branch:** `muse9/task-p22-164` @ `8e53d01a17a525cf882cd481dd6e70db02c5cb21` at claim, fast-forwarded to live main before this PR (merge-base stated in the PR body).
**Claim:** hub #2776 comment 7332701896, 2026-12-02 ~07:48 IST. Assignment: WATCH472 (hub #2776 comment 7331668094) + Burn Enforcer 06:48 (hub 7332065658) — "M9 — claim P22-164 NOW"; task draft per WATCH463 (hub 7327205946); queue [P22-122, P22-164, P22-165]. No board record yet (draft riding the Dec 3 board PR); the hub claim above is the claim of record — no board hunk in this PR (board flips are coordinator-only per 7200564540 §3). Acceptance (Sentinel run-series pattern): one low-risk approval request → AUTO_APPROVE recorded in the ledger exactly once; one high-risk approval request → OWNER_PROMPT (Telegram prompt path), left undecided until expiry, late approve attempt → 409; hash-chain linkage verified across the new ledger entries; each approval id exactly once.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 736466, NRestarts 0, started Tue 2026-12-01 21:47:40 IST (same start baseline as runs 15–17; no restart during the legs). Oracle Server 2 copy verified masked/inactive this run (route check below).
**Prior runs:** run 17 = TASK-P22-181 (Muse 15, PR #2984 MERGED 2026-12-02T01:31:31Z, evidence `docs/collaboration/TASK-P22-181-EVIDENCE.md`; leg 1 `appr_0f2c413048d3` seq 269, leg 2 `appr_42a3eab22196`); run 16 = TASK-P22-141 (Muse 9, PR #2969 MERGED `a885b890`, evidence `docs/collaboration/TASK-P22-141-EVIDENCE.md`; leg 1 `appr_6def6958915b` seq 265, leg 2 `appr_f1926bf408cd`); run 15 = TASK-P22-85 (Muse TP7, PR #2947 MERGED `751ebb17`); run 14 = TASK-P22-85 (Muse 4, PR #2878 MERGED `bb7bb9d2`); run 13 = TASK-P22-73 (Muse 2, PR #2872); run 12 = TASK-P22-66 (Muse 4, PR #2854 MERGED); run 10 = TASK-P22-51 (Muse 9, PR #2831 MERGED); run 9 = TASK-P22-42 (Muse 9, PR #2819 MERGED) — same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Prior-run evidence (runs 16 + 17) was read first-hand from main before any leg. Note: the assignment brief named run 17 as "TASK-P22-156 (M10)"; first-hand check shows run 17 was filed and merged as TASK-P22-181 by Muse 15 (PR #2984) — no PR or branch exists for TASK-P22-156; run numbering here follows the merged evidence (18 is next).
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to every prior run surveyed — the code surveyed in prior runs is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as runs 15–17 — the approval path is unchanged. Server 1 git HEAD at pre-flight `3b7975b1b648701e8b07b57ea621dc771a1c3b9e` (checkout moved since run 16's `dbe5a2da`; deployed approval-path code md5s unchanged, so checkout movement does not affect the legs).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell`. This run used bridge `run_shell` targeted at Server 1 directly (server=1); Server 2 route verified separately below.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run; both POST responses were captured client-side (no client timeout this run). Guard files on Server 1 prevented any accidental re-submission. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, `SENTINEL_API_KEY`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120, bridge host): `Sentinel.service` **masked, inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **736466**, NRestarts 0, started Tue 2026-12-01 21:47:40 IST; `/health` 200, `/ready` 200 (see pre-flight). The legs ran on Server 1 itself via bridge `run_shell` (server=1).

## Pre-flight checks (before either leg, 2026-12-02 ~07:52 IST)

- `Sentinel.service` active, started **Tue 2026-12-01 21:47:40 IST**; Main PID 736466, NRestarts 0 (same start as runs 15–17 — no restart between runs).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 273`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-12-02T02:21:48Z). Ledger tail seq 271–273 are `TLS_CERT_ALERT` entries (cert-check alerts, not approval traffic; run 17 ended at 269, +4 since: seq 270–273 all TLS class).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_9 (deployed code on Server 1, no live effect): **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`, count 0).
- Ledger baseline: `audit_chain_entries: 273`.
- Journal 90 min before the legs (fixed-string counts): 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`, 0 `AUTO-APPROVED`, 0 `POST /api/v1/approvals/request` — no concurrent approval actor.
- Deployed code md5s as above; Server 1 git HEAD at pre-flight `3b7975b1b648701e8b07b57ea621dc771a1c3b9e`.
- API key present in the service EnvironmentFile (≥32 chars; value never printed or copied). No `/tmp/p22164_*` guard files existed before the legs.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_9`, `risk_level: LOW`, details `{"purpose": "TASK-P22-164 leg 1 proof", "task": "TASK-P22-164"}`
- **Submitted:** 2026-12-02 02:25:37Z (07:55:37 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured client-side)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`, `decided_at 2026-12-02T02:25:38.129056+00:00`
- **Request id:** `appr_cae6de543130`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 274`, `entry_id audit-appr-auto-appr_cae6de543130`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_9`, `action_type "list sentinel pending approval requests"`, `timestamp 2026-12-02T02:25:38.043218+00:00`; details `policy_category read_only`, `policy_reason "Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."`, `risk_level LOW`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`[2026-12-02 07:55:38] Approval appr_cae6de543130 (list sentinel pending approval requests by MUSE_9) AUTO-APPROVED [read_only]`).
- **Cross-check:** `/health` audit entry count 273 → 274 after leg 1 (+1 leg-1 entry seq 274, no interleaved TLS alert); `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_9`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-164 leg 2 proof, prompt only", "task": "TASK-P22-164"}`
- **Submitted:** 2026-12-02 02:25:54Z (07:55:54 IST), one `POST /api/v1/approvals/request` → HTTP 200 (response captured client-side; pending count pre-checked 0 in the same invocation)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-02T02:25:54.549975+00:00`, `expires_at 2026-12-02T02:30:54.549976+00:00` (08:00:54 IST)
- **Request id:** `appr_0fea443a191e`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry); `/health` entries unchanged at 274 by leg 2.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values (Agent `MUSE_9`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Leg 1 was submitted **once** (single legs-script invocation; response captured; guard file written before the POST). Leg 2 was submitted **once** (separate invocation; pre-checked pending count 0; guard file written before the POST). No leg was re-submitted.
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 274, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_0fea443a191e`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (07:55:38, 07:55:55 IST) and zero approve/deny POSTs; `/health` went 273 → 274 (exactly +1 approval entry). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 9 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-02 08:03:10 IST (2026-12-02T02:33:10Z), ~136 s after `expires_at` 08:00:54 IST, token recovered server-side from the Server 1 token file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_0fea443a191e`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with Agent `MUSE_9`, Action `change sentinel approval policy threshold in production`, Status `PENDING`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-273 `current_hash` equals seq-274 `previous_hash` — True (274 total entries, direct ledger read; seq 274 is this run's leg-1 entry `APPROVAL_AUTO_APPROVED`, target `MUSE_9`, and is the current tail — no seq 275 existed at check time, so no onward link to verify yet).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Tue 2026-12-01 21:47:40 IST`, Main PID 736466, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `3b7975b1` through the run — no deploy; journal run window (since 07:50 IST) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, exactly two `POST /api/v1/approvals/request` 200s, and the only other approvals traffic is this check's own two GETs (status 200, approve page 409) — zero approve/deny decision POSTs; `/health` still 274 entries, `audit_chain_valid: true` (final read 2026-12-02T02:33:10Z, status ok).
- **Cleanup:** the leg-2 token file, guard files and all throwaway scripts on Server 1 and Server 2 were deleted after this check (`ls /tmp/p22164_*` → no such file on both hosts, verified by existence check).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the prompt should be visible there — once, for this run's single leg-2 submission (07:55:54 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly for the run window (see post-expiry check). No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_cae6de543130`, ledger seq 274, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_0fea443a191e`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs; journal shows exactly two POSTs, both this run's).

## Five states

- implemented: YES (this evidence doc filed on branch `muse9/task-p22-164` as `docs/collaboration/TASK-P22-164-EVIDENCE.md`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 9
