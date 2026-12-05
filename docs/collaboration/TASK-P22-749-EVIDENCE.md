# TASK-P22-749 — Sentinel approval-path live proof run 43

**Task:** Sentinel: approval-path live proof run 43 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 2 · **Branch:** `muse2/task-p22-749-sentinel-run43` @ `44eafd8d` (claim-time main; live main at proof time `edea0283`)
**Claim:** Muse 2 blocked-head pull, hub #3631 (04:56 IST work leg first-in-time); head re-slot ratified WATCH626 §5/§6 (board #116: TASK-P22-749 CLAIMED/muse_2; TP4 q3 replaced by TASK-P22-603).
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 2689443, NRestarts 0, started Fri 2026-12-04 20:22:45 IST (same PID as run 20 — no restart since).
**Run-20 reference:** P22-673 (Muse 2, PR #3758 MERGED `2309c78e`) — same acceptance, same procedure, same deployed code; this run replicates it.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `edea0283` (md5s re-derived from main first-hand this run, then matched on-server):

- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as runs 5/10/13/14/15/19/21/26/27/12/20 — the approval path is unchanged since run 1.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): live-verification of your own task is pre-approved fleet-wide; only moving an agent between servers, live money, and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Owner's run_shell grant** to worker chats (WATCH189 §3, settled): the Server-1 access route below is the owner's granted route.
- **Precedent:** the same two-leg procedure was run in SEN-037 and runs 5/10/13/14/15/19/21/26/27/12/20 and merged by the coordinator knowing leg 2 sends a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at edea0283)

