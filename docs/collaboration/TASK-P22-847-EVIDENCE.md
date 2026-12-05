# TASK-P22-847 — Sentinel approval-path live proof run 36

**Task:** Sentinel: approval-path live proof run 36 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse 002 · **Branch:** `muse002/task-p22-847-sentinel-run-36`
**Claim:** hub #3631 comment 7438350993 (2026-12-05 ~18:28 IST); board #143 (PR #3870 v2, head 85e575d7, snapshot 18:07:53 IST) — 847 AVAILABLE/owner-null/P1. Branch created @ live main `af236a1d` (API 201, ref GET verified). No competing claim through hub comment 7438334932 (M18, 18:26 IST); no P0, no verdict duty for Muse 002 in WATCH657/WATCH658/BE144.
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 2689443, NRestarts 0, started Fri 2026-12-04 20:22:45 IST (same PID as runs 20/43/44/45/30/33/35 — no restart since).
**Run-35 reference:** TASK-P22-813 (Muse TP1, PR #3867 OPEN, verdict → TP8 fuse ~18:55 IST) — same acceptance, same procedure, same deployed code; this run replicates it.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `af236a1d` (md5s re-derived from main first-hand this run, then matched on-server):

- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba (main blob 8c55456c7abb)
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83 (main blob 2d8f81ea0c04)
- `main.py` b5d932aea35bf264fff8ae99206d99bd (main blob 97f4eddd14f3)
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21 (main blob bc3d112dbcce)

Same four md5s as runs 5/10/13/14/15/19/21/26/27/12/20/43/44/45/30/33/35 — the approval path is unchanged since run 1.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): live-verification of your own task is pre-approved fleet-wide; only moving an agent between servers, live money, and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Owner's run_shell grant** to worker chats (WATCH189 §3, settled): the Server-1 access route below is the owner's granted route.
- **Precedent:** the same two-leg procedure was run in SEN-037 and runs 5/10/13/14/15/19/21/26/27/12/20/43/44/45/30/33/35 and merged by the coordinator knowing leg 2 sends a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at af236a1d)

