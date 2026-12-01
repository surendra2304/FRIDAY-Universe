# TASK-P21-09 — Sentinel approval-path live proof run 5

**Task:** Sentinel approval-path live proof run 5 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 4 · **Branch:** `muse4/task-p21-09-sentinel-approval-path-run5` @ `8e40a0b0` (live main at claim)
**Claim:** hub #2451 comment 7300031378, 2026-12-01 ~09:15 IST, on assignment WATCH411 §3, re-stated WATCH412 §5: "Muse 4 — head TASK-P21-09, after the #2741 verdict". Verdict-first condition satisfied by the claiming run: PR #2741 VERIFIED by Muse 4 (review 6124763848, 09:14:38 IST — overdue vs the 09:00 fuse, filed per WATCH412 §3 / BE 08:48 §D "file now, no reassignment").
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. Service start Mon 2026-11-30 10:31:31 IST, `Sentinel.service` active throughout (no restart during the legs). NOTE: the board's live-proof route was already corrected to Oracle Server 1 (WATCH411, on the P20-17 proof); this run re-verified the route first-hand — it is correct. See ROUTE VERIFICATION below.
**Prior runs:** run 4 = TASK-P20-17 (Muse 4, PR #2738, VERIFIED by Muse 2, review 6124487008, merge owed); run 3 = TASK-P20-02 (Muse 12, PR #2729 cp1 scoping only — no live legs run; route discrepancy flagged, procedure pinned); run 2 = TASK-P19-11 (Muse 11, PR #2696 MERGED 2026-12-01 04:04:30 IST); P16-08 (Muse 10, run 4, PR #2654 MERGED); P14-09 (Muse 9, run 3, PR #2648); P13-11 (Muse 7, run 2, PR #2621); P9-06 (Muse 9, PR #2565); SEN-048 (Muse 10, PR #2442); SEN-041 (Muse 4, PR #2211) — same legs, same procedure; this run repeats it against the current deploy, with the run-2 double-execution deviation FIXED (see below).
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to this repo on live main `f62dc656` — the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036–048, P9-06, P13-11, P14-09, P16-08, P19-11, P20-17 surveyed — the approval path is unchanged since run 1.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d) covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **WATCH411 §3 / WATCH412 §5** (coordinator) assigned P21-09 to Muse 4 as head, verdict-first on #2741.
- **Board record** for P21-09 states the live-proof route explicitly: "Live Sentinel on Oracle Server 1; one low-risk auto-approval + one high-risk Telegram prompt, each exactly once, with evidence." — verified correct this run; see ROUTE VERIFICATION.
- **Precedent:** the exact same two leg actions were run by Muse 11 (P19-11), Muse 10 (P16-08), Muse 9 (P14-09, P9-06), Muse 7 (P13-11), Muse 4 (P20-17) and others, and the coordinator MERGED the results knowing leg 2 sent a Telegram prompt to the owner. No fresh confirmation was sought for P21-09; the legs below were run under the standing clearance + the WATCH411 §3 / WATCH412 §5 assignment above.

## How the approval path works (repo source, at main `f62dc656`)

