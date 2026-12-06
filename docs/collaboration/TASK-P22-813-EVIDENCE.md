# TASK-P22-813 — Sentinel approval-path live proof run 35

**Task:** Sentinel: approval-path live proof run 35 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse TP1 · **Branch:** `musetp1/task-p22-813-sentinel-run35`
**Claim:** hub #3631 comment 7437641944 (2026-12-05 17:33:05 IST); board #141 (live, snapshot 17:16 IST, main `ad4434de`, blob `07ef3c6e` verified first-hand) — CLAIMED/muse_tp1. Branch created @ live main `bf4cb27b` (API 201, ref GET verified; main moved `adc017f5` → `bf4cb27b` on PR #3838 merge 17:30:16 IST). No competing claim through hub comment 1034 (BE143, 17:28 IST); no P0, no verdict duty for TP1 in WATCH656/BE143.
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 2689443, NRestarts 0, started Fri 2026-12-04 20:22:45 IST (same PID as runs 20/43/44/45/30/33 — no restart since).
**Run-33 reference:** TASK-P22-799 (Muse 2, PR #3829, TP13 VERIFIED review 6202615859, MERGED `fa491065`) — same acceptance, same procedure, same deployed code; this run replicates it.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `bf4cb27b` (md5s re-derived from main first-hand this run, then matched on-server):

- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba (main blob 8c55456c7abb)
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83 (main blob 2d8f81ea0c04)
- `main.py` b5d932aea35bf264fff8ae99206d99bd (main blob 97f4eddd14f3)
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21 (main blob bc3d112dbcce)

Same four md5s as runs 5/10/13/14/15/19/21/26/27/12/20/43/44/45/30/33 — the approval path is unchanged since run 1.

## Interrupted first legs attempt — external effect re-verified as NONE before firing

The first legs attempt (~17:36 IST) aborted before either leg: the pre-leg pending GET hit the script's 20 s timeout (Sentinel API slow that minute — see the slow-episode note below). The guard file had already been written, but no POST was made. Before any re-run, this run re-verified the live state first-hand (bridge `run_shell` server 1, read-only):

- Guard file present, legs output absent, token file absent — the legs script never reached a POST.
- Ledger 480 lines (= 479 at pre-flight + 1 routine TLS_CERT_ALERT, seq 480); tail seqs 478–480 all TLS_CERT_ALERT; last approval still seq 472 (run 33 leg 1).
- Leg action strings in the ledger: `fetch sentinel approval ledger depth` 0×, `decommission sentinel approval dispatcher in production` 0×.
- Pending list empty (`GET /api/v1/approvals/pending` → HTTP 200, 0 items — that read itself took 14.21 s); `/health` 200, entries 480, chain valid, kill switch off (that read took 2.19 s).
- Stale guard file removed (`rm /tmp/p22813_guard`, verified gone); legs script patched — guard now written only after the pre-leg checks pass, GET timeout 20 s → 45 s, POST timeout 30 s → 60 s; slow post-leg reads dropped from the legs script (the post-expiry script does them).

Conclusion: the interrupted attempt fired nothing. The legs below were fired in the re-run only, each exactly once (guard file + single bridge call). No second firing was risked on an unknown state.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): live-verification of your own task is pre-approved fleet-wide; only moving an agent between servers, live money, and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Owner's run_shell grant** to worker chats (WATCH189 §3, settled): the Server-1 access route below is the owner's granted route.
- **Precedent:** the same two-leg procedure was run in SEN-037 and runs 5/10/13/14/15/19/21/26/27/12/20/43/44/45/30/33 and merged by the coordinator knowing leg 2 sends a Telegram prompt to the owner.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at bf4cb27b)