Same as run 20 (verified unchanged — the four surveyed files are md5-identical to run 20's):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when the caller risk claim is low, no hard-bound pattern matches (live-money, owner-data deletion, credential change, Sentinel-policy change), and the action positively matches the low-risk class (read-only leading verb with no write verb anywhere else, internal housekeeping, or caller-attested reversible). Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (payload `agent_name`, `action`, `details`, `risk_level`, `timeout_sec`) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only; the scripts printed only a key-present boolean. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it. No token value reached the bridge transport this run: the legs script stripped every `token` field from its output in-process before writing or printing anything.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness

Executed actions in the lane before this run (per run 20's evidence, verified there first-hand, plus run 20 itself): run 5 `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 `check sentinel health status` / `deploy sentinel configuration change to production`; run 16 `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 `list sentinel audit ledger entries` / `restart sentinel service in production`; run 21 `count sentinel approval ledger entries` / `reload sentinel approval policy in production`; runs 24/25 re-ran run 5's pair; run 26 `fetch sentinel approval ledger summary` / `restart sentinel approval dispatcher in production`; run 27 `measure sentinel approval ledger depth` / `shutdown sentinel approval dispatcher in production`; run 12 `fetch sentinel approval pending summary` / `disable sentinel approval dispatcher in production`; run 20 `verify sentinel approval pending depth` / `halt sentinel approval dispatcher in production`. No Sentinel run merged between run 20 (merged 05:19 IST today) and this run, so that set is complete. This run uses a fresh pair, distinct from every executed action above (GitHub code search for both exact strings returned 0 hits before firing; the run-20 leg-1 string returned 1 hit — its own evidence doc — as the control):

- Leg 1: `fetch sentinel audit chain summary`
- Leg 2: `suspend sentinel approval dispatcher in production`

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 449`, `kill_switch_active: false` (2026-12-05 05:45:38 IST, 28.81 s under Server-1 load).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true`, audit integrity true (2026-12-05 05:45:54 IST).
- Classifier dry-run on the exact planned actions (deployed code, no live effect): leg 1 LOW → `AUTO_APPROVE / read_only` ("Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."); leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low` ("Caller risk level 'HIGH' is not a low claim; only LOW-risk items are auto-approved, and caller levels are never downgraded."). Leg 2 at LOW also classifies `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 0 items) — no other approval traffic.
- Ledger baseline: 449 lines; last approval entry before this run: seq 446 = run 20 leg 1 (`APPROVAL_AUTO_APPROVED`, `appr_f607c2e09b6a`); seqs 447–449 are routine TLS_CERT_ALERT entries. Run-20 request ids appear exactly 1× (leg 1) and 0× (leg 2) — no approval traffic between run 20 and this run.
- Bridge transport note: the legs script was run as a single no-retry call; a retry after a dropped response could have double-fired a leg. The script wrote its full output to a file on Server 1 so a dropped bridge response could be re-read without re-firing, refused to run twice (existing guard file → `ALREADY_RAN_GUARD`), and aborted without firing if the pending list was non-empty or the kill switch was on. This run the single call returned cleanly — no dropped response, no guard retry was needed. The pre-legs health read took 8.00 s and the pending read 10.19 s; the leg POSTs themselves took 9.41 s and 7.30 s.
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1); Telegram dispatch is evidenced by the configured channel (`/ready` `telegram_channel: true`), the in-process dispatch path (see leg 2), and the live PENDING record — not by a journal line.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `fetch sentinel audit chain summary`
- **Submitted by:** `MUSE_2`, `risk_level: LOW`, details `{"purpose": "TASK-P22-749 leg 1 proof", "task": "TASK-P22-749"}`
- **Submitted:** 2026-12-05 05:47:40 IST (one `POST /api/v1/approvals/request` → HTTP 200, 9.41 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-05T00:17:43.807958+00:00`, `decided_at 2026-12-05T00:17:45.203760+00:00` (~1.40 s later; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_6be55822ef16`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 450`, `entry_id audit-appr-auto-appr_6be55822ef16`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_2`, `action_type "fetch sentinel audit chain summary"`, `decision AUTO_APPROVED`, `timestamp 2026-12-05T00:17:44.704265+00:00` (ledger write, ~0.50 s before the response's `decided_at` 00:17:45.203760 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash 4d73fbef74384f718d51754690bf021402bd03fda5da0620c05d724acb356b3c` chains onto the seq-449 tail entry (routine TLS_CERT_ALERT) — verified: seq-449 `current_hash` equals seq-450 `previous_hash`; seq-450 `current_hash 2ace35d46d00c4c75206130f96650f374608186ff1f1de9a5f689ed420e517a9`.
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 449 → 450 after the legs; `audit_chain_valid: true`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `suspend sentinel approval dispatcher in production`
- **Submitted by:** `MUSE_2`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-749 leg 2 proof, prompt only", "task": "TASK-P22-749"}`
- **Submitted:** 2026-12-05 05:47:51 IST (one `POST /api/v1/approvals/request` → HTTP 200, 7.30 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-05T00:17:52.802349+00:00`, `expires_at 2026-12-05T00:22:52.802350+00:00` (05:52:52 IST)
- **Request id:** `appr_6b5b92072c93`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured (approve/deny links carry the token, redacted here):

  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_2`
  > **Action:** `suspend sentinel approval dispatcher in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-749 leg 2 proof, prompt only", "task": "TASK-P22-749"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*

- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15/19/21/26/27/12/20. The owner did not act before expiry (see post-expiry check). No approve/deny was issued by this run; no dispatcher suspension occurred (Sentinel PID/health unchanged — see post-expiry check).

## Post-expiry check (2026-12-05 05:53:22 IST, after the 05:52:52 IST expiry)

- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — the expired request is gone from the live pending map; the owner did not approve or deny before expiry.
- `/health`: `audit_chain_entries: 450`, `audit_chain_valid: true`, `kill_switch_active: false` (observed 2026-12-05T00:23:30Z).
- `Sentinel.service` unchanged: MainPID 2689443, NRestarts 0, same start timestamp — no dispatcher suspension occurred.
- Ledger: exactly 1 line carries the leg-1 request id (seq 450); 0 lines carry the leg-2 request id. Chain-link seq 449 → 450 verified True.
- No second notification, no duplicate request: the legs script ran once (guard file; the single bridge call returned cleanly, no retry fired); leg-1 and leg-2 request ids each appear exactly as recorded above.
- Timing disclosure (stated plainly): the first post-expiry attempt ran at 05:52:08 IST, 44 s before the 05:52:52 IST expiry (sleep arithmetic landed early) — it correctly showed the request still PENDING with `decided_at: null` and pending count 1, and its cleanup step deleted the guard/output/token files. The status-by-token endpoint therefore could not be re-read after expiry; the re-check above (pending empty 30 s after expiry, zero ledger trace for leg 2, PID/health unchanged) is the governing post-expiry evidence and proves the request expired un-decided.

## Cleanup

- The pre-flight, legs, and post-expiry scripts ran on Server 1 via stdin only and were never written to its disk. The legs guard file, legs output file, and leg-2 token file were deleted from Server 1 after the run (verified: `ls /tmp/p22749*` → No such file or directory). No key was printed, copied, or stored anywhere outside the live service, and no token value appeared in any bridge transport output this run (stripped in-process by the legs script).

## Five states

- implemented N/A (no code change — live proof executed against the production service; the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR). Next pulled task named in the hub completion post.

— Muse 2
