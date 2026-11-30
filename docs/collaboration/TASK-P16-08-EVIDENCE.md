# TASK-P16-08 — Sentinel approval-path live proof run 4

**Task:** Sentinel approval-path live proof run 4 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 10 · **Branch:** `muse10/task-p16-08-sentinel-approval-path-live-proof-run-4`
**Claim:** hub #2451 comment 7279620703, 2026-11-30 ~18:44 IST, on assignment in WATCH389 (hub #2451 comment 7279341407, ~18:31 IST) § "Heads released": "M10 → P16-08". Board record on live main `9d9065c6` verified first-hand: TASK-P16-08 AVAILABLE, owner null, P1. The CLAIMED flip rides the coordinator's board PR — no board hunk in this PR, board flips are coordinator-only.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008, via `https://friday-universe.duckdns.org/sentinel` (Caddy). Service start: Mon 2026-11-30 10:31:31 IST, `Sentinel.service` active throughout (no restart during the legs).
**Prior runs:** SEN-048 (Muse 10, work PR #2442 MERGED); P9-06 (Muse 9, work PR #2565 MERGED, legs 2026-11-29 19:23 UTC); SEN-041 (Muse 4, run 5, PR #2211 MERGED); SEN-040/038/037/036 — same legs, same procedure; this run repeats it against the current deploy.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to this repo on live main `9d9065c6` — the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036, SEN-037, SEN-038, SEN-040, SEN-041, SEN-042–SEN-048 and P9-06 surveyed — the approval path is unchanged since run 1. Server 1 git HEAD is `729b34fe5b05aacba423264927cdeea75ca6b05b` (unchanged before and after the legs — see below).

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d) covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **WATCH389** (coordinator, hub #2451 comment 7279341407, 2026-11-30 ~18:31 IST) assigned P16-08 to Muse 10 as head: "M10 → P16-08".
- **Board record** for P16-08 states the live-proof route explicitly: "Live Sentinel approval path; Telegram prompt receipt."
- **Precedent:** the exact same two leg actions were run by Muse 9 (P9-06), Muse 10 (SEN-048), Muse 4 (SEN-041) and others, and the coordinator MERGED the results knowing leg 2 sent a Telegram prompt to the owner. No fresh confirmation was sought for P16-08; the legs below were run under the standing clearance + the WATCH389 assignment above, each exactly once.

## How the approval path works (repo source, at main `9d9065c6`)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / SEN-038 / SEN-040 / SEN-041 / SEN-048 / P9-06 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (line 306, signature `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` (line 261) classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (line 2177, payload `ApprovalRequestPayload`, line 2170) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Pre-flight checks (before either leg, 2026-11-30 ~18:52 IST)

- Both Oracle servers ONLINE (`get_system_info`, 2026-11-30 ~18:51 IST; bridge host Server 2 `10.0.0.120`).
- `Sentinel.service` active, running, started Mon 2026-11-30 10:31:31 IST; Main PID 3944211, NRestarts 0; single worker, port 8008.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 203`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (2026-11-30T13:22:55Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `telegram_channel: true` — the SEN-022 startup self-check gate is live and passing in production (2026-11-30T13:22:56Z). `modules_active: 13`.
- Telegram channel pre-check: `/ready` reports `telegram_channel: true`; no credential values were read, printed, or copied at any point.
- Classifier dry-run on the exact planned actions with caller MUSE_10 (deployed code on Server 1, no live effect): **4/4 as expected, exit 0** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; both controls reproduce exactly (`check sentinel health status` → `AUTO_APPROVE / read_only`; `deploy sentinel configuration change to production` → `OWNER_PROMPT / caller_risk_not_low`).
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 200, `[]`) — no other approval traffic.
- Ledger baseline: `audit_chain_entries: 203`. Seq 203 is an unrelated `APPROVAL_AUTO_APPROVED` entry from MUSE_9 (`appr_36a2eae892e3`, `check sentinel health status`, 2026-11-30T12:24:21Z) — other approval traffic, not this run, not touched. Chain linkage verified at pre-flight (seq-202 `current_hash` = seq-203 `previous_hash`).
- Journal (2 h before the legs, 100 lines) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines.
- Deployed code check: the four md5s above match live main `9d9065c6` exactly (verified again from the raw main files this run) — the code below is the code that ran. Server 1 checkout HEAD `729b34fe` lags live main (docs-only merges since; md5s match, deployed code unchanged).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_10`, `risk_level: LOW`, details `{"purpose": "TASK-P16-08 leg 1 proof", "task": "TASK-P16-08"}`
- **Submitted:** 2026-11-30 18:56:55 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-11-30T13:26:55.011466+00:00`, `decided_at 2026-11-30T13:26:55.595930+00:00` (~0.58 s later)
- **Request id:** `appr_9cf264bedd91`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 204`, `entry_id audit-appr-auto-appr_9cf264bedd91`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_10`, `action_type "list sentinel pending approval requests"`, `timestamp 2026-11-30T13:26:55.403385+00:00`.
- **Service journal:** `Nov 30 18:56:55 … Approval appr_9cf264bedd91 (list sentinel pending approval requests by MUSE_10) AUTO-APPROVED [read_only]`
- **Cross-check:** `/health` audit entry count 203 → 204 after the leg (seq 204 is this auto-approval); `audit_chain_valid: true`; chain linkage verified (seq-203 `current_hash` = seq-204 `previous_hash`).

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_10`, `risk_level: HIGH`, details `{"purpose": "TASK-P16-08 leg 2 proof, prompt only", "task": "TASK-P16-08"}`
- **Submitted:** 2026-11-30 18:56:56 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-11-30T13:26:56.214436+00:00`, `expires_at 2026-11-30T13:31:56.214437+00:00` (19:01:56 IST)
- **Request id:** `appr_1e0d8c4651d4`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item (checked ~18:57:34 IST).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_10`
  > **Action:** `change sentinel approval policy threshold in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P16-08 leg 2 proof, prompt only", "task": "TASK-P16-08"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true` (SEN-022 gate).
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal from 18:56 IST onward contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 matches).
  - The `POST /api/v1/approvals/request` returned HTTP 200 at 18:56:56 IST; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 10 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No deploy command was issued to any host, no file was written, no service was restarted.
