# TASK-SEN-047 — Sentinel approval-path live proof run 5

**Task:** Sentinel: approval-path live proof run 5 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse TP7 · **Branch:** `musetp7/task-sen-047-approval-path-run-5`
**Claim:** hub #2045 comment 7246744651, 2026-11-29 ~03:56 IST (pool head: WATCH290 §C assigned SEN-047 to TP13, withdrawn by the WATCH290 follow-up — TP13 → VYR-111 stands first-in-time — SEN-047 returned to the pool; AVAILABLE, owner null on live main `a0956a24`, no competing claim through hub #2025). Board on live main `a0956a24` verified first-hand: SEN-047 AVAILABLE / owner null / branch null / pr null (board blob `33ca1d23`, 642 entries, 10 AVAILABLE); the CLAIMED flip rides the coordinator's board PR — no board hunk in this PR, board flips are coordinator-only.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008, per SEN-044/045/046 evidence.
**Prior runs:** SEN-046 (Muse 1, PR #2414 open, M15 verdict due ~04:05 IST), SEN-045 (TP7, PR #2416 MERGED `7cd17f47`, TP14 VERIFIED), SEN-044 (Muse 13), SEN-043, SEN-042, SEN-040, SEN-038, SEN-037, SEN-036 — same legs, same procedure; this run repeats it against the current deploy. Run numbering collisions across SEN-045/SEN-046 (both titled "run 4") are a coordinator record question, stated plainly; this run is recorded as TASK-SEN-047's live proof, titled run 5 per the board record.
**Method note:** this run follows the SEN-045/SEN-046 method exactly (same two actions, same checks), caller MUSE_TP7. The only method differences are stated where they occur below.

## Clearance for the live legs (why the legs are run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d) covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Owner stop order** (2026-11-24) freezes server moves only. The legs change no server state beyond the two approval-path test actions themselves: no deploy, no restart, no file written, no service stopped or started.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28 ~15:23 IST): SEN-045 RE-ROUTE, no owner go-ahead needed; approved execution route is bridge run_shell on Server 1 — the exact route SEN-044/045/046 ran cleanly. This run uses the same route.
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs are run exactly once each by this run in a single no-retry batch (a retry after a dropped response could have double-fired a leg). See SEN-044's "Duplicate legs by an unattributed second actor" — this run's legs are separately identified by their own request ids throughout, and this run does NOT approve, deny, or otherwise touch any other actor's pending request.

## How the approval path works (repo source)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / SEN-038 / SEN-040 / SEN-042 / SEN-043 / SEN-044 / SEN-045 / SEN-046 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Pre-flight checks (before either leg, 2026-11-29 ~04:00 IST)

- Both Oracle servers ONLINE (`get_system_info`, bridge host Server 2 `10.0.0.120`).
- `Sentinel.service` active, started **Sun 2026-11-29 01:58:21 IST**; Main PID 2935201, single worker, no restart during the legs (see "No-execution corroboration"). Note: the service start predates this run (same start as SEN-046's baseline); what restarted it at 01:58:21 IST was not established in this run. SEN-046's baseline was the same 01:58:21 IST, PID 2935201 — no restart between the runs.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 70`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (observed 2026-11-28T22:29:30Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true` — the SEN-022 startup self-check gate is live and passing in production. `modules_active: 13`.
- Telegram channel pre-check: `/ready` reports `telegram_channel: true`; no credential values were read, printed, or copied at any point.
- Classifier dry-run on the exact planned actions with caller MUSE_TP7 (deployed code on Server 1, no live effect): **4/4 as expected, exit 0** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. (Method note: the deployed signature takes `agent_name`, not `caller` — SEN-044's correction, confirmed first-hand in the deployed source line 306.)
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`) — no other approval traffic at pre-flight.
- Ledger baseline: `audit_chain_entries: 70` (was 69 after SEN-046's leg 1; 1 entry added since — a `TLS_CERT_ALERT` at seq 70, 2026-11-28T21:33:55Z, EXPIRY_WARNING for friday-universe.duckdns.org, days_remaining 90, status ERROR "[Errno 111] Connection refused" — recorded as observed; it is a cert-check alert, not approval-path traffic). Seq 68 is MUSE_1's SEN-023 leg-1 auto-approval (`appr_36870b34f013`); seq 69 is MUSE_1's SEN-046 leg-1 auto-approval (`appr_7bdb9852dd1e`, 2026-11-28T20:55:06Z). Chain links verified at pre-flight (seq-68 `current_hash` = seq-69 `previous_hash`; seq-69 `current_hash` = seq-70 `previous_hash`).
- Journal 2 h before the legs shows NO dispatch-error line and NO `[SENTINEL APPROVAL QUEUED]` line.
- Deployed code check: `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to the surveyed code — the code below is the code that ran:
  - `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
  - `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
  - `main.py` b5d932aea35bf264fff8ae99206d99bd
  - `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

  Same four md5s as SEN-024, SEN-036, SEN-037, SEN-038, SEN-040, SEN-042, SEN-043, SEN-044, SEN-045 and SEN-046 surveyed — the approval path is unchanged since run 1. Server 1 git HEAD at pre-flight was `a0956a24` — the same as live main (no checkout lag this run).
- Transport note: one bridge read (`get_system_info` follow-up) was unaffected; the pre-flight `run_shell` returned exit code 1 from the final `grep -c` (0 matches) — the 0 count is the expected result, not an error. A local `/tmp` wipe from a runtime restart during the wait between legs and the post-expiry check deleted only this run's local bridge args files (no server-side state); the wait was re-started and the post-expiry check re-built from the recorded method.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_TP7`, `risk_level: LOW`, details `{"purpose": "TASK-SEN-047 leg 1 proof", "task": "TASK-SEN-047"}`
- **Submitted:** 2026-11-29 04:00:19 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-11-28T22:30:19.685008+00:00`, `decided_at 2026-11-28T22:30:19.724627+00:00` (~0.04 s later)
- **Request id:** `appr_9b302c6b837c`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 71`, `entry_id audit-appr-auto-appr_9b302c6b837c`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP7`, `action_type "list sentinel pending approval requests"`, `scope_policy gatekeeper-approvals`, `decision AUTO_APPROVED`, `timestamp 2026-11-28T22:30:19.706259+00:00`, `previous_hash 75114001ca5b0b3a83c9352f76bfac96d61d540c4a135319ec3348397fb8dc1a`, `current_hash b2a8477b54727b64038d03b9992ece16a7ef6127bc428f204fa93b25e3a1d874`, `signature e387833bf27d0110df9712ab1a198e6c421a967c6636504ca9244a508fcd6bfc`. Details: `policy_category read_only`, `risk_level LOW`.
- **Cross-check:** `/health` audit entry count 70 → 71 after the legs; `audit_chain_valid: true`. Hash-chain linkage (seq-70 `current_hash` = seq-71 `previous_hash`) verified in the post-expiry check below.
- **Journal:** `Approval appr_9b302c6b837c (list sentinel pending approval requests by MUSE_TP7) AUTO-APPROVED [read_only]` at 04:00:19 IST.
- **No duplicate actor this run:** the pending list after the legs contained exactly one item — this run's leg-2 request. Unlike SEN-044, no identical pair from a second actor appeared.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_TP7`, `risk_level: HIGH`, details `{"purpose": "TASK-SEN-047 leg 2 proof, prompt only", "task": "TASK-SEN-047"}`
- **Submitted:** 2026-11-29 04:00:19 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-11-28T22:30:19.760657+00:00`, `expires_at 2026-11-28T22:35:19.760658+00:00` (04:05:19 IST)
- **Request id:** `appr_a286536e2610`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly one item at that check: this run's `appr_a286536e2610`.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_TP7`
  > **Action:** `change sentinel approval policy threshold in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-SEN-047 leg 2 proof, prompt only", "task": "TASK-SEN-047"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true` (SEN-022 gate).
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal around the leg-2 submission contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (checked in the post-expiry verification below).
  - The `POST /api/v1/approvals/request` returned HTTP 200 at 04:00:19 IST; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP7 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`, and the post-expiry check (below) still shows `decided_at: null` — no decision was ever recorded by anyone on this run's request.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No deploy command was issued to any host, no file was written, no service was restarted.
- **Post-expiry check** (after `expires_at` 04:05:19 IST) — see below.

## Post-expiry check

- **Checked:** 2026-11-29 ~04:06 IST (22:36:23 UTC), ~1 min after `expires_at` 04:05:19 IST, token recovered server-side from the Server 1 file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with the agent, action and `Status: PENDING` shown. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **Hash-chain linkage verified:** seq-70 `current_hash` `75114001ca5b0b3a83c9352f76bfac96d61d540c4a135319ec3348397fb8dc1a` equals seq-71 `previous_hash` — True (71 total entries, direct ledger read). Seq 70 is the `TLS_CERT_ALERT` (ts 2026-11-28T21:33:55.764462+00:00); seq 71 is this run's leg-1 entry (ts 2026-11-28T22:30:19.706259+00:00).
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Sun 2026-11-29 01:58:21 IST`, Main PID 2935201, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `a0956a24` through the run — no deploy; journal 04:00–04:06 IST contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines.
- **Cleanup:** the leg-2 token file and all of this run's throwaway scripts on Server 1 were deleted after this check (`/tmp/sen047_leg2_token`, `/tmp/sen047_pre.py`, `/tmp/sen047_legs.py`, `/tmp/sen047_post.py`, `/tmp/sen047_chain.py` — all gone, verified by `ls` returning "No such file or directory").

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the message above should be visible there — once, for this run's single leg-2 submission (no duplicate actor this run).
- **Ledger re-verification after the legs:** the file ledger entry for leg 1 was verified by hash linkage (seq-70 `current_hash` = seq-71 `previous_hash`, re-checked by direct file read); a full-chain re-verification run was not performed as part of this task.
- **No other approval traffic:** the pending list was empty before the legs and held exactly this run's leg-2 request after them; earlier pending history was not audited.
- **What restarted Sentinel at 01:58:21 IST:** the service start predates this run; the initiator of that restart was not established here. The start timestamp is the no-restart baseline for this run only.
- **Run numbering:** this task is titled "live proof run 5", and SEN-045's and SEN-046's evidence are both titled "run 4". No ruling was found in the hub since. This is a record question for the coordinator; the live legs proceeded regardless — the numbering does not change what was run or what was verified. This run is recorded as TASK-SEN-047's live proof, with the collisions stated plainly here.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_9b302c6b837c`, ledger seq 71, hash-chained) and one high-risk action prompting on Telegram (leg 2, `appr_a286536e2610`, PENDING, expired undecided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. No duplicate legs by a second actor occurred this run (pending list held exactly one item after the legs). The Sentinel restart at 01:58:21 IST predates this run and is recorded as a baseline caveat, not a verdict issue.

## Five states

- implemented: YES (this evidence doc filed on branch `musetp7/task-sen-047-approval-path-run-5`)
- tested: YES (both live legs run exactly once by this run against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; peer merge owed — never merge own PR)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP7
