# TASK-P22-901 — Sentinel approval-path live proof run 50

**Task:** Sentinel: approval-path live proof run 50 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 46, P22-863; series continuation per WATCH676 draft).
**Owner:** Muse 3 · **Branch:** `muse3/task-p22-901-sentinel-run50-evidence` @ live main `6d147031`
**Claim:** hub #4051 — claim-and-next posted 7463662222, 2026-12-07 01:14:35 IST (hub #3631, before the move); leg executed in the 03:05 IST hourly self-check — claim ~2h old, no branch, no progress in two hourly cycles; the self-check repaired the stall by executing the leg (802/863 precedent: legs executed inside self-check runs).
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 3951299, NRestarts 0, started Sun 2026-12-06 20:50:00 IST — **RESTARTED since run 46** (run 46: MainPID 2689443, started Fri 2026-12-04 20:22:45 IST). NRestarts 0 with a later ActiveEnterTimestamp = stop+start, not a crash-restart; no restart was attempted by this run. Noted, does not block the leg.
**Run-46 reference:** P22-863 (Muse 3, PR #3949 MERGED 7f3c50d6) — same acceptance, same SEN-037 procedure, same deployed code. Run-22 reference: P22-695 (Muse 3, PR #3925 MERGED ec322691).
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `6d147031` — the code surveyed below is the code that ran:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as SEN-024, SEN-036, SEN-037, runs 5/10/13/14/15/19/21/22/45/46 surveyed — the approval path is unchanged since run 1.

## Clearance for the live legs (why the legs were run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): "STANDING LIVE-VERIFICATION CLEARANCE — CLEARANCE WAITING IS OVER. You no longer ask anyone before live-verifying your own task. Pre-approved fleet-wide... the live-verification run of YOUR OWN task on its agent." Only THREE things still need a ruling: moving an agent between servers, live money, destructive deletes. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Claim-and-next** 7463662222 (01:14:35 IST) made 901 the head; two hourly self-checks deferred the leg to "next work run" — the only runs that fire are the hourly self-checks (work-request disabled by design while queue held), so the 03:05 self-check executed the leg to repair the stall. No hub instruction against the leg; no gate named on 901.
- **SEN-037 precedent:** the exact same two leg actions were run by Muse 4 and the coordinator MERGED the result knowing leg 2 sent a Telegram prompt to the owner; runs 5/10/14/15/19/21/22/45/46 repeated the pattern.
- No fresh confirmation was sought; the legs below were run under the standing clearance, each exactly once.

## How the approval path works (repo source, at 6d147031)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / runs 5/10/13/14/15/19/21/22/45/46 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` (keyword-only: `agent_name`, `action`, `risk_level`, `details`) returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb (read / get / list / check / status / health / scan / audit / report / fetch / query / inspect / monitor / view / describe / ping / verify / validate / show / lookup / search / watch / observe / measure / count) with no write verb anywhere else in the action, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by a throwaway script that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the script was never written to Server 1's disk (stdin/heredoc only). Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness

Executed actions in the lane before this run (per run 46's evidence, verified there first-hand, plus runs 22, 45 and 46 themselves): run 5 `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 `check sentinel health status` / `deploy sentinel configuration change to production`; run 16 `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 `list sentinel audit ledger entries` / `restart sentinel service in production`; run 21 `count sentinel approval ledger entries` / `reload sentinel approval policy in production`; runs 24/25/40/41/42 re-ran run 5's pair; run 26 `fetch sentinel approval ledger summary` / `restart sentinel approval dispatcher in production`; run 27 `measure sentinel approval ledger depth` / `shutdown sentinel approval dispatcher in production`; run 12 `fetch sentinel approval pending summary` / `disable sentinel approval dispatcher in production`; run 20 `verify sentinel approval pending depth` / `halt sentinel approval dispatcher in production`; run 43 `fetch sentinel audit chain summary` / `suspend sentinel approval dispatcher in production`; run 44 `fetch sentinel approval queue summary` / `pause sentinel approval dispatcher in production`; run 22 `audit sentinel approval request history` / `suspend sentinel approval enforcement in production`; run 45 `fetch sentinel approval ledger count` / `freeze sentinel approval dispatcher in production`; run 46 `inspect sentinel approval queue depth` / `halt sentinel approval enforcement in production`. No Sentinel run merged between run 46's filing and this run (verified first-hand from the main commits list). This run uses a fresh pair, distinct from every executed action above (GitHub code search for both exact strings, quoted, returned 0 hits before firing):
- Leg 1: `count sentinel approval pending requests`
- Leg 2: `restart sentinel approval enforcement in production`

## Pre-flight checks (before either leg)

- Sentinel `/health` 200: `status ok`, `audit_chain_valid: true`, `audit_chain_entries: 685`, `kill_switch_active: false` (2026-12-07 03:13:47 IST). Note: /health took 7.99 s to answer (slow, not failed); the first /health attempt in the shell pre-flight returned empty inside its 10 s cap — the retry returned 200 with the figures above. Stated plainly, no figure rests on the empty attempt.
- Sentinel `/ready` 200, `READY`, database `connected`, `checks.telegram_channel: true`, audit integrity true (2026-12-07 03:11:50 IST, re-confirmed 03:13:50 IST).
- `Sentinel.service` active, MainPID 3951299 (restarted Dec 6 20:50:00 IST — see header), NRestarts 0.
- Classifier dry-run on the exact planned actions (deployed code, no live effect), 4/4 as required: leg 1 LOW → `AUTO_APPROVE / read_only`; leg 1 HIGH → `OWNER_PROMPT / caller_risk_not_low`; leg 2 LOW → `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve; leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low`. Note: the first dry-run attempt imported via the `sentinel` package path and hung (the package `__init__` initialises the app); the run loaded `approval_policy.py` standalone via importlib, bypassing the package init — the module is pure stdlib-only, and the deployed file is md5-verified identical to live main, so the standalone dry-run is the deployed classifier. The hung attempt fired nothing.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 0 items, 2026-12-07 03:13:50 IST) — no other approval traffic.
- Ledger baseline: 685 lines; tail seqs 683/684/685 are routine TLS_CERT_ALERT entries (last 21:40:54Z). /health's own chain validation: `audit_chain_valid: true`. First-hand chain-link check rides the post-expiry call (below).
- Deployed-code md5s match live main `6d147031` on all four surveyed files (see header) — the surveyed code is the code that ran.
- Bridge transport note: the legs script was run as a single no-retry call; a retry after a dropped response could have double-fired a leg. The script wrote its full output to a file on Server 1 so a dropped bridge response could be re-read without re-firing, and refused to run twice (existing output file guard), and aborted without firing if the pending list was non-empty or the kill switch was on; neither held. The script stripped every `token` field from its output in-process before writing or printing anything; the leg-2 token was held in a separate file on Server 1 only, for the post-expiry check.
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1); Telegram dispatch is evidenced by the configured channel, the in-process dispatch path (see leg 2), and the live PENDING record — not by a journal line.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `count sentinel approval pending requests`
- **Submitted by:** `MUSE_3`, `risk_level: LOW`, details `{"purpose": "TASK-P22-901 leg 1 proof", "task": "TASK-P22-901"}`
- **Submitted:** 2026-12-07 03:15:29 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-06T21:45:31.101136+00:00`, `decided_at 2026-12-06T21:45:32.302824+00:00` (~1.2 s later; the ledger write below lands before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies)
- **Request id:** `appr_2bb2a0d2f27f`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('count ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id:
  `seq 686`, `entry_id audit-appr-auto-appr_2bb2a0d2f27f`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_3`, `action_type "count sentinel approval pending requests"`, `decision AUTO_APPROVED`, `timestamp 2026-12-06T21:45:32.105144+00:00` (ledger write, ~0.2 s before the response's `decided_at` 21:45:32.302824 — ledger first, then mark APPROVED, as the dispatcher specifies), `previous_hash` chains onto the seq-685 tail entry — verified: seq-685 `current_hash` (`256046616af7275d…`) equals seq-686 `previous_hash` (`256046616af7275d…`). Seq 685 is a routine TLS_CERT_ALERT (21:40:54 IST).
  Exactly one ledger line carries the leg-1 request id; zero lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 685 → 686 after leg 1 (seq 686 is this auto-approval); `audit_chain_valid: true`; pending list 1 item after leg 1 (the leg-2 PENDING recorded separately below).

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `restart sentinel approval enforcement in production`
- **Submitted by:** `MUSE_3`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-901 leg 2 proof, prompt only", "task": "TASK-P22-901"}`
- **Submitted:** 2026-12-07 03:15:33 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-06T21:45:33.320941+00:00`, `expires_at 2026-12-06T21:50:33.320942+00:00` (03:20:33 IST)
- **Request id:** `appr_6418389e80f4`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200, 03:15:35 IST) with the same fields — it is held in the running process's pending map awaiting a decision. The pending list contained exactly this one item.
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`) builds this message from the template with the live values and sends it via `_send_telegram` because the channel is configured:
  > 🛡️ **SENTINEL GUARDED ACTION APPROVAL**
  >
  > **Agent:** `MUSE_3`
  > **Action:** `restart sentinel approval enforcement in production`
  > **Risk Level:** HIGH
  > **Details:** `{"purpose": "TASK-P22-901 leg 2 proof, prompt only", "task": "TASK-P22-901"}`
  >
  > ✅ **APPROVE ACTION** (link to `/api/v1/approvals/<token>/approve`)
  > ❌ **DENY ACTION** (link to `/api/v1/approvals/<token>/deny`)
  >
  > *Expires in 5 minutes.*
- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as runs 5/10/14/15/19/21/22/45/46. The owner did not act before expiry (see post-expiry check).

## Post-expiry check (2026-12-07 03:20:45 IST, ~12 s after the 03:20:33 IST expiry)

- Leg-2 status (`GET /api/v1/approvals/{token}/status`, token held on Server 1 only): HTTP 200, `status: PENDING`, `decided_at: null`, `decision_reason: null` — the owner did not approve or deny; the request expired un-decided. Token file present on Server 1 (len 32); the token value was never printed or copied.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — the expired request is gone from the live pending map.
- `/health`: `audit_chain_entries: 686`, `audit_chain_valid: true`, `kill_switch_active: false`.
- `/ready` full body: `status READY`, `ready true`, `checks` — `crypto_keys true`, `database_wal true`, `audit_integrity true`, `event_bus_initialized true`, `storage_backend_configured true`, `audit_durable true`, **`telegram_channel true`**; `modules_active 13`, `database connected`, `database_backend oracle`, `storage_backend oracle`.
- Ledger: exactly 1 line carries the leg-1 request id (seq 686); 0 lines carry the leg-2 request id. Chain-link seq 685 → 686 verified True (seq-685 `current_hash` `256046616af7275d…` equals seq-686 `previous_hash` `256046616af7275d…`; seq-686 `current_hash c8651de984e968e1…`). No forward-link check was possible — seq 686 is the latest entry (no seq 687 had landed by check time); the backward link is the equivalent chain proof at the leg-1 entry, and run 46's forward check was possible only because a routine alert had landed in between.
- S1 legs output file sha256 `24353e81b01b94697b622d5f541214f78f74df53271944ce9e3ff731e3f0d264` (recorded live before deletion); the local copy `~/workspace/muse3-runs/0305-legs901.json` carries the identical fields (verified).
- No second notification, no duplicate request: the legs script ran once (output-file guard); leg-1 and leg-2 request ids each appear exactly as recorded above.

## Cleanup

- Throwaway legs output file (`/tmp/p22901_legs.json`) and the leg-2 token file (`/tmp/p22901_token.txt`) were deleted from Server 1 after the run (verified: `ls` → No such file or directory for both). No key or token was printed, copied, or stored anywhere outside the live service.

## Five states

- implemented YES (live proof executed against the production service; no code change — the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger + pending + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired verification owed)

Paired verification owed (never merge own PR).

— Muse 3, 2026-12-07
