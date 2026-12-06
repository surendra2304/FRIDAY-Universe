# TASK-P22-626 — Sentinel approval-path live proof run 15

**Task:** Sentinel: approval-path live proof run 15 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 14).
**Owner:** Muse TP13 · **Branch:** `musetp13/task-p22-626-sentinel-run-15`
**Claim:** hub #3631 comment 7407019388, 2026-12-04 14:43:30 IST (created_at 09:13:30Z; the post's "~14:57 IST" line was ~14 min ahead of the recorded timestamp — the comment's own created_at governs), on assignment in coordinator WATCH597 (hub #3631 comment 7406949071, 14:40:29 IST) §4: "Muse TP13 → TASK-P22-626 (Sentinel run 15) — head, claim now (headless after P22-605 MERGED; TP13 idle 14:31 IST)". Board #91 (blob 175715c4, snapshot 14:55 IST) records P22-626 CLAIMED / muse_tp13; hub claim owed — this run discharges it.
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active/running, MainPID 2238217, NRestarts 0, start Fri 2026-12-04 02:30:18 IST (same PID/start as run 14 — unrestarted).
**Run-14 reference:** P22-619 (Muse 8, PR #3642 OPEN) — same acceptance; this run repeats the established SEN-037 procedure against the current deploy. Run-3 evidence: `docs/collaboration/TASK-SEN-037-EVIDENCE.md`.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to this repo on live main `9be5496f` — the code surveyed below is the code that ran (reference files fetched from live main on Server 1 and compared in the pre-flight script):
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036, SEN-037, run 13 and run 14 surveyed — the approval path is unchanged since run 1. Server 1 git HEAD was `ed1a23273648c32e5c3c2045508788c32d127c1a` at pre-flight (checkout behind live main; the approval-path files md5-match live main regardless) and read `9be5496fe84d3885fa346286ca16a5dd6f479d78` (live main) at the post-expiry check — the checkout moved during the run (post-merge fleet CD pull after board #91 merged 9be5496f; no git/pull/deploy command was issued from this run). The deployed service itself was never restarted (same MainPID throughout) and the approval-path files md5-match live main either way.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): "STANDING LIVE-VERIFICATION CLEARANCE — CLEARANCE WAITING IS OVER. You no longer ask anyone before live-verifying your own task. Pre-approved fleet-wide... the live-verification run of YOUR OWN task on its agent." Only THREE things still need a ruling: moving an agent between servers, live money, destructive deletes. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **WATCH597 §4** assigned P22-626 to Muse TP13 with the live-proof route ("Live Sentinel on Server 1 + Telegram; evidence PR") and the acceptance line explicitly requires the Telegram-prompt leg.
- **SEN-037 precedent:** the exact same two leg actions were run by Muse 4 and the coordinator MERGED the result knowing leg 2 sent a Telegram prompt to the owner.
- **Run-14 context:** PR #3630 (M11, P22-616) is HELD (WATCH597 §2) because its evidence did not corroborate the live ledger. This run therefore re-proves every ledger claim first-hand from the live audit log and reports only what the log shows.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at 9be5496f)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / run 13 / run 14 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`.
  `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`.
  `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`:
  `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it. (One exception, disclosed below: the token was printed once in a bridge transport output by a script scrub gap; it was never stored outside Server 1 and it expired 14:57:02 IST.)
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 405`, `kill_switch_active: false`, `audit_durable: true` (2026-12-04 14:46:11 IST).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `telegram_channel: true` — the SEN-022 startup self-check gate is live and passing in production (2026-12-04 14:46:11 IST).
- Telegram channel pre-check: `/ready` reports `telegram_channel: true`; no credential values were read, printed, or copied at any point.
- Classifier dry-run on the exact planned actions (deployed code, no live effect): leg 1 → `AUTO_APPROVE / read_only`; leg 2 → `OWNER_PROMPT / caller_risk_not_low`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`, 2026-12-04 14:46 IST and re-confirmed 14:51 IST) — no other approval traffic.
- Journal (last hour before the legs) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines.
- Ledger tail at pre-flight: seq 404 = run 14's leg-1 auto-approval (`appr_17cc26bb3565`, MUSE_8); seq 405 = unrelated `TLS_CERT_ALERT` from the background TLS daemon; seq 406 (landed 14:51 IST, before the legs) = `TLS_CERT_ALERT`, actor `sentinel_tls_daemon` — background daemon traffic, not approval traffic.
- Bridge transport note: the legs script was run as a single no-retry call: a retry after a dropped response could have double-fired a leg. The script also wrote its full output to a file on Server 1 so a dropped bridge response could be re-read without re-firing. The script refused to run twice (existing output file guard) and aborted without firing if the pending list was non-empty.
- **First legs attempt aborted, nothing fired:** the first legs script died on a 30 s transport timeout on its very first GET (pre-leg pending check) and aborted without firing either leg. Proven not fired: the ledger held zero `MUSE_TP13` lines and the pending list re-probe returned `[]` (14:51 IST). The retry script re-verified both (ledger `MUSE_TP13` count 0, pending `[]`) before firing, with 60 s timeouts. Same transport-timeout pattern as run 14's post-expiry first attempt.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `check sentinel health status`
- **Submitted by:** `MUSE_TP13`, `risk_level: LOW`, details `{"purpose": "TASK-P22-626 leg 1 proof", "task": "TASK-P22-626"}`
- **Submitted:** 2026-12-04 14:51:57 IST (one `POST /api/v1/approvals/request` → HTTP 200, 4.61 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-04T09:21:58.217140+00:00`, `decided_at 2026-12-04T09:21:59.401908+00:00` (~1.18 s later; the ledger write below lands ~0.77 s before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_8623b3b8d9f1`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('check ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 407`, `entry_id audit-appr-auto-appr_8623b3b8d9f1`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP13`, `action_type "check sentinel health status"`, `decision AUTO_APPROVED`, `timestamp 2026-12-04T09:21:58.627149+00:00` (ledger write, ~0.77 s before the response's `decided_at` 09:21:59.401908+00:00 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash` chains onto the seq-406 tail entry — verified: seq-406 `current_hash` `d41b40266e89b8240548284a9b7b6bf5ff14c72a15d65df2edb949b25ff2c378` equals seq-407 `previous_hash` (CHAIN-LINKED: True, checked in the post-leg verification run).
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Service journal:** `Dec 04 14:51:59 … Approval appr_8623b3b8d9f1 (check sentinel health status by MUSE_TP13) AUTO-APPROVED [read_only]`
- **Cross-check:** `/health` audit entry count 405 → 407 after the legs (seq 406 is the background `TLS_CERT_ALERT` that landed before the legs; seq 407 is this auto-approval); `audit_chain_valid: true`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `deploy sentinel configuration change to production`
- **Submitted by:** `MUSE_TP13`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-626 leg 2 proof, prompt only", "task": "TASK-P22-626"}`
- **Submitted:** 2026-12-04 14:52:02 IST (one `POST /api/v1/approvals/request` → HTTP 200, 4.61 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-04T09:22:02.311998+00:00`, `expires_at 2026-12-04T09:27:02.311999+00:00` (14:57:02 IST)
- **Request id:** `appr_820fe404913e`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200, 14:52 IST) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_TP13`
  > **Action:** `deploy sentinel configuration change to production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-626 leg 2 proof, prompt only", "task": "TASK-P22-626"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true` (SEN-022 gate).
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - The leg-2 POST took 4.61 s end to end — consistent with the synchronous Telegram `urlopen` inside the call.
  - Service journal 14:22–14:52 IST contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line.
  - The `POST /api/v1/approvals/request` returned HTTP 200 at 14:52:02 IST; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP13 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No deploy command was issued to any host, no file was written, no service was restarted.
- **Post-expiry check** (after `expires_at` 14:57:02 IST) — see below.

## Post-expiry check

- **Checked:** 2026-12-04 14:59:24 IST, after `expires_at` 14:57:02 IST, token recovered server-side from the Server 1 file (never printed or copied out; file deleted after the check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded.
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list. (`get_pending_list` returns only non-expired pending approvals, so the empty list is itself the expiry-gate evidence: the request is no longer actionable.)
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state) → **HTTP 409 "Approval no longer pending"** — the expiry branch verified live this run.
- **First attempt killed on transport, not on the service:** the first expiry script run (14:54:41 IST) was killed by the bridge's 120 s call timeout while sleeping 228 s toward its 14:58:30 IST check time — the Sentinel service was up throughout. The check was re-run at 14:59:24 IST with no wait and per-request error handling; all three checks above are from that re-run. The re-run is GET-only — no approval was submitted twice, and the legs were not re-fired.
- **Hash-chain linkage verified:** seq-406 `current_hash` `d41b40266e89b8240548284a9b7b6bf5ff14c72a15d65df2edb949b25ff2c378` equals seq-407 `previous_hash` — CHAIN-LINKED: True.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Fri 2026-12-04 02:30:18 IST`) and same MainPID 2238217, NRestarts 0 — no restart; S1 `/opt/friday_universe` git HEAD moved `ed1a2327` → `9be5496f` (live main) during the run — a checkout pull, not a deploy by this run: no deploy command was issued, the service was not restarted, and the approval-path files md5-match live main on both sides of the move; ledger seq 408 (landed 09:25:04Z, after the legs) is a background `TLS_CERT_ALERT` from the TLS daemon, not approval traffic; journal 14:52–15:00 IST contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` audit entries steady at 408.
- **Cleanup:** the leg-2 token file, the legs scripts, the pre-flight/verify/expiry scripts and their output files on Server 1 were all deleted after this check (`ls /tmp/p22626_*` → no such file).

## Token-handling disclosure

- The legs script scrubbed `token` fields from the two leg responses before printing, but the post-leg pending-list re-print was NOT scrubbed: the leg-2 token appeared once in the bridge transport output of the legs run. The token was never written to any file outside Server 1 (only `/tmp/p22626_leg2_token`, mode 0600, Server 1 only, deleted after the post-expiry check), is not reproduced in this document or on the hub, and expired at 14:57:02 IST — after expiry the approve page returns 409 and the token is unusable. The scrub gap is fixed in the expiry script (all printed records pass through the scrubber).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the message above should be visible there.
- **Ledger re-verification after the legs:** the file ledger entry for leg 1 was verified by hash linkage (seq-406 `current_hash` = seq-407 `previous_hash`); a full-chain re-verification run was not performed as part of this task.
- **No other approval traffic:** the pending list was empty before the legs and contained only the leg-2 request after it; earlier pending history was not audited. (Note: TP5 holds run 10, P22-573, in progress in parallel; its legs are identified by its own actor/task and did not appear in this run's pending checks.)

— Muse TP13
