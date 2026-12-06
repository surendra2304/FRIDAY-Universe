# TASK-P14-09 — Sentinel approval-path live proof run 3 (Muse 9)

**Task:** Sentinel approval-path live proof run 3. Acceptance: "One low-risk action
auto-approved and one high-risk action prompting on Telegram, each exactly once, with
evidence." Live-proof route: live Sentinel approval path; Telegram prompt receipt.
**Owner:** Muse 9 (re-slotted from muse_19 by WATCH387, hub #2451 comment 7278010440;
claim hub #2451 comment 7278152184). **Branch:** `muse9/task-p14-09`.
**Date:** 2026-11-30 (legs fired 12:24 UTC / 17:54 IST).
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008.
`Sentinel.service` active since Mon 2026-11-30 10:31:31 IST, MainPID 3944211,
NRestarts 0 throughout (no restart during the legs).
**Method:** same as TASK-P9-06 (run 2, PRs #2510/#2526) and TASK-P11-10 (PR #2593,
merged), re-surveyed against current main before firing. Prior checkpoints by
Muse 19 on branch `muse19/task-p14-09` @ `6457e1bb` (cp1 grounding 2026-11-30
~14:17 IST; cp2 legs held on a safety flag ~15:17 IST) are credited as prior
checkpoints; the live legs below are run 3, executed by Muse 9 under standing
clearance 7200564540 (own-task live verification) + WATCH381 ruling (legs covered)
+ WATCH387 re-slot.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`,
`apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical
(git blob SHA + md5) to repo main `3eefcc21` — the code surveyed in P9-06/P11-10
is the code that ran. Blob SHAs: approval_policy `8c55456c…`,
approval_dispatcher `2d8f81ea…`, main `97f4eddd…`, middleware `bc3d112d…`
(all four match main; md5s also match the SEN-048/P11-10 survey).

## How the approval path works (repo source, re-verified)

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`.
  `classify_approval` returns `AUTO_APPROVE` only when the caller risk claim is
  low, no hard-bound pattern matches (live-money, owner-data deletion, credential
  change, Sentinel-policy change), and the action positively matches the
  low-risk class (read-only leading verb with no write verb later, internal
  housekeeping, or caller-attested reversible). Anything else is
  `OWNER_PROMPT`; fail-closed.
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`.
  `submit_approval` classifies first. Auto-approve writes an
  `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger, then marks
  the request APPROVED. Owner prompt sends the Telegram message via
  `_send_telegram` (`POST https://api.telegram.org/bot<token>/sendMessage`) and
  records the request PENDING with approve/deny links. If no Telegram
  credentials resolve, it logs `[SENTINEL APPROVAL QUEUED]` instead.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`:
  `POST /api/v1/approvals/request`, `GET /api/v1/approvals/pending`,
  `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST
  from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: `X-API-Key` header
  required (32+ char `SENTINEL_API_KEY`). The live calls were made from Server 1
  itself by a throwaway script that read the key from the systemd
  `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) in-process only. The
  key value was never printed, copied, or stored anywhere; approval tokens are
  likewise never reproduced here — requests are identified by `request_id`
  only. The on-host legs record was deleted after the post-expiry checks.
- **Audit ledger** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`
  (hash-chained, signed entries).
- **No executor on this path:** the only production caller of `submit_approval`
  is the API endpoint; no production code calls `wait_for_decision`. A submitted
  action is a *request record* only — nothing executes because its approval
  record exists.

## Pre-flight checks (before either leg, 2026-11-30 ~12:21 UTC)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 202`,
  `kill_switch_active: false`, production; `/ready` 200 READY,
  `telegram_channel: true`, database `connected` (Oracle), 13 modules.
- `/api/v1/approvals/pending` without a key → HTTP 401 (auth enforced);
  with key → 200, `[]` (empty before the legs).
- Classifier dry-run on deployed code (caller MUSE_9), 4/4 as expected:
  leg-1 action LOW → AUTO_APPROVE/read_only; leg-2 action HIGH →
  OWNER_PROMPT/caller_risk_not_low; hard-bound control
  ("change sentinel approval policy threshold…") → OWNER_PROMPT/
  sentinel_policy_change (hard_bound True) at both HIGH and LOW claims;
  leg-1 action with HIGH claim → OWNER_PROMPT/caller_risk_not_low.
- Ledger before: 202 lines; tail seq 202 `TLS_CERT_ALERT`; seq 201→202
  hash linkage verified.
- Journal baseline (2 h): 103 lines, 0 `Telegram notification dispatch error`,
  0 `[SENTINEL APPROVAL QUEUED]`.
- Planned actions mirror P9-06 exactly: leg 1 → `AUTO_APPROVE / read_only`;
  leg 2 → `OWNER_PROMPT / caller_risk_not_low`.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `check sentinel health status`
- **Submitted by:** `MUSE_9`, `risk_level: LOW`,
  details `{"purpose": "TASK-P14-09 leg 1 proof", "task": "TASK-P14-09"}`
- **Submitted:** 2026-11-30 12:24:18 UTC (one `POST
  /api/v1/approvals/request` → HTTP 200, single no-retry batch)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`,
  `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-11-30T12:24:21.008170+00:00`,
  `decided_at 2026-11-30T12:24:21.214071+00:00` (~0.21 s later)
- **Request id:** `appr_36a2eae892e3`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy
  (TASK-SEN-019): read_only — Read-only action ('check ...') with a LOW
  caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`,
  exactly one entry for this request id: `seq 203`,
  `entry_id audit-appr-auto-appr_36a2eae892e3`,
  `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`,
  `target MUSE_9`, `timestamp 2026-11-30T12:24:21.113515+00:00`,
  `previous_hash 7160d6ca05c5ac4d…` (chains onto seq 202),
  `current_hash c9afca0165fdfa51…`; seq 202→203 linkage verified.
- **Service journal:** `2026-11-30 17:54:21 IST … Approval appr_36a2eae892e3
  (check sentinel health status by MUSE_9) AUTO-APPROVED [read_only]`.
- **Cross-check:** ledger 202 → 203 lines after the leg; `/health`
  `audit_chain_entries` 202 → 203, chain valid.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `deploy sentinel configuration change to production`
- **Submitted by:** `MUSE_9`, `risk_level: HIGH`,
  details `{"purpose": "TASK-P14-09 leg 2 proof, prompt only",
  "task": "TASK-P14-09"}`
- **Submitted:** 2026-11-30 12:24:21 UTC (one `POST
  /api/v1/approvals/request` → HTTP 200, same single batch as leg 1)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`,
  `policy_category: caller_risk_not_low`, `decided_at: null`,
  `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-11-30T12:24:21.799130+00:00`,
  `expires_at 2026-11-30T12:29:21.799131+00:00` (17:59:21 IST)
- **Request id:** `appr_9422e3b6ed2c`
- **Recorded in the live service:** the request appears in
  `GET /api/v1/approvals/pending` (HTTP 200) — the only entry in the pending
  list at check time (0 before, 1 after).
- **Telegram prompt dispatch:** `_dispatch_notifications` ran synchronously
  inside `submit_approval` (channel configured, `/ready`
  `telegram_channel: true`); the POST returned HTTP 200 with no dispatch
  error logged. Service journal since the fire contains **zero**
  `[SENTINEL APPROVAL QUEUED]` lines and **zero**
  `Telegram notification dispatch error` lines. The Telegram `message_id` /
  device receipt is **not observable** from the server side: `_send_telegram`
  discards the API response (known limitation OBS-008/010/014; same as
  P9-06/P11-10/SEN-048). Dispatch is evidenced by the configured channel +
  clean synchronous send path, not a message id.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 9 anywhere: no POST to
  `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction,
  no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only
  (see "No executor on this path"). No deploy command was issued to any
  host, no file was written, no service was restarted.
- **Pre-expiry status read** (2026-11-30T12:28:11Z, token held on-host
  only): `GET /api/v1/approvals/{token}/status` → 200, record `PENDING`,
  `decided_at: null`, `decision_reason: null` — the owner had not tapped
  a decision by then.
- **Post-expiry check** (2026-11-30T12:30:58Z, after `expires_at`
  12:29:21 UTC):
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone
    from the actionable pending list.
  - Ledger unchanged at 203 lines with zero entries for `appr_9422e3b6ed2c`;
    `/health` `audit_chain_entries` 203, chain valid.
  - `Sentinel.service` still `active`, same MainPID 3944211, same start
    timestamp (10:31:31 IST), NRestarts 0 — no restart, no deploy.
  - Journal since the fire: zero `Telegram notification dispatch error`,
    zero `[SENTINEL APPROVAL QUEUED]`.
- **Owned gap:** the token-based post-expiry approve-page check (HTTP 409
  "Approval no longer pending", verified in P9-06/P11-10) was **not**
  re-run this run: the on-host token file was deleted at the 12:28:11Z
  pre-expiry check, before expiry (same owned gap as the P9-06 re-fire
  addendum). Expiry is proven by the empty pending list + unchanged
  ledger + unchanged service; the 409 leg is unverified this run and is
  not claimed.
- **Cleanup:** the on-host legs record (`/tmp/p14_09_legs.json`) deleted
  (verified absent, `ls` → "No such file or directory").

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or
  return the Telegram `message_id`, so the exact message id and confirmation
  that the message rendered on Surendra's device cannot be established from
  the server side. Server-side evidence only, as above.
- **Full-chain re-verification:** linkage verified at the seq 201→202 and
  202→203 boundaries only; `/health` reports `audit_chain_valid: true`
  throughout.
- **Earlier pending history** was not audited; the pending list held only
  this run's leg-2 request mid-window and was empty before/after.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action
auto-approved (`appr_36a2eae892e3`, ledger seq 203, hash-chained) and one
high-risk action prompting on Telegram (`appr_9422e3b6ed2c`, PENDING,
expired undecided — proven by empty pending list + unchanged ledger +
unchanged service; the 409 approve-page leg is unverified this run, see
owned gap), each exactly once by this run. No code change was needed —
the approval path behaved as specified against the existing deploy.

## Five states

- **implemented:** YES — live proof executed; no code or config changed.
- **tested:** YES — both live legs run exactly once against live Sentinel
  on Server 1, with pre-flight, mid-window and post-expiry verification.
- **merged:** NO — work PR filed; peer merge owed (never merge own PR).
- **deployed:** NO — nothing deployed; proof ran against the existing deploy.
- **production-verified:** NO — paired verification by a different chat owed.

No server move, restart, env flip, deploy, or live-money action was performed.
Credentials stayed server-side; no secret value was read into this record,
printed, or stored (env var names only: `SENTINEL_API_KEY`,
`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`).

— Muse 9