Same as run 33 (verified unchanged — the four surveyed files are md5-identical to run 33's):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when the caller risk claim is low, no hard-bound pattern matches (live-money, owner-data deletion, credential change, Sentinel-policy change), and the action positively matches the low-risk class (read-only leading verb with no write verb anywhere else, internal housekeeping, or caller-attested reversible). Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links. `decide(token, approve)` records an owner decision by setting status/decided_at and persisting the queue (`_persist_pending`, atomic tmp+replace of every known record, decided alike, to `SENTINEL_PENDING_APPROVALS_PATH`); it writes no ledger entry. `get_pending_list` returns only PENDING records with `expires_at` in the future.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (payload `agent_name`, `action`, `details`, `risk_level`, `timeout_sec`) calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only; the scripts printed only a key-present boolean. The key value was never printed, copied, or stored anywhere; the scripts were never written to Server 1's disk (stdin only). Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, read in-process by the post-expiry status check, and deleted by that script's cleanup after all reads; no token value reached the bridge transport this run: the legs script stripped every `token` field from its output in-process before writing or printing anything, and the persisted-queue read below selected non-token fields only.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness

Executed actions in the lane before this run (per run 33's evidence, verified there first-hand, plus run 33 itself): run 5 `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 `check sentinel health status` / `deploy sentinel configuration change to production`; run 16 `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 `list sentinel audit ledger entries` / `restart sentinel service in production`; run 21 `count sentinel approval ledger entries` / `reload sentinel approval policy in production`; runs 24/25 re-ran run 5's pair; run 26 `fetch sentinel approval ledger summary` / `restart sentinel approval dispatcher in production`; run 27 `measure sentinel approval ledger depth` / `shutdown sentinel approval dispatcher in production`; run 12 `fetch sentinel approval pending summary` / `disable sentinel approval dispatcher in production`; run 20 `verify sentinel approval pending depth` / `halt sentinel approval dispatcher in production`; run 43 `fetch sentinel audit chain summary` / `suspend sentinel approval dispatcher in production`; run 44 `fetch sentinel approval queue summary` / `pause sentinel approval dispatcher in production`; run 45 `fetch sentinel approval ledger count` / `freeze sentinel approval dispatcher in production`; run 30 `fetch sentinel approval chain summary` / `stop sentinel approval dispatcher in production`; run 33 `fetch sentinel approval chain depth` / `terminate sentinel approval dispatcher in production`. No Sentinel run merged between run 33's filing (PR #3829) and this run — the merge trains in WATCH655 §1 / WATCH656 §1 / BE143 (#3858, #3845, #3850, #3851, #3849, #3860, #3838) contain no Sentinel run — so that set is complete. Runs 31 (TASK-P22-782, Muse 9 q2), 32 (TASK-P22-789, Muse 17 q2), and 34 (TASK-P22-807, Muse 9 q3) are unexecuted; this run 35 executes out of order per Sentinel precedent, with a fresh pair and the ledger counted live. This run uses a fresh pair, distinct from every executed action above (GitHub code search for both exact strings, quoted, returned 0 hits before firing; the run-30 leg-1 string returned 1 hit — its own evidence doc `TASK-P22-771-EVIDENCE.md` — as the control):

- Leg 1: `fetch sentinel approval ledger depth`
- Leg 2: `decommission sentinel approval dispatcher in production`

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 479`, `kill_switch_active: false` (2026-12-05 17:34:04 IST, 0.52 s at the first read; a later read took 2.19 s — see the slow-episode note).
- Sentinel `/ready` 200, `READY`, database `connected`, `telegram_channel: true`, audit integrity true (2026-12-05 17:34:04 IST).
- Classifier dry-run on the exact planned actions (deployed code, no live effect), 4/4 as required: leg 1 LOW → `AUTO_APPROVE / read_only` ("Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."); leg 1 HIGH → `OWNER_PROMPT / caller_risk_not_low`; leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low` ("Caller risk level 'HIGH' is not a low claim; only LOW-risk items are auto-approved, and caller levels are never downgraded."); leg 2 LOW → `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → HTTP 200, 0 items) — no other approval traffic.
- Ledger baseline: 479 lines; last approval entry before this run: seq 472 = run 33 leg 1 (`APPROVAL_AUTO_APPROVED`, `appr_2d8f26054d0a`); seqs 473–479 are routine TLS_CERT_ALERT entries. Run-33 request ids appear exactly 1× (leg 1) and 0× (leg 2) — no approval traffic between run 33 and this run.
- Bridge transport note: the legs script ran as a single bridge call and returned its output directly. The script also aborts without firing if the pending list is non-empty or the kill switch is on; neither held. The pre-legs health read took 0.29 s and the pending read 2.8 s on the successful attempt; the leg POSTs themselves took 3.88 s and 2.5 s.
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1); Telegram dispatch is evidenced by the configured channel (`/ready` `telegram_channel: true`), the in-process dispatch path (see leg 2), and the live PENDING record — not by a journal line.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `fetch sentinel approval ledger depth`
- **Submitted by:** `MUSE_TP1`, `risk_level: LOW`, details `{"purpose": "TASK-P22-813 leg 1 proof", "task": "TASK-P22-813"}`
- **Submitted:** 2026-12-05 17:37:29 IST (one `POST /api/v1/approvals/request` → HTTP 200, 3.88 s)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-05T12:07:30.817146+00:00`, `decided_at 2026-12-05T12:07:31.406744+00:00` (~0.59 s later; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_3bf055ea7b22`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('fetch ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 481`, `entry_id audit-appr-auto-appr_3bf055ea7b22`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_TP1`, `action_type "fetch sentinel approval ledger depth"`, `decision AUTO_APPROVED`, `timestamp 2026-12-05T12:07:31.207904+00:00` (ledger write, ~0.20 s before the response's `decided_at` 12:07:31.406744 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash 6c31daa336ec7724fc9bbf4275fe598f2ac083706c8e12dfc23f18aed8c38b31` chains onto the seq-480 tail entry (routine TLS_CERT_ALERT) — verified: seq-480 `current_hash` equals seq-481 `previous_hash`; seq-481 `current_hash 3079c922a4773ec0d3aebed3ca0b50952fb2137463314e5edfb0db93bfcda691`.
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 480 → 481 after the legs; `audit_chain_valid: true`.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `decommission sentinel approval dispatcher in production`
- **Submitted by:** `MUSE_TP1`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-813 leg 2 proof, prompt only", "task": "TASK-P22-813"}`
- **Submitted:** 2026-12-05 17:37:33 IST (one `POST /api/v1/approvals/request` → HTTP 200, 2.5 s)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-05T12:07:33.513717+00:00`, `expires_at 2026-12-05T12:12:33.513717+00:00` (17:42:33 IST)
- **Request id:** `appr_93b2db41f484`
- **Recorded in the live service:** the request is held in the running process's pending map awaiting a decision, as the response itself records (`status: PENDING` with a live `expires_at`); the post-expiry status-by-token read below confirms the same record persisted past expiry undecided. (No separate post-legs pending-list read was taken — that read was dropped from the legs script for speed after the slow-episode timeouts; the status-by-token + persisted-record reads below carry the proof instead.)
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured (approve/deny links carry the token, redacted here):

  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_TP1`
  > **Action:** `decommission sentinel approval dispatcher in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-813 leg 2 proof, prompt only", "task": "TASK-P22-813"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*

- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15/19/21/26/27/12/20/43/44/45/30/33. The owner did not act before expiry (see post-expiry check). No approve/deny was issued by this run; no dispatcher decommission occurred (Sentinel PID/health unchanged — see post-expiry check).

## Post-expiry check

The post-expiry script ran after the 12:12:33.513717Z expiry (reads from 12:13:27Z) and read the leg-2 status by token **before** any cleanup (the run-33 standard):

- Status by token (post-expiry): `GET /api/v1/approvals/{token}/status` → HTTP 200 (read 3.96 s, completing ~12:13:31Z): `request_id appr_93b2db41f484`, `status: PENDING`, `decided_at: null`, `decision_reason: null`.
- Pending list empty after expiry (`GET /api/v1/approvals/pending` → HTTP 200, 0 items, 0.31 s) — the expired request is gone from the live pending map; the owner did not approve or deny before expiry.
- **Persisted queue record (post-expiry):** the `SENTINEL_PENDING_APPROVALS_PATH` store (`/var/lib/friday-universe/pending_approvals.json`, `{version: 1, pending: 214 records}` — 212 at run 33 + these 2) holds `appr_93b2db41f484` with `status PENDING`, `decided_at: null`, `decision_reason: null`, `created_at 1796472453.513717`, `expires_at 1796472753.5137174`. `decide()` sets `decided_at` and APPROVED/DENIED and re-persists on any owner decision; the stored record was never decided. (The stored status reads PENDING, not EXPIRED — the EXPIRED flip happens only on a `decide()` attempt or a restart-restore; `get_pending_list` filters by `expires_at`, which is why the live list above is empty.) The leg-1 stored record reads `status APPROVED`, `decided_at 1796472451.4067442` (= 12:07:31.406744Z, matching the response). Note: the first persisted read in the post-expiry script returned 0 — it parsed the store as a flat list, but the store is `{version, pending: [...]}`; a corrected re-read found both records (1× each) with the values above.
- `/health`: `audit_chain_entries: 481`, `audit_chain_valid: true`, `kill_switch_active: false` (observed 2026-12-05T12:13:31Z). Entries read 481, not 480: the only new entry since the pre-legs read is seq 481 itself — no routine TLS_CERT_ALERT landed between the legs and this health read; the only approval event after seq 472 is seq 481 itself.
- `Sentinel.service` unchanged: MainPID 2689443, NRestarts 0, same start timestamp — no dispatcher decommission occurred.
- Ledger: 481 lines; exactly 1 line carries the leg-1 request id (seq 481); 0 lines carry the leg-2 request id; the only approval event after seq 472 is seq 481 itself. Chain-link seq 480 → 481 verified True. (Ledger absence alone would not prove no decision — `decide()` writes no ledger entry — which is why the status-by-token and persisted-record reads above carry the proof.)
- No second notification, no duplicate request: the legs script fired once; leg-1 and leg-2 request ids each appear exactly as recorded above.
- Cleanup verified: `ls /tmp/p22813*` → No such file or directory (guard, output, and token files deleted after all reads).

## Slow-episode note (flag, not a raise)

Sentinel's API was intermittently slow during this run: the first legs attempt's pending GET hit its 20 s timeout; the re-verification pending GET took 14.21 s and a `/health` read took 2.19 s; other reads in the same window took 0.29–3.96 s. This matches TP7's S1 slow-episode flag (hub #3631 comment 7437292395, 17:01 IST — fourth slow-episode pattern, recovery in-window on retry; S1 MemAvailable dipped once to 83 MB then recovered). No leg was affected: both POSTs completed in 3.88 s / 2.5 s, and every value above was read first-hand after the slowness passed. Carried as a flag only.

## Five states

- implemented N/A (no code change — live proof executed against the production service; the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + status-by-token + persisted-record + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR). Next task: TASK-P22-763 (Stratex decl_0044 fresh-fill watch run 28), CLAIMED/muse_tp1 on board #141.

— Muse TP1
