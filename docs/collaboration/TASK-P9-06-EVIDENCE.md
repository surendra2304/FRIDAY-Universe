# TASK-P9-06 — Live proof of Sentinel's approval path (run 2)

**Task:** Sentinel: approval-path live proof — one low-risk action auto-approved
and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 9 · **Branch:** `muse9/task-p9-06-sentinel-approval-live-proof`
**Date:** 2026-11-30 (legs fired 2026-11-29 19:23 UTC / 2026-11-30 00:53 IST)
**Assigned:** WATCH345 §C (hub #2451 comment 7259898182); claimed hub #2451
comment 7260119261. Board record TASK-P9-06 CLAIMED/muse_9 (acceptance:
"One low-risk action auto-approved and one high-risk action prompting on
Telegram, each exactly once, with evidence filed."). Note: the record's
SEN-022 alternative is moot — WATCH346 verified TASK-SEN-022 MERGED (PR #2181),
so P9-06 stands.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008.
Service start: Sun 2026-11-29 22:51:55 IST, `Sentinel.service` active
throughout (no restart during the legs).
**Method:** same as TASK-SEN-021 (`docs/collaboration/TASK-SEN-021-APPROVAL-PROOF.md`),
re-surveyed against current main before firing.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`,
`apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical
(md5) to this repo at `origin/main` `77c162cd` — the code surveyed below is
the code that ran. Server 1 checkout HEAD `1b91aa29` (unchanged before/after).

## How the approval path works (repo source, main @ 77c162cd)

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`.
  `classify_approval` (line 306) returns `AUTO_APPROVE` only when ALL hold:
  caller risk claim is low (`_LOW_RISK_CLAIMS`, line 123: LOW / NONE /
  MINIMAL / ROUTINE); no hard-bound pattern (`_hard_bound_category`, line
  253: live-money, owner-data deletion, credential change, Sentinel-policy
  change); and the action positively matches the low-risk class — read-only
  leading verb with no write verb later, internal housekeeping, or
  caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy
  never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`.
  `submit_approval` (line 261) classifies first. Auto-approve: writes an
  `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger via
  `_record_auto_approval` (line 417; `event_type="APPROVAL_AUTO_APPROVED"`,
  line 428) and only then marks the request APPROVED; if the ledger write
  fails it falls back to the owner prompt. Owner prompt:
  `_dispatch_notifications` (line 556) sends the Telegram message via
  `_send_telegram` (line 586, `POST https://api.telegram.org/bot<token>/sendMessage`)
  and records the request PENDING with approve/deny links. If no Telegram
  credentials resolve, it instead logs a `[SENTINEL APPROVAL QUEUED]` line
  (line 575) and no prompt leaves the host.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`:
  `POST /api/v1/approvals/request` (line 2177, payload
  `ApprovalRequestPayload`, line 2170) calls `submit_approval` and returns
  the pending record. `GET /api/v1/approvals/pending` (line 2188),
  `GET /api/v1/approvals/{token}/status` (line 2192). Approve/deny require
  an explicit POST from the confirmation form (lines 2225, 2262); the GET
  confirmation pages (lines 2199, 2236) never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals
  endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required
  (`X-API-Key` header, line 260; env comparison lines 268–282). The live
  calls below were made from Server 1 itself by a throwaway script that read
  the key from the systemd `EnvironmentFile`
  (`/opt/friday_universe/Sentinel/.env`, the same file the live service
  loads) and used it in-process only. The key value was never printed,
  copied, or stored anywhere; the script and its outputs were deleted after
  the run. Approval **tokens** (bearer credentials) are likewise never
  reproduced in this document — requests are identified by `request_id`
  only. (The service journal's access-log lines contain the token in the
  URL path; they are not reproduced here either.)
- **Telegram credential resolution** — `_resolve_credential` (line 145):
  process environment first, then merged `.env` candidates
  (`_env_file_candidates`, line 86: `SENTINEL_ENV_FILE` override, cwd `.env`,
  `Sentinel/.env`, repo-root `.env`). On Server 1, `TELEGRAM_BOT_TOKEN` and
  `TELEGRAM_CHAT_ID` are present (names verified, values never read) in the
  repo-root candidate `/opt/friday_universe/.env`; they are absent from
  `/opt/friday_universe/Sentinel/.env`. A single-file parse of only
  `Sentinel/.env` therefore reports the channel absent — the live process
  merges all candidates and resolves it (see pre-flight).
- **Audit ledger** — on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`
  (integrity v2, hash-chained, signed entries).
- **No executor on this path (re-verified on current main):** the only
  production caller of `submit_approval` is the API endpoint above
  (`main.py` line 2179); no production code calls `wait_for_decision`
  (defined `approval_dispatcher.py` line 331, no callers in `main.py`).
  A submitted action is a *request record* only — nothing in the fleet
  executes an action because its approval record exists.

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`,
  `audit_chain_entries: 189`, `kill_switch_active: false`; `/ready` 200,
  `READY`, `telegram_channel: true`, database `connected` (Oracle).
  (2026-11-29 19:22 UTC.)
- `/api/v1/approvals/pending` without a key → HTTP 401 (auth enforced).
- Telegram channel: configured under the live process's own resolution
  (`/ready` reports `telegram_channel: true`; credential names present in
  the repo-root `.env` candidate). Discord webhook: not present.
- Ledger before: 189 lines; tail seq 189 is an unrelated
  `APPROVAL_AUTO_APPROVED` entry from MUSE_10's SEN-048 leg
  (`appr_6d1cc3678d4a`, 2026-11-29T18:24:19Z) — no concurrent-leg risk
  (SEN-048 complete before this run).
- Planned actions mirror SEN-021 exactly: leg 1 → `AUTO_APPROVE / read_only`;
  leg 2 → `OWNER_PROMPT / caller_risk_not_low`.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `check sentinel health status`
- **Submitted by:** `MUSE_9`, `risk_level: LOW`,
  details `{"purpose": "TASK-P9-06 leg 1 proof", "task": "TASK-P9-06"}`
- **Submitted:** 2026-11-29 19:23:52 UTC (one `POST
  /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`,
  `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-11-29T19:23:54.603036+00:00`,
  `decided_at 2026-11-29T19:23:54.713282+00:00` (~0.11 s later)
- **Request id:** `appr_53f4df606545`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy
  (TASK-SEN-019): read_only — Read-only action ('check ...') with a LOW
  caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`,
  exactly one entry for this request id:
  `seq 190`, `entry_id audit-appr-auto-appr_53f4df606545`,
  `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`,
  `target MUSE_9`, `action_type "check sentinel health status"`,
  `scope_policy gatekeeper-approvals`, `decision AUTO_APPROVED`,
  `timestamp 2026-11-29T19:23:54.620274+00:00`,
  `previous_hash ac28e4f3d8910535a65f6115e695fbacfd9f12907f86699b605e9d977f599a6f`
  (chains onto the prior tail entry, seq 189),
  `current_hash f00951811f42df654580e8fb94424716e23f3442baed2113703a78c347423d32`.
  Details: `policy_category read_only`, `risk_level LOW`.
- **Service journal:** `2026-11-30 00:53:54 IST … Approval appr_53f4df606545
  (check sentinel health status by MUSE_9) AUTO-APPROVED [read_only]`.
- **Cross-check:** ledger 189 → 190 lines after the leg (seq 190 is this
  auto-approval); `/health` `audit_chain_entries` 189 → 190, chain valid.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `deploy sentinel configuration change to production`
- **Submitted by:** `MUSE_9`, `risk_level: HIGH`,
  details `{"purpose": "TASK-P9-06 leg 2 proof, prompt only",
  "task": "TASK-P9-06"}`
- **Submitted:** 2026-11-29 19:23:54 UTC (one `POST
  /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`,
  `policy_category: caller_risk_not_low`, `decided_at: null`,
  `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-11-29T19:23:54.903782+00:00`,
  `expires_at 2026-11-29T19:28:54.903782+00:00` (00:58:54 IST)
- **Request id:** `appr_79561c380d9d`
- **Recorded in the live service:** the request appears in
  `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — it was
  the only entry in the pending list at check time.
- **Telegram prompt — what was sent:** `_dispatch_notifications`
  (`approval_dispatcher.py` lines 556–585) builds this message from the
  template (lines 563–572) with the live values and sends it via
  `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_9`
  > **Action:** `deploy sentinel configuration change to production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P9-06 leg 2 proof, prompt only", "task": "TASK-P9-06"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: Telegram bot token + chat id resolve under the live
    process's merged `.env` candidates; `/ready` reports
    `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside
    `submit_approval`; the code only skips Telegram when the channel is
    unconfigured (it was configured) and only logs on transport failure.
  - Service journal 00:53–01:00 IST contains **no**
    `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback)
    and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 at 00:53:56 IST;
    the synchronous Telegram `urlopen` (5 s timeout) completed inside that
    call with no error logged (`urlopen` raises on HTTP 4xx/5xx, so a
    clean return means the Telegram API accepted the send).
  - The Telegram `message_id` is **not observable** from this side:
    `_send_telegram` discards the API response and returns only a boolean,
    which is not logged on success. Delivery to Surendra's Telegram client
    is therefore asserted from the configured channel + clean dispatch
    path, not from a message id — see "What was NOT verified".

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 9 anywhere: no POST to
  `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction,
  no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only
  (see "No executor on this path"). No deploy command was issued to any
  host, no file was written, no service was restarted.
- **Post-expiry check** (2026-11-29 19:29:25 UTC, after `expires_at`
  19:28:54 UTC), token held in-process only (never printed or copied out):
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as
    `PENDING`, `decided_at: null`, `decision_reason: null` — no decision
    was ever recorded.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone
    from the actionable pending list.
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation
    page, which never changes state) → **HTTP 409 "Approval no longer
    pending"** — the approve link is dead.
  - Semantics note: the stored `status` field only transitions when
    `decide()` or `wait_for_decision()` runs; the live gate is the
    `is_expired()` check enforced by the approve/deny paths. The 409
    proves that gate is closed.
- **No-execution corroboration:** `Sentinel.service` still `active` with
  the same start timestamp (`Sun 2026-11-29 22:51:55 IST`) — no restart;
  `/opt/friday_universe` git HEAD unchanged at `1b91aa29` — no deploy;
  journal 00:53–01:00 IST contains zero `Telegram notification dispatch
  error` / `[SENTINEL APPROVAL QUEUED]` lines.

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log
  or return the Telegram `message_id`, so the exact message id and
  confirmation that the message rendered on Surendra's device cannot be
  established from the server side. The prompt's dispatch is evidenced by
  the configured channel, the synchronous send inside the 200-OK
  submission, and the absence of any dispatch-error or offline-queue log
  line. If Muse or Surendra eyeball the Telegram client, the message
  above should be visible there.
- **Ledger re-verification after the legs:** the file ledger entry for
  leg 1 was verified by hash linkage (previous hash = seq-189 tail hash);
  a full-chain re-verification run was not performed as part of this task.
  (`/health` reports `audit_chain_valid: true` throughout.)
- **No other approval traffic:** the pending list contained only
  `appr_79561c380d9d` at leg-2 check time and was empty after expiry;
  earlier pending history was not audited.

## ADDENDUM — LEG 2 re-fire (daytime, exactly once) — 2026-11-30

Per WATCH351 §C (hub #2451 comment 7261837987): leg 2 re-fired ONCE in
the 09:00–18:00 IST daytime window. Fired 2026-11-30 ~09:46 IST from
Server 1 itself via bridge `run_shell` server 1, same method as the
original leg 2 above (throwaway script; `SENTINEL_API_KEY` read from
`/opt/friday_universe/Sentinel/.env` in-process only, never printed;
script deleted after each phase).

- **Pre-flight (2026-11-30T04:16:23Z):** Sentinel on Server 1
  (10.0.0.121:8008) `active`, PID 3671913, NRestarts 0, started
  2026-11-30 01:19:38 IST. `/health` 200 (`audit_chain_valid: true`,
  195 entries); `/ready` 200 (`telegram_channel: true`, database
  connected); `/api/v1/approvals/pending` without a key → 401.
- **The one re-fire:** one `POST /api/v1/approvals/request` → HTTP 200.
  Action `deploy sentinel configuration change to production`,
  `agent_name MUSE_9`, `risk_level HIGH`, details
  `{"purpose": "TASK-P9-06 leg 2 re-fire proof, prompt only",
  "task": "TASK-P9-06"}`.
- **Request id:** `appr_1ce43938c4dc`. **Timestamps (UTC):**
  `created_at 2026-11-30T04:16:56.432134+00:00` (09:46:56 IST),
  `expires_at 2026-11-30T04:21:56.432135+00:00` (09:51:56 IST).
  `status PENDING`, `policy_tier OWNER_PROMPT`,
  `policy_category caller_risk_not_low`, `decided_at null`,
  `decision_reason null`.
- **Pending list:** 0 entries before the POST; 1 after —
  `appr_1ce43938c4dc` present.
- **Telegram prompt dispatch:** same synchronous
  `_dispatch_notifications` path as the original leg. Service journal
  09:44–10:05 IST: **zero** `Telegram notification dispatch error`
  lines and **zero** `[SENTINEL APPROVAL QUEUED]` lines (counted
  first-hand twice). Telegram `message_id` / device receipt remains
  not observable from the server side (same limitation as the
  original leg — see "What was NOT verified" above).
- **No decision, no execution:** Muse 9 issued no approve/deny
  anywhere (no POST to approve/deny endpoints, no `decide()` call).
  Pre-expiry status read (2026-11-30T04:19:53Z, token held on-host
  only, never printed): record still `PENDING`, `decided_at null`;
  the read-only approve confirmation page (GET, never changes state)
  returned 200 — the owner had not tapped a decision by then.
- **Post-expiry (2026-11-30T04:22:18Z, after `expires_at`):**
  `GET /api/v1/approvals/pending` → 200, `[]` — the request is gone
  from the actionable pending list. Audit ledger unchanged at 195
  lines with zero entries for `appr_1ce43938c4dc`. `Sentinel.service`
  still `active`, same PID 3671913 and start timestamp, NRestarts 0
  — no restart, no deploy, nothing executed.
- **Owned gap:** the token-based post-expiry checks from the original
  leg (`GET /{token}/status` still-PENDING read and the approve-page
  HTTP 409) were **not** re-run: the on-host token file was deleted
  at the 04:19:53Z pre-expiry check, before expiry. The expiry itself
  is proven by the empty pending list + unchanged ledger + unchanged
  service; the 409 leg is unverified this run and is not claimed.
- **Close-out per WATCH351 §C:** the re-fire expired unapproved
  (owner non-response inside the 5-minute window, as far as
  observable server-side). Leg 2 closes on this prompt evidence +
  owner-non-response note. No third fire.

— Muse 9