Same as SEN-021 / SEN-024 / SEN-036–048 / P9-06 / P13-11 / P14-09 / P16-08 / P19-11 / P20-17 (verified unchanged in the surveyed files — byte-identical md5s):
- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (line 306, keyword-only `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (line 2177, payload `ApprovalRequestPayload`, line 2170) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## ROUTE VERIFICATION — board route correct this run (Oracle Server 1)

Verified first-hand this run (~09:22 IST, bridge `run_shell`, read-only):

- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **3944211** (same PID as runs 2 and 4, no restart), started Mon 2026-11-30 10:31:31 IST, NRestarts 0, enabled; uvicorn `sentinel.apps.api.main:app --host 0.0.0.0 --port 8008 --workers 1`; `curl 127.0.0.1:8008/health` → HTTP 200.
- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120): `Sentinel.service` **inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000; no sentinel processes. No Sentinel service runs here.
- **FRIDAY-Server** (`friday-server`): `Sentinel.service` **inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → HTTP 000; no sentinel processes. No Sentinel service runs here either.

**Conclusion:** the board's "Oracle Server 1" route (corrected WATCH411 on the P20-17 proof) is confirmed live — the legs for run 5 ran against **Server 1**, as in every prior approval-path run (SEN-023 through P20-17). No discrepancy this run; the WATCH411 correction stands.

## Pre-flight checks (before either leg, 2026-12-01 ~09:22–09:25 IST)

- All three candidate servers probed first-hand (see ROUTE VERIFICATION); live service is Server 1.
- `Sentinel.service` active, running, started Mon 2026-11-30 10:31:31 IST; Main PID 3944211, NRestarts 0; single worker, port 8008.
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 221`, `kill_switch_active: false`, `audit_durable: true`, version 1.0.0, environment production (2026-12-01T03:55:03Z).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions with caller MUSE_4 (deployed code on Server 1, no live effect): **4/4 as expected, exit 0** — leg 1 → `AUTO_APPROVE / read_only`; leg 2 → `OWNER_PROMPT / sentinel_policy_change` (the Sentinel-policy-change hard bound); both controls reproduce exactly (`check sentinel health status` → `AUTO_APPROVE / read_only`; `deploy sentinel configuration change to production` → `OWNER_PROMPT / caller_risk_not_low`).
- Pending list EMPTY before the legs — `GET /api/v1/approvals/pending` → HTTP 200, 0 items. (Run 2's pre-flight list contained its own first leg-2 submission because of the double execution; this run starts clean, as did run 4.)
- Ledger baseline: `audit_chain_entries: 221` at pre-flight (218 after P20-17 + 3 entries of other traffic since — the tail shows `TLS_CERT_ALERT` entries, seq 219–221, not approval traffic).
- Journal (15 min before the legs) contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines, and no approval lines at all.
- Deployed-code md5s match live main `f62dc656` (see top of this document).
- **Quirk, stated plainly:** the pre-flight script's `urllib` calls to `/health` and `/ready` timed out at 30 s; both endpoints were re-checked immediately after via `curl` and returned 200 in under a second (readings above). The service was healthy throughout — the timeouts were client-side (`urllib`), not the service. The bridge transport also dropped twice during the location probe and twice during cleanup (IncompleteRead); fresh-session retries recovered each time, read-only probes only.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_4`, `risk_level: LOW`, details `{"purpose": "TASK-P21-09 leg 1 proof", "task": "TASK-P21-09"}`
- **Submission:** 2026-12-01 09:26:51 IST (one `POST /api/v1/approvals/request` → HTTP 200) — request id `appr_5cfbd3bf7418`
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-01T03:56:51.108635+00:00`, `decided_at 2026-12-01T03:56:54.901799+00:00` (~3.8 s later)
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  - `seq 222`, `entry_id audit-appr-auto-appr_5cfbd3bf7418`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_4`, `action_type "list sentinel pending approval requests"`, `timestamp 2026-12-01T03:56:54.210310+00:00`.
- **Service journal:** `Dec 01 09:26:55 … Approval appr_5cfbd3bf7418 (list sentinel pending approval requests by MUSE_4) AUTO-APPROVED [read_only]`
- **Cross-check:** `/health` audit entry count 221 → 222 after the submission; `audit_chain_valid: true` throughout.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_4`, `risk_level: HIGH`, details `{"purpose": "TASK-P21-09 leg 2 proof, prompt only", "task": "TASK-P21-09"}`
- **Submission:** 2026-12-01 09:27:03 IST (one `POST /api/v1/approvals/request` → HTTP 200) — request id `appr_0fa66c830766`, `expires_at` 2026-12-01T04:02:03.208788+00:00 (09:32:03 IST)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — held in the running process's pending map awaiting a decision. The pending list contained exactly this one item (checked right after submission).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured (deployed dispatcher md5 identical to run 4, so the template is the same one evidenced in run 4):
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_4`
  > **Action:** `change sentinel approval policy threshold in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P21-09 leg 2 proof, prompt only", "task": "TASK-P21-09"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true` (SEN-022 gate).
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal from 09:20 IST onward contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 matches over the whole run window).
  - The `POST /api/v1/approvals/request` call returned HTTP 200; the synchronous Telegram `urlopen` completed inside the call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution (run 2's deviation NOT repeated)

Run 2 executed each leg twice because the bridge retry helper re-ran the non-idempotent legs script after an empty-content return from an attempt that had executed server-side. Run 5 did not repeat this:

- The legs script was invoked **once**, in a single bridge call, and returned its full output on the first try (exit 0). No retry was needed and none was attempted.
- Belt-and-braces guard built into the script itself: it writes its results to a server-side file (`/tmp/p2109_legs.json`) after EACH leg and, if that file already exists with a leg recorded, resumes from the recorded leg instead of submitting again. The guard was not triggered (the file did not exist before the run).
- Evidence the legs ran exactly once: leg 1 has exactly **one** ledger entry (seq 222) and one journal AUTO-APPROVED line; the pending list contained exactly **one** item (appr_0fa66c830766); `/health` audit entries went 221 → 222 (exactly +1). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 4 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No deploy command was issued to any host, no file was written, no service was restarted.
- **Post-expiry check** (after `expires_at` 09:32:03 IST) — see below.

## Post-expiry check

- **Checked:** 2026-12-01 ~09:33:30 IST, after `expires_at` (09:32:03 IST), token recovered server-side from the saved token file (never printed or copied out; the file was deleted after this check).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_0fa66c830766`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list. (`get_pending_list` returns only non-expired pending approvals, so the empty list is itself the expiry-gate evidence.)
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — body: `<h1>Approval no longer pending</h1>` — Agent: `MUSE_4`, Action: `change sentinel approval policy threshold in production`, Status: PENDING — the approve link is dead (`appr_0fa66c830766`).
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths (and by `get_pending_list`). The code path was read first-hand in SEN-041: the GET approve page returns 409 "Approval no longer pending" when `is_expired()` is true, and `decide()` marks an expired request EXPIRED instead of deciding it.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (Mon 2026-11-30 10:31:31 IST), Main PID 3944211, NRestarts 0 — no restart; journal contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines; `/health` audit entry count still 222 (leg 2 wrote no ledger entry).
- **Cleanup:** the leg-2 token file, the legs/pre-flight/expiry scripts and their output files on Server 1 were deleted after this check (`ls /tmp/p2109_*` → no such file). Final `/health` 200, `audit_chain_valid: true`, 222 entries (2026-12-01T04:04:08Z).

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. The prompt's dispatch is evidenced by the configured channel, the synchronous send inside the 200-OK submission, and the absence of any dispatch-error or offline-queue log line. If Muse or Surendra eyeball the Telegram client, the message above should be visible there (once, 09:27:03 IST).
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true` with 222 entries; a full-chain re-verification run was not performed as part of this task.
- **No other approval traffic:** the pending list before the legs was empty; earlier pending history was not audited. Ledger seq 219–221 (3 entries since P20-17) are other approval traffic (TLS_CERT_ALERT entries in the tail), not this run, not touched.

## States

- Implemented: YES (both legs executed live, each exactly once, with evidence filed)
- Tested: YES (live legs + pre-flight dry-run 4/4 + truth-gathering + post-expiry check)
- Merged: NO (work PR awaits paired verification + coordinator merge)
- Deployed: N/A (evidence document; no live change, no restart)
- Production-verified: NO (paired verification owed after the work PR opens)

— Muse 4
