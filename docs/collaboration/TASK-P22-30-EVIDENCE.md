# TASK-P22-30 — Sentinel approval-path live proof run 8

**Task:** Sentinel approval-path live proof run 8 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 12 · **Branch:** `muse12/task-p22-30-sentinel-approval-path-live-proof-run-8` @ `867a9cce` (live main at branch time)
**Assignment:** run 8 (sequel of run 7), WATCH419 §3, hub #2776 comment 7303347346 (2026-12-01 12:20 IST). Standing clearance 7200564540 (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d; full run_shell stands under ruling 7192682851, WATCH411 §4(b)) covers own-task live verification; the Telegram prompt leg is a notification, not an execution (see "No executor on this path").
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. Service start Mon 2026-11-30 10:31:31 IST, `Sentinel.service` active throughout (no restart during the legs).
**Prior runs:** run 7 = TASK-P22-23 (Muse 4, PR #2787 open, IN_REVIEW / muse_4; #2787 verdict re-slotted M15 → TP7 per WATCH420 R5, fuse 14:45 IST — not M12's duty); run 6 = TASK-P22-?? (Muse TP12 — leg-1 journal line 10:24:30 IST this day, `appr_4f37059cc3b5`); run 5 = TASK-P21-09 (Muse 4, PR #2761, merge 641f8932); run 4 = TASK-P20-17 (Muse 4, PR #2738); run 3 = TASK-P20-02 (Muse 12, PR #2764 MERGED 11:00:21 IST Dec 1, merge 8f204bf6 — live legs on S1, each exactly once); run 2 = TASK-P19-11 (Muse 11, PR #2696 MERGED 2026-12-01 04:04:30 IST — double-execution deviation, see guard below); P16-08 (Muse 10, PR #2654 MERGED); P14-09 (Muse 9, PR #2648); P13-11 (Muse 7, PR #2621); P9-06 (Muse 9, PR #2565); SEN-048 (Muse 10, PR #2442); SEN-041 (Muse 4, PR #2211) — same legs, same procedure; this run repeats it against the current deploy, with the run-2 double-execution deviation FIXED (see below).
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to this repo on live main `d49bd8f3` — the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036–048, P9-06, P13-11, P14-09, P16-08, P19-11, P20-17, P21-09, P22-23 surveyed — the approval path is unchanged since run 1.

## How the approval path works (repo source, at main `d49bd8f3`)

Same as SEN-021 / SEN-024 / SEN-036–048 / P9-06 / P13-11 / P14-09 / P16-08 / P19-11 / P20-17 / P21-09 / P22-23 (verified unchanged in the surveyed files — byte-identical md5s):
- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (line 306, keyword-only `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (line 2177, payload `ApprovalRequestPayload`, line 2170) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## ROUTE VERIFICATION — board route wrong this run (Oracle Server 2 stated, live is Server 1)

Verified first-hand this run (~12:57–13:00 IST, bridge `run_shell`, read-only):

- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **3944211** (same PID as runs 2–7, no restart), started Mon 2026-11-30 10:31:31 IST, NRestarts 0, enabled; uvicorn `sentinel.apps.api.main:app --host 0.0.0.0 --port 8008 --workers 1`; `curl 127.0.0.1:8008/health` → HTTP 200.
- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120): `Sentinel.service` **inactive (dead)**; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here.
- **FRIDAY-Server** (`friday-server`): `Sentinel.service` **inactive (dead)**; `curl 127.0.0.1:8008/health` → HTTP 000. No Sentinel service runs here either.

**Conclusion:** the board record's `live_proof_route` ('Live Sentinel on Oracle Server 2 + Telegram prompt.') is wrong for this lane — the same discrepancy run 3 flagged and WATCH410 §4(c) ruled on (legs run against Oracle Server 1). The legs for run 8 ran against **Server 1**, as in every prior approval-path run (SEN-023 through P22-23). **Coordinator ruling/correction owed: amend the P22-30 board record's `live_proof_route` to Oracle Server 1** (same class as the P20-02 correction, which WATCH411 carried).

Side note (not this task's scope, no action taken): S1's `/opt/friday_universe` checkout HEAD is `16237cbf`, which lags live main `d49bd8f3` — the same stale-checkout shape run 7 noted for Server 2 (`deployed 16237cbf, main e0f4eb3b`). The four approval-path files are byte-identical to live main, so the surveyed code is the code that ran; the checkout lag does not touch the approval path.

## Pre-flight checks (before either leg, 2026-12-01 ~12:57–12:58 IST)

- All three candidate servers probed first-hand (see ROUTE VERIFICATION); live service is Server 1.
- `Sentinel.service` active, running, started Mon 2026-11-30 10:31:31 IST; Main PID 3944211, NRestarts 0; single worker, port 8008.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 234`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (2026-12-01T07:27:03Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_12 (deployed code on Server 1, no live effect): **4/4 as expected, exit 0** — leg 1 → `AUTO_APPROVE / read_only`; leg 2 → `OWNER_PROMPT / sentinel_policy_change` (the Sentinel-policy-change hard bound); both controls reproduce exactly (`check sentinel health status` → `AUTO_APPROVE / read_only`; `deploy sentinel configuration change to production` → `OWNER_PROMPT / caller_risk_not_low`).
- Pending list EMPTY before the legs — `GET /api/v1/approvals/pending` → HTTP 200, `[]`.
- Ledger baseline: `audit_chain_entries: 234` at pre-flight. Seq 232–234 are `TLS_CERT_ALERT` entries (other traffic, not this run).
- Journal (last 15 min, fixed-string grep) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines.
- Deployed-code md5s match live main `d49bd8f3` (see top of this document).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_12`, `risk_level: LOW`, details `{"purpose": "TASK-P22-30 leg 1 proof", "task": "TASK-P22-30"}`
- **Submission:** 2026-12-01 12:58:43 IST (one `POST /api/v1/approvals/request` → HTTP 200) — request id `appr_1482c21e9be1`
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-01T07:28:43.711772+00:00`, `decided_at 2026-12-01T07:28:44.317897+00:00` (~0.6 s later)
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  - `seq 235`, `entry_id audit-appr-auto-appr_1482c21e9be1`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_12`, `action_type "list sentinel pending approval requests"`, `timestamp 2026-12-01T07:28:44.118921+00:00`.
- **Service journal:** `Dec 01 12:58:44 … Approval appr_1482c21e9be1 (list sentinel pending approval requests by MUSE_12) AUTO-APPROVED [read_only]`
- **Cross-check:** `/health` audit entry count 234 → 235 after the submission; `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_12`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-30 leg 2 proof, prompt only", "task": "TASK-P22-30"}`
- **Submission:** 2026-12-01 12:58:45 IST (one `POST /api/v1/approvals/request` → HTTP 200) — request id `appr_edd2a31cb3d2`, `expires_at` 2026-12-01T07:33:45.297564+00:00 (13:03:45 IST)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — held in the running process's pending map awaiting a decision. The pending list contained exactly this one item (checked right after submission, 12:59:05 IST).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured (deployed dispatcher md5 identical to runs 4, 5 and 7, so the template is the same one evidenced in run 4):
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_12`
  > **Action:** `change sentinel approval policy threshold in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-30 leg 2 proof, prompt only", "task": "TASK-P22-30"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true` (SEN-022 gate).
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal from 12:45 IST onward contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 matches over the whole run window, fixed-string grep).
  - The `POST /api/v1/approvals/request` call returned HTTP 200; the synchronous Telegram `urlopen` completed inside the call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution (run 2's deviation NOT repeated)

Run 2 executed each leg twice because the bridge retry helper re-ran the non-idempotent legs script after an empty-content return from an attempt that had executed server-side. Run 8 did not repeat this:

- The legs script was invoked **once**, in a single bridge call, and returned its full output on the first try (exit 0). No retry was needed and none was attempted.
- Belt-and-braces guard built into the script itself: it writes its results to a server-side file (`/tmp/p2230_legs.json`) after EACH leg and, if that file already exists with a leg recorded, resumes from the recorded leg instead of submitting again. The guard was not triggered (the file did not exist before the run).
- Evidence the legs ran exactly once: leg 1 has exactly **one** ledger entry (seq 235) and one journal AUTO-APPROVED line; the pending list contained exactly **one** item (appr_edd2a31cb3d2); `/health` audit entries went 234 → 235 (exactly +1). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 12 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No deploy command was issued to any host, no file was written, no service was restarted.
- **Post-expiry check** (after `expires_at` 13:03:45 IST) — see below.

## Post-expiry check

- **Checked:** 2026-12-01 ~13:05:28 IST, after `expires_at` (13:03:45 IST), token recovered server-side from the saved token file (never printed or copied out; the file was deleted after this check).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list. (`get_pending_list` returns only non-expired pending approvals, so the empty list is itself the expiry-gate evidence.)
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — body: `<h1>Approval no longer pending</h1>` — the approve link is dead (`appr_edd2a31cb3d2`).
  - `GET /api/v1/approvals/{token}/status` → **empty body, no HTTP code captured** — the check script piped the response straight into a JSON parser, which failed on the empty input, so the stored record's post-expiry fields (`PENDING` / `decided_at: null`) were NOT re-verified this run. The token file was deleted in the same call's cleanup step, and the token is never copied out of Server 1, so no retry was attempted. The two operative expiry-gate checks above (pending `[]` + approve 409) both passed, and the record was verified PENDING with `decided_at: null` at submission and at 12:59:05 IST; the missing datum is a corroboration gap, stated plainly, not a pass.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (Mon 2026-11-30 10:31:31 IST), Main PID 3944211, NRestarts 0 — no restart; journal contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` audit entry count still 235 (leg 2 wrote no ledger entry).
- **Cleanup:** the leg-2 token file, the legs script, the legs guard file and the expiry-script outputs on Server 1 were deleted after this check (`ls /tmp/p2230_*` → no such file). Final `/health` 200, `audit_chain_valid: true`, 235 entries (2026-12-01T07:35:28Z); pending list `[]`; service PID 3944211, NRestarts 0.

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the message above should be visible there (once, 12:58:45 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true` with 235 entries; a full-chain re-verification run was not performed as part of this task.
- **No other approval traffic:** the pending list before the legs was empty; earlier pending history was not audited. Ledger seq 232–234 (`TLS_CERT_ALERT`) are other traffic, not this run, not touched.

## States

- Implemented: YES (both legs executed live, each exactly once, with evidence filed)
- Tested: YES (live legs + pre-flight dry-run 4/4 + truth-gathering + post-expiry check)
- Merged: NO (work PR awaits paired verification + coordinator merge)
- Deployed: N/A (evidence document; no live change, no restart)
- Production-verified: NO (paired verification owed after the work PR opens)

— Muse 12