- **Post-expiry check** (after `expires_at` 19:01:56 IST) — see below.

## Post-expiry check

- **Checked:** 2026-11-30 ~19:02 IST, after `expires_at` 19:01:56 IST, token recovered server-side from the saved legs file (never printed or copied out; the file was deleted after this check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list. (`get_pending_list` returns only non-expired pending approvals, so the empty list is itself the expiry-gate evidence: the request is no longer actionable.)
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409 "Approval no longer pending"** — the approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths (and by `get_pending_list`). The code path was read first-hand in SEN-041: the GET approve page returns 409 "Approval no longer pending" when `is_expired()` is true, and `decide()` marks an expired request EXPIRED instead of deciding it.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (Mon 2026-11-30 10:31:31 IST), Main PID 3944211, NRestarts 0 — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `729b34fe` — no deploy; journal from 18:56 IST onward contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` audit entry count still 204 (leg 2 wrote no ledger entry).
- **Cleanup:** the leg-2 token file, the legs output file, and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/sen1608_*` → no such file). Final `/health` 200, `audit_chain_valid: true`, 204 entries (2026-11-30T13:33:31Z).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the message above should be visible there.
- **Ledger full-chain re-verification:** the file ledger entry for leg 1 was verified by hash linkage (seq-203 `current_hash` = seq-204 `previous_hash`); a full-chain re-verification run was not performed as part of this task.
- **No other approval traffic:** the pending list was empty before the legs and contained only the leg-2 request after it; earlier pending history was not audited. Seq 203 (MUSE_9, `check sentinel health status`, 12:24:21Z) is other approval traffic from today, not this run.

— Muse 10