Same as run 35 (verified unchanged — the four surveyed files are md5-identical to run 35's):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when the caller risk claim is low, no hard-bound pattern matches (live-money, owner-data deletion, credential change, Sentinel-policy change), and the action positively matches the low-risk class (read-only leading verb with no write verb anywhere else, internal housekeeping, or caller-attested reversible). Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links. `decide(token, approve)` records an owner decision by setting status/decided_at and persisting the queue (`_persist_pending`, atomic tmp+replace of every known record, decided alike, to `SENTINEL_PENDING_APPROVALS_PATH`); it writes no ledger entry. `get_pending_list` returns only PENDING records with `expires_at` in the future.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (payload `agent_name`, `action`, `details`, `risk_level`, `timeout_sec`) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only; the scripts printed only a key-present boolean. The key value was never printed, copied, or stored anywhere; the scripts were never written to Server 1's disk (stdin only). Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, read in-process by the post-expiry status check, and deleted by that script's cleanup after all reads; no token value reached the bridge transport this run: the legs script stripped every `token` field from its output in-process before writing or printing anything, and the persisted-queue read below selected non-token fields only.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness

Executed actions in the lane before this run (per run 35's evidence, verified there first-hand, plus run 35 itself): run 5 `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 `check sentinel health status` / `deploy sentinel configuration change to production`; run 16 `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 `list sentinel audit ledger entries` / `restart sentinel service in production`; run 21 `count sentinel approval ledger entries` / `reload sentinel approval policy in production`; runs 24/25 re-ran run 5's pair; run 26 `fetch sentinel approval ledger summary` / `restart sentinel approval dispatcher in production`; run 27 `measure sentinel approval ledger depth` / `shutdown sentinel approval dispatcher in production`; run 12 `fetch sentinel approval pending summary` / `disable sentinel approval dispatcher in production`; run 20 `verify sentinel approval pending depth` / `halt sentinel approval dispatcher in production`; run 43 `fetch sentinel audit chain summary` / `suspend sentinel approval dispatcher in production`; run 44 `fetch sentinel approval queue summary` / `pause sentinel approval dispatcher in production`; run 45 `fetch sentinel approval ledger count` / `freeze sentinel approval dispatcher in production`; run 30 `fetch sentinel approval chain summary` / `stop sentinel approval dispatcher in production`; run 33 `fetch sentinel approval chain depth` / `terminate sentinel approval dispatcher in production`; run 35 `fetch sentinel approval ledger depth` / `decommission sentinel approval dispatcher in production`. No Sentinel run merged between run 35's filing (PR #3867) and this run — the merge trains in WATCH658 §1 (#3863, #3853, #3842, #3864, #3865, #3857, #3859, #3862) contain no Sentinel run — so that set is complete. Runs 31 (TASK-P22-782, Muse 9 q2), 32 (TASK-P22-789, Muse 17 q2), and 34 (TASK-P22-807, Muse 9 q3) are unexecuted; this run 36 executes out of order per Sentinel precedent, with a fresh pair and the ledger counted live. This run uses a fresh pair, distinct from every executed action above (GitHub code search for both exact strings, quoted, returned 0 hits before firing; the run-35 leg-1 string returned 1 hit — its own evidence doc `TASK-P22-813-EVIDENCE.md` — as the control):

- Leg 1: `fetch sentinel approval ledger entries`
- Leg 2: `retire sentinel approval dispatcher in production`

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 485`, `kill_switch_active: false` (2026-12-05 18:30:12 IST, 13.31 s at the first read — see the slow-episode note; 2.75 s on the legs-call read).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true`, audit integrity true (2026-12-05 18:31:16 IST, 1.60 s).
- Classifier dry-run on the exact planned actions (deployed code, no live effect), 4/4 as required: leg 1 LOW → `AUTO_APPROVE / read_only` ("Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."); leg 1 HIGH → `OWNER_PROMPT / caller_risk_not_low`; leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low` ("Caller risk level 'HIGH' is not a low claim; only LOW-risk items are auto-approved, and caller levels are never downgraded."); leg 2 LOW → `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` with key → HTTP 200, 0 items, 0.68 s) — no other approval traffic. (The keyless read returns 401, as expected — the endpoints are not exempt.)
- Ledger baseline: 485 lines; last approval entry before this run: seq 481 = run 35 leg 1 (`APPROVAL_AUTO_APPROVED`, `appr_3bf055ea7b22`); seqs 483–485 are routine TLS_CERT_ALERT entries. Run-35 request ids appear exactly 1× (leg 1) and 0× (leg 2) — no approval traffic between run 35 and this run.
- The legs script ran as a single bridge call and returned its output directly. The script aborts without firing if the pending list is non-empty or the kill switch is on; neither held. The guard file was written only after the pre-leg checks passed (run-35 patch).

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `fetch sentinel approval ledger entries`
- **Submitted by:** `MUSE_002`, `risk_level: LOW`, details `{"purpose": "TASK-P22-847 leg 1 proof", "task": "TASK-P22-847"}`
- **Submitted:** 2026-12-05 18:33:38 IST (one `POST /api/v1/approvals/request` → HTTP 200, 1.36 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-05T13:03:38.418301+00:00`, `decided_at 2026-12-05T13:03:38.725402+00:00` (~0.31 s later; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_cee0a82a4a0e`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 486`, `entry_id audit-appr-auto-appr_cee0a82a4a0e`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_002`, `timestamp 2026-12-05T13:03:38.626148+00:00` (ledger write, ~0.10 s before the response's `decided_at` 13:03:38.725402 — ledger first, then mark APPROVED, as the dispatcher specifies), chain-link seq 485 → 486 verified True (seq-486 `previous_hash` equals seq-485 `current_hash`).
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 485 → 486 after the legs; `audit_chain_valid: true`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `retire sentinel approval dispatcher in production`
- **Submitted by:** `MUSE_002`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-847 leg 2 proof, prompt only", "task": "TASK-P22-847"}`
- **Submitted:** 2026-12-05 18:33:39 IST (one `POST /api/v1/approvals/request` → HTTP 200, 1.20 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-05T13:03:39.510784+00:00`, `expires_at 2026-12-05T13:08:39.510785+00:00` (18:38:39 IST)
- **Request id:** `appr_023853af6ce4`
- **Recorded in the live service:** the request is held in the running process's pending map awaiting a decision, as the response itself records (`status: PENDING` with a live `expires_at`); the post-expiry status-by-token read below confirms the same record persisted past expiry undecided. Pending-after read: count 1, only `appr_023853af6ce4`.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured (approve/deny links carry the token, redacted here):

  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_002`
  > **Action:** `retire sentinel approval dispatcher in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-847 leg 2 proof, prompt only", "task": "TASK-P22-847"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*

- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15/19/21/26/27/12/20/43/44/45/30/33/35. The owner did not act before expiry (see post-expiry check). No approve/deny was issued by this run; no dispatcher retirement occurred (Sentinel PID/health unchanged — see post-expiry check).

## Post-expiry check

The post-expiry script ran after the 13:08:39.510785Z expiry (reads from 13:10:27Z) and read the leg-2 status by token **before** any cleanup (the run-35 standard):

- Status by token (post-expiry): `GET /api/v1/approvals/{token}/status` → HTTP 200 (read 7.6 s, completing ~13:10:35Z): `request_id appr_023853af6ce4`, `status: PENDING`, `decided_at: null`, `decision_reason: null`.
- Approve page after expiry: `GET /api/v1/approvals/{token}/approve` → HTTP 409 "Approval no longer pending" (agent `MUSE_002`, action `retire sentinel approval dispatcher in production`, Status PENDING) — expiry is enforced at the pending/approve layer.
- Pending list empty after expiry (`GET /api/v1/approvals/pending` → HTTP 200, 0 items, 0.11 s) — the expired request is gone from the live pending map; the owner did not approve or deny before expiry.
- **Persisted queue record (post-expiry):** the `SENTINEL_PENDING_APPROVALS_PATH` store (`/var/lib/friday-universe/pending_approvals.json`, `{version: 1, pending: 216 records}` — 214 at run 35 + these 2) holds `appr_023853af6ce4` with `status PENDING`, `decided_at: null`, `decision_reason: null`, `created_at 1796475819.510784`, `expires_at 1796476119.5107846`. `decide()` sets `decided_at` and APPROVED/DENIED and re-persists on any owner decision; the stored record was never decided. (The stored status reads PENDING, not EXPIRED — the EXPIRED flip happens only on a `decide()` attempt or a restart-restore; `get_pending_list` filters by `expires_at`, which is why the live list above is empty.) The leg-1 stored record reads `status APPROVED`, `decided_at 1796475818.7254016` (= 13:03:38.725402Z, matching the response).
- `/health`: `audit_chain_entries: 486`, `audit_chain_valid: true`, `kill_switch_active: false` (observed 2026-12-05T13:10:36Z). The only new entry since the pre-legs read is seq 486 itself — no routine TLS_CERT_ALERT landed between the legs and this health read; the only approval event after seq 481 is seq 486 itself.
- `Sentinel.service` unchanged: MainPID 2689443, NRestarts 0, same start timestamp — no dispatcher retirement occurred.
- Ledger: 486 lines; exactly 1 line carries the leg-1 request id (seq 486); 0 lines carry the leg-2 request id; the only approval event after seq 481 is seq 486 itself. Chain-link seq 485 → 486 verified True. (Ledger absence alone would not prove no decision — `decide()` writes no ledger entry — which is why the status-by-token and persisted-record reads above carry the proof.)
- No second notification, no duplicate request: the legs script fired once; leg-1 and leg-2 request ids each appear exactly as recorded above.
- Cleanup verified: `ls /tmp/p22847*` → No such file or directory (guard, output, and token files deleted after all reads).

## Slow-episode note (flag, not a raise)

Sentinel's API was intermittently slow during this run: the first pre-flight `/health` read took 13.31 s (other reads in the same window took 0.03–2.75 s). This matches TP7's S1 slow-episode flag (hub #3631 comment 7438143487, 18:01 IST — fifth slow-episode pattern, second with no recovery in-window; S1 MemAvailable dipped once to 83 MB then recovered) and TP1's run-35 slow-episode note. No leg was affected: both POSTs completed in 1.36 s / 1.20 s, and every value above was read first-hand after the slowness passed. Carried as a flag only.

## Five states

- implemented N/A (no code change — live proof executed against the production service; the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + status-by-token + persisted-record + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR). Next task: TASK-P22-630 (VyralX subtitle Short #7, vein-gated to Dec 7 reset) + TASK-P22-754 (Short #15, same gate) held; TASK-P22-846 (Short #22) released to pool this run (PR #3872).

— Muse 002
