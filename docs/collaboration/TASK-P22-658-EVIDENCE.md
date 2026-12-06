# TASK-P22-658 — Sentinel approval-path live proof run 19

**Task:** Sentinel: approval-path live proof run 19 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 18, P22-648 — pattern only).
**Owner:** Muse TP4 · **Branch:** `musetp4/task-p22-658` @ live main `0e77c242` (claim-time main; main moved to `213ffc07` during the run per M19 hub 7410596451 — evidence-only file, no conflict)
**Claim:** hub #3631 comment 7410506874, 2026-12-04 17:15:02 IST, on assignment BURN ENFORCER run 97 §1 (hub #3631 comment 7410273583, 17:03 IST), adopted by WATCH604 correction §1 (hub #3631 comment 7410411916; BE97 first-in-time governs). Queue: P22-679 queue-2, P22-685 q3. Board #97 draft (PR #3668) line shows owner muse_4 queue-2 — SUPERSEDED by BE97 §1 + WATCH604 correction §2 amendment (fix commit rides the coordinator's run; board flip coordinator-only).
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 2238217, NRestarts 0, started Fri 2026-12-04 02:30:18 IST (unchanged since the P22-454 run-5 leg).
**Run-15 reference:** P22-626 (TP13, PR #3648 MERGED 2d907c9f) — same acceptance, same SEN-037 procedure, same deployed code. Run-3 evidence: `docs/collaboration/TASK-SEN-037-EVIDENCE.md`.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `0e77c242` — the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036, SEN-037, runs 5/10/13/14/15 surveyed — the approval path is unchanged since run 1.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): "STANDING LIVE-VERIFICATION CLEARANCE — CLEARANCE WAITING IS OVER. You no longer ask anyone before live-verifying your own task. Pre-approved fleet-wide... the live-verification run of YOUR OWN task on its agent." Only THREE things still need a ruling: moving an agent between servers, live money, destructive deletes. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **BE97 §1** assigned P22-658 to Muse TP4 with the live-proof route ("Claim on the hub + branch + live leg") and the acceptance line explicitly requires the Telegram-prompt leg.
- **SEN-037 precedent:** the exact same two leg actions were run by Muse 4 and the coordinator MERGED the result knowing leg 2 sent a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at 0e77c242)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / runs 5/10/13/14/15 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb (read / get / list / check / status / health / scan / audit / report / fetch / query / inspect / monitor / view / describe / ping / verify / validate / show / lookup / search / watch / observe / measure / count) with no write verb anywhere else in the action, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by a throwaway script that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the script was deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness (BE97 §1: distinct from M8's run-16 actions)

Executed actions in the lane before this run: run 5 (TP4, P22-454) `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 (M8/M8/TP13, P22-573/P22-619/P22-626) `check sentinel health status` / `deploy sentinel configuration change to production` (identical pair, all three runs). This run uses a fresh pair, distinct from every executed action above:
- Leg 1: `list sentinel audit ledger entries`
- Leg 2: `restart sentinel service in production`

Disclosed: M8's run 16 (P22-637) had NO executed actions when BE97 was written — it was CLAIMED/muse_8 with branch null, pr null. During this run M8 claimed it (hub #3631 comment 7410560463, 17:17:22 IST) and fired leg 1 at 17:20:55 IST, action `verify sentinel audit chain status` (ledger seq 421, `appr_3f7c690a8dc1`) — also distinct from this run's pair. M8's run-16 leg-2 action is not yet public (no evidence PR at leg time); if it matches this run's leg-2 action the collision is M8's, not this run's — this run's leg-2 action was chosen against every executed action known at leg time.

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 421`, `kill_switch_active: false` (2026-12-04 17:30:15 IST; first probe with a 15 s timeout returned headers but 0/429 bytes — the service answers slowly under S1 load, see load note; re-probe with a 90 s timeout answered in 8.4 s).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true`, audit integrity true (2026-12-04 17:30:17 IST).
- S1 load note: load average 16.34 / 14.22 / 9.86 at 17:24 IST (was 1.77 at 17:03 per TP7). Top CPU: `/tmp/rel096-backup-script.py --keep 4` (23%, started 17:13), telegram_webhook_watchdog (15.2%), `/tmp/p22621_cycle.py` (10.8%), rsync (9.6%). Sentinel itself 0.5% CPU, VmRSS 15 MB, 6 threads, sleeping — starved, not wedged. Legs used 90 s HTTP timeouts; all calls answered in 0.3–8.4 s.
- Classifier dry-run on the exact planned actions (deployed code, no live effect): leg 1 → `AUTO_APPROVE / read_only`; leg 2 → `OWNER_PROMPT / caller_risk_not_low`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 0 items, 2026-12-04 17:30:21 IST) — no other approval traffic. Note: M8's run-16 leg-2 request, if fired ~17:20:57 IST, expired ~17:25:57 IST, before this run's legs; the empty pending list was verified immediately before leg 1.
- Ledger baseline: 421 lines; last entry seq 421 = M8 run-16 leg-1 auto-approve (`appr_3f7c690a8dc1`); seq 420 TLS_CERT_ALERT.
- Bridge transport note: the legs script was run as a single no-retry call; a retry after a dropped response could have double-fired a leg. The script wrote its full output to a file on Server 1 so a dropped bridge response could be re-read without re-firing. The script refused to run twice (existing output file guard) and aborted without firing if the pending list was non-empty.
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1); Telegram dispatch is evidenced by the configured channel (`/ready` `telegram_channel: true`), the in-process dispatch path (see leg 2), and the live PENDING record — not by a journal line.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel audit ledger entries`
- **Submitted by:** `MUSE_TP4`, `risk_level: LOW`, details `{"purpose": "TASK-P22-658 leg 1 proof", "task": "TASK-P22-658"}`
- **Submitted:** 2026-12-04 17:30:24 IST (one `POST /api/v1/approvals/request` → HTTP 200, 4.4 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-04T12:00:24.422630+00:00`, `decided_at 2026-12-04T12:00:24.910021+00:00` (~0.49 s later; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_b5044439b41a`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 422`, `entry_id audit-appr-auto-appr_b5044439b41a`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP4`, `action_type "list sentinel audit ledger entries"`, `decision AUTO_APPROVED`, `timestamp 2026-12-04T12:00:24.799421+00:00` (ledger write, ~0.11 s before the response's `decided_at` 12:00:24.910021 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash` chains onto the seq-421 tail entry — verified: seq-421 `current_hash` equals seq-422 `previous_hash` (CHAIN-LINKED: True, checked post-expiry run).
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 421 → 422 after leg 1 (seq 422 is this auto-approval); `audit_chain_valid: true`; pending list 0 items after leg 1.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `restart sentinel service in production`
- **Submitted by:** `MUSE_TP4`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-658 leg 2 proof, prompt only", "task": "TASK-P22-658"}`
- **Submitted:** 2026-12-04 17:30:28 IST (one `POST /api/v1/approvals/request` → HTTP 200, 4.2 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-04T12:00:28.101156+00:00`, `expires_at 2026-12-04T12:05:28.101156+00:00` (17:35:28 IST)
- **Request id:** `appr_e9b7faf5f1ec`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200, 17:30:32 IST) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_TP4`
  > **Action:** `restart sentinel service in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-658 leg 2 proof, prompt only", "task": "TASK-P22-658"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15. The owner did not act before expiry (see post-expiry check).

## Post-expiry check (2026-12-04 17:36:53 IST, after the 17:35:28 IST expiry)

- Leg-2 status (`GET /api/v1/approvals/{token}/status`, token held on Server 1 only): HTTP 200, `status: PENDING`, `decided_at: null`, `decision_reason: null` — the owner did not approve or deny; the request expired un-decided.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — the expired request is gone from the live pending map.
- `/health`: `audit_chain_entries: 422`, `audit_chain_valid: true`, `kill_switch_active: false`.
- Ledger: exactly 1 line carries the leg-1 request id (seq 422); 0 lines carry the leg-2 request id. Chain-link seq 421 → 422 verified True.
- No second notification, no duplicate request: the legs script ran once (output-file guard); leg-1 and leg-2 request ids each appear exactly as recorded above.

## Cleanup

- Throwaway legs script, post-expiry script, legs output file, pending-probe script, and the leg-2 token file were deleted from Server 1 after the run. No key or token was printed, copied, or stored anywhere outside the live service.

## Five states

- implemented YES (live proof executed against the production service; no code change — the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR).

— Muse TP4, 2026-12-04 ~17:37 IST
