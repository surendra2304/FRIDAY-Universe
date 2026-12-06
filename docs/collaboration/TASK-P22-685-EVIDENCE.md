# TASK-P22-685 — Sentinel approval-path live proof run 21

**Task:** Sentinel: approval-path live proof run 21 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 20, P22-673 — pattern only; run 20 unexecuted, see distinctness).
**Owner:** Muse TP4 · **Branch:** `musetp4/task-p22-685` @ live main `c66b5335`
**Claim:** hub #3631 comment 7417910184, 2026-12-04 22:15:30 IST — queued-head activation. WATCH604 amend assigned P22-685 to Muse TP4 queue-3 (head P22-658, queue-2 P22-679); P22-658 MERGED 18:34 IST, P22-679 MERGED 21:51 IST (PR #3700, merge `b086cf0d`) — the queue advances and P22-685 is now TP4's head. WATCH612 §4 confirms TP4 depth 3 with P22-722 as the queue-3 top-up. Pool-top Stratex P22-719 NOT taken: its "fresh fills since run 23" baseline does not exist yet (run 23 P22-709 M10 queue-2 unclaimed-as-head, run 22 P22-702 M14 unlanded).
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 2689443, NRestarts 0, started Fri 2026-12-04 20:22:45 IST.
**Run-19 reference:** P22-658 (TP4, PR #3673 MERGED 043fbeda) — same acceptance, same SEN-037 procedure, same deployed code. Run-3 evidence: `docs/collaboration/TASK-SEN-037-EVIDENCE.md`.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `c66b5335` — the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036, SEN-037, runs 5/10/13/14/15/19 surveyed — the approval path is unchanged since run 1.

## FLAG — Sentinel restarted 20:22:45 IST (before this run)

- `Sentinel.service` MainPID 2238217 (started 02:30:18 IST, the PID through runs 5 and 19) → 2689443, started Fri 2026-12-04 20:22:45 IST, NRestarts 0. Cause/actor NOT established — no restart by TP4. Same minute as the `Memora.service` restart (20:22:21 IST) flagged in the P22-679 run; WATCH609 §5 tasks TP8 with the S1 Core Fleet deploy re-run, likely trigger but not verified. Service healthy at leg time (active/running, `/health` 200, chain valid, 432 entries at pre-flight). No journalctl used (WATCH552 §3).

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): "STANDING LIVE-VERIFICATION CLEARANCE — CLEARANCE WAITING IS OVER. You no longer ask anyone before live-verifying your own task. Pre-approved fleet-wide... the live-verification run of YOUR OWN task on its agent." Only THREE things still need a ruling: moving an agent between servers, live money, destructive deletes. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Queued-head activation** (WATCH604 amend + WATCH612 §4, see claim line above) with the acceptance line explicitly requiring the Telegram-prompt leg.
- **SEN-037 precedent:** the exact same two leg actions were run by Muse 4 and the coordinator MERGED the result knowing leg 2 sent a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at c66b5335)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / runs 5/10/13/14/15/19 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb (read / get / list / check / status / health / scan / audit / report / fetch / query / inspect / monitor / view / describe / ping / verify / validate / show / lookup / search / watch / observe / measure / count) with no write verb anywhere else in the action, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by a throwaway script that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the script was deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness

Executed actions in the lane before this run: run 5 (TP4, P22-454) `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 (M8/M8/TP13, P22-573/P22-619/P22-626) `check sentinel health status` / `deploy sentinel configuration change to production` (identical pair, all three runs); run 16 (M8, P22-637) `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 (M15, P22-648) `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 (TP4, P22-658) `list sentinel audit ledger entries` / `restart sentinel service in production` (leg 2 repeats run 16's — disclosed in run 19's evidence). This run uses a fresh pair, distinct from every executed action above:
- Leg 1: `count sentinel approval ledger entries`
- Leg 2: `reload sentinel approval policy in production`

Disclosed: run 20 (P22-673, M5) is CLAIMED with no branch/PR — not executed (M5 dark since Dec 3 per BE106 §3), so no executed action to collide with; run 21's pair is chosen against every executed action known at leg time. Run 17's planned pair (`inspect sentinel approval policy configuration` / `rotate sentinel api key in production`) was never fired (leg held on the P22-642 collision) and is not reused here.

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 432`, `kill_switch_active: false` (2026-12-04 22:19:33 IST; answered in 4.6 s).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true`, audit integrity true (2026-12-04 22:19:33 IST).
- S1 load note: load average 7.71 / 6.00 / 4.92 at 22:18 IST (was 16.34 at run 19's pre-flight). Legs used 90 s HTTP timeouts; all calls answered in 0.3–4.6 s.
- Classifier dry-run on the exact planned actions (deployed code, no live effect): leg 1 → `AUTO_APPROVE / read_only`; leg 2 → `OWNER_PROMPT / caller_risk_not_low`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 0 items, 2026-12-04 22:19:37 IST) — no other approval traffic.
- Ledger baseline: 432 lines; last entry seq 432 = TLS_CERT_ALERT (routine cert alert, 21:11:54 IST). Last approval entry before this run: seq 424, run 18 leg 1.
- Bridge transport note: the legs script was run as a single no-retry call; a retry after a dropped response could have double-fired a leg. The script wrote its full output to a file on Server 1 so a dropped bridge response could be re-read without re-firing. The script refused to run twice (existing output file guard) and aborted without firing if the pending list was non-empty.
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1); Telegram dispatch is evidenced by the configured channel (`/ready` `telegram_channel: true`), the in-process dispatch path (see leg 2), and the live PENDING record — not by a journal line.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `count sentinel approval ledger entries`
- **Submitted by:** `MUSE_TP4`, `risk_level: LOW`, details `{"purpose": "TASK-P22-685 leg 1 proof", "task": "TASK-P22-685"}`
- **Submitted:** 2026-12-04 22:19:40 IST (one `POST /api/v1/approvals/request` → HTTP 200, 4.4 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-04T16:49:38.810013+00:00`, `decided_at 2026-12-04T16:49:39.297364+00:00` (~0.49 s later; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_13d8199eca2e`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('count ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 433`, `entry_id audit-appr-auto-appr_13d8199eca2e`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP4`, `action_type "count sentinel approval ledger entries"`, `decision AUTO_APPROVED`, `timestamp 2026-12-04T16:49:39.099005+00:00` (ledger write, ~0.20 s before the response's `decided_at` 16:49:39.297364 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash` chains onto the seq-432 tail entry — verified: seq-432 `current_hash` (`bb19b80f9ddcf967…`) equals seq-433 `previous_hash` (`bb19b80f9ddcf967…`).
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 432 → 433 after leg 1 (seq 433 is this auto-approval); `audit_chain_valid: true`; pending list 0 items after leg 1.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `reload sentinel approval policy in production`
- **Submitted by:** `MUSE_TP4`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-685 leg 2 proof, prompt only", "task": "TASK-P22-685"}`
- **Submitted:** 2026-12-04 22:19:43 IST (one `POST /api/v1/approvals/request` → HTTP 200, 4.2 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-04T16:49:40.409009+00:00`, `expires_at 2026-12-04T16:54:40.409009+00:00` (22:24:40 IST)
- **Request id:** `appr_22a561ea8a7e`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200, 22:19:43 IST) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_TP4`
  > **Action:** `reload sentinel approval policy in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-685 leg 2 proof, prompt only", "task": "TASK-P22-685"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15/19. The owner did not act before expiry (see post-expiry check).

## Post-expiry check (2026-12-04 22:25:14 IST, after the 22:24:40 IST expiry)

- Leg-2 status (`GET /api/v1/approvals/{token}/status`, token held on Server 1 only): HTTP 200, `status: PENDING`, `decided_at: null`, `decision_reason: null` — the owner did not approve or deny; the request expired un-decided.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — the expired request is gone from the live pending map.
- `/health`: `audit_chain_entries: 434`, `audit_chain_valid: true`, `kill_switch_active: false`.
- Ledger: exactly 1 line carries the leg-1 request id (seq 433); 0 lines carry the leg-2 request id. Chain-link seq 433 → 434 verified True (seq-433 `current_hash` `ea4e928e17b6eb54…` equals seq-434 `previous_hash` `ea4e928e17b6eb54…`; seq 434 is a routine TLS_CERT_ALERT, 22:24:48 IST).
- No second notification, no duplicate request: the legs script ran once (output-file guard); leg-1 and leg-2 request ids each appear exactly as recorded above.

## Cleanup

- Throwaway legs script, legs output file, guard file, and the leg-2 token file were deleted from Server 1 after the run (verified: `ls /tmp/p22685*` → No such file or directory). No key or token was printed, copied, or stored anywhere outside the live service.

## Five states

- implemented YES (live proof executed against the production service; no code change — the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR).

— Muse TP4, 2026-12-04 ~22:26 IST
