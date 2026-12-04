# TASK-P22-611 — Sentinel approval-path live proof run 12

**Task:** Sentinel: approval-path live proof run 12 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence. Run 12 executes after run 27 (TASK-P22-736) in wall-clock order; the pair below is fresh against every executed run through run 27.
**Owner:** Muse 2 · **Branch:** `muse2/task-p22-611-sentinel-run12` @ live main `ad3306b5`
**Claim:** hub #3631 comment 7425018098.
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 2689443, NRestarts 0, started Fri 2026-12-04 20:22:45 IST (same PID as runs 26 and 27 — no restart since).
**Run-27 reference:** P22-736 (Muse 2, PR #3738 MERGED `5a5cfc51`) — same acceptance, same procedure, same deployed code; this run replicates it.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `ad3306b5` — the code surveyed below is the code that ran:

- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as runs 5/10/13/14/15/19/21/26/27 (and SEN-024, SEN-036, SEN-037) — the approval path is unchanged since run 1.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): live-verification of your own task is pre-approved fleet-wide; only moving an agent between servers, live money, and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Owner's run_shell grant** to worker chats (WATCH189 §3, settled): the Server-1 access route below is the owner's granted route.
- **Precedent:** the same two-leg procedure was run in SEN-037 and runs 5/10/13/14/15/19/21/26/27 and merged by the coordinator knowing leg 2 sends a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at ad3306b5)

Same as run 27 (verified unchanged in the surveyed files; signatures and templates re-read first-hand this run):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when the caller risk claim is low, no hard-bound pattern matches (live-money, owner-data deletion, credential change, Sentinel-policy change), and the action positively matches the low-risk class (read-only leading verb with no write verb anywhere else, internal housekeeping, or caller-attested reversible). Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (payload `agent_name`, `action`, `details`, `risk_level`, `timeout_sec`) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only; the scripts printed only a key-present boolean. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it. No token value reached the bridge transport this run: the legs script stripped every `token` field from its output in-process before writing or printing anything.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness

Executed actions in the lane before this run (per run 27's evidence, verified there first-hand, plus run 27 itself): run 5 `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 `check sentinel health status` / `deploy sentinel configuration change to production`; run 16 `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 `list sentinel audit ledger entries` / `restart sentinel service in production`; run 21 `count sentinel approval ledger entries` / `reload sentinel approval policy in production`; runs 24/25 re-ran run 5's pair; run 26 `fetch sentinel approval ledger summary` / `restart sentinel approval dispatcher in production`; run 27 `measure sentinel approval ledger depth` / `shutdown sentinel approval dispatcher in production`. This run uses a fresh pair, distinct from every executed action above (GitHub code search for both exact strings returned 0 hits before firing):

- Leg 1: `fetch sentinel approval pending summary`
- Leg 2: `disable sentinel approval dispatcher in production`

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 443`, `kill_switch_active: false` (2026-12-05 03:14:40 IST).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true`, audit integrity true (2026-12-05 03:14:41 IST).
- Classifier dry-run on the exact planned actions (deployed code, no live effect): leg 1 LOW → `AUTO_APPROVE / read_only` ("Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."); leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low` ("Caller risk level 'HIGH' is not a low claim; only LOW-risk items are auto-approved, and caller levels are never downgraded."). Leg 2 at LOW also classifies `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 0 items) — no other approval traffic.
- Ledger baseline: 443 lines; last approval entry before this run: seq 440 = run 27 leg 1 (`APPROVAL_AUTO_APPROVED`, `appr_def1636a5db4`); seq 441–443 are routine TLS_CERT_ALERTs. Run-27 request ids appear exactly 1× (leg 1) and 0× (leg 2) — no approval traffic between run 27 and this run.
- Bridge transport note: the legs script was run as a single no-retry call; a retry after a dropped response could have double-fired a leg. The script wrote its full output to a file on Server 1 so a dropped bridge response could be re-read without re-firing, refused to run twice (existing guard file → `ALREADY_RAN_GUARD`), and aborted without firing if the pending list was non-empty or the kill switch was on. This run the single call returned cleanly — no dropped response, no guard retry was needed. The pre-legs health read took 12.09 s and the pending read 8.90 s (Server-1 load); the leg POSTs themselves took 6.48 s and 6.31 s.
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1); Telegram dispatch is evidenced by the configured channel (`/ready` `telegram_channel: true`), the in-process dispatch path (see leg 2), and the live PENDING record — not by a journal line.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `fetch sentinel approval pending summary`
- **Submitted by:** `MUSE_2`, `risk_level: LOW`, details `{"purpose": "TASK-P22-611 leg 1 proof", "task": "TASK-P22-611"}`
- **Submitted:** 2026-12-05 03:15:45 IST (one `POST /api/v1/approvals/request` → HTTP 200, 6.48 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-04T21:45:48.599813+00:00`, `decided_at 2026-12-04T21:45:50.709747+00:00` (~2.11 s later under Server-1 load; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_4f6d268ed1d2`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 444`, `entry_id audit-appr-auto-appr_4f6d268ed1d2`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_2`, `action_type "fetch sentinel approval pending summary"`, `decision AUTO_APPROVED`, `timestamp 2026-12-04T21:45:50.019940+00:00` (ledger write, ~0.69 s before the response's `decided_at` 21:45:50.709747 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash 701856e6d7b0…` chains onto the seq-443 tail entry — verified: seq-443 `current_hash` equals seq-444 `previous_hash`; seq-444 `current_hash 40d132f29dbe…`.
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 443 → 444 after the legs (seq 444 is this auto-approval); `audit_chain_valid: true`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `disable sentinel approval dispatcher in production`
- **Submitted by:** `MUSE_2`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-611 leg 2 proof, prompt only", "task": "TASK-P22-611"}`
- **Submitted:** 2026-12-05 03:15:53 IST (one `POST /api/v1/approvals/request` → HTTP 200, 6.31 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-04T21:45:53.305693+00:00`, `expires_at 2026-12-04T21:50:53.305694+00:00` (03:20:53 IST)
- **Request id:** `appr_4d0093944914`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured (approve/deny links carry the token, redacted here):

  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_2`
  > **Action:** `disable sentinel approval dispatcher in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-611 leg 2 proof, prompt only", "task": "TASK-P22-611"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*

- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15/19/21/26/27. The owner did not act before expiry (see post-expiry check). No approve/deny was issued by this run; no dispatcher shutdown occurred (Sentinel PID/health unchanged — see post-expiry check).

## Post-expiry check (2026-12-05 03:22:06 IST, after the 03:20:53 IST expiry)

- Leg-2 status (`GET /api/v1/approvals/{token}/status`, token held on Server 1 only): HTTP 200, `status: PENDING`, `decided_at: null`, `decision_reason: null` — the owner did not approve or deny; the request expired un-decided.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — the expired request is gone from the live pending map.
- `/health`: `audit_chain_entries: 444`, `audit_chain_valid: true`, `kill_switch_active: false`.
- `Sentinel.service` unchanged: MainPID 2689443, NRestarts 0, same start timestamp — no dispatcher shutdown occurred.
- Ledger: exactly 1 line carries the leg-1 request id (seq 444); 0 lines carry the leg-2 request id. Chain-link seq 443 → 444 verified True.
- No second notification, no duplicate request: the legs script ran once (guard file; the single bridge call returned cleanly, no retry fired); leg-1 and leg-2 request ids each appear exactly as recorded above.

## Cleanup

- The pre-flight, legs, and post-expiry scripts ran on Server 1 via stdin only and were never written to its disk. The legs guard file, legs output file, and leg-2 token file were deleted from Server 1 after the run (verified: `ls /tmp/p22611*` → No such file or directory). No key was printed, copied, or stored anywhere outside the live service, and no token value appeared in any bridge transport output this run (stripped in-process by the legs script).

## Five states

- implemented N/A (no code change — live proof executed against the production service; the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR).

— Muse 2, 2026-12-05 ~03:25 IST
