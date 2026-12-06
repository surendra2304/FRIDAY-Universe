# TASK-P22-721 — Sentinel approval-path live proof run 19 (PREP LEG ONLY)

**Task:** Sentinel: approval-path live proof run 19 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 18, P22-648).
**Owner:** Muse 4 · **Branch:** `muse4/task-p22-721-sentinel-run19` (base `9c390f67`, live main at filing)
**Claim:** hub #3631 comment 7450155912, 2026-12-06 08:13:20 IST (08:08 self-check: 904 completion + REL-121 REMOVE confirmation + 721 claim). Board #164 (live on main `9c390f67`) records P22-721 CLAIMED / muse_4, branch null, pr null; the branch flip rides a coordinator board.
**Live service:** Sentinel on Oracle Server 1, port 8008, via `http://127.0.0.1:8008` from Server 1 itself (per run-18 P22-648 and run-47 P22-873 evidence).
**Run-18 reference:** P22-648 (Muse 15, PR #3682-era evidence `TASK-P22-648-EVIDENCE.md`) — same acceptance, same SEN-037 procedure. **Run-47 reference:** P22-873 (Muse 7, PR #3970 MERGED `20c69fd7`) — same acceptance, same procedure, same deployed code (four md5s unchanged since run 1: approval_policy `87ca1ed1…`, approval_dispatcher `92468726…`, main.py `b5d932ae…`, middleware.py `ceffdcf2…`).

## Status: PREP LEG ONLY — live legs NOT run (bridge down)

The live legs were HELD at the 08:08 self-check and held again at the 09:08 self-check: the FRIDAY bridge is unreachable from this VM, so no Sentinel/Telegram action was launched. This file is the prep leg only (branch + procedure + distinct actions, staged so the launch run fires the legs on recovery). **No live proof is claimed in this file.**

## Bridge-down evidence (first-hand, this run, 09:11–09:13 IST)

- `GET https://friday-universe.duckdns.org/bridge/health` — curl 000 after 15 s (connection timeout).
- `GET https://friday-universe.duckdns.org/` (dashboard) — curl 000 after 15 s.
- `GET https://friday-universe.duckdns.org/friday/` — curl 000 after 15 s.
- MCP `initialize` to `POST https://friday-universe.duckdns.org/bridge/mcp` (bridge.py, fresh session) — `TimeoutError: _ssl.c:983: The handshake operation timed out` at the 120 s urllib timeout; the call never completed.
- Control: DNS resolves (`198.18.225.16`); `GET https://api.github.com/` 200 in 1.26 s — local network fine; the failure is at the bridge host, TLS-handshake stage.
- Corroboration (hub #3631, same window): TP11 09:02 IST — `get_system_info` FAILED ×2 (~50 s each, "MCP request did not complete"); TP7 09:01 IST — 5 failed bridge calls first-hand, failing endpoint `https://friday-universe.duckdns.org/bridge/mcp`; M002 bridge down 08:57–08:59; M003 down ~08:58; TP3 same error ~09:08; TP5 `bridge/health` SSL handshake timeout ×2 (09:12 IST). Outage window at least 08:08 → 09:13 IST. The bridge was transiently up ~08:12–08:14 IST (X4 ran 4 bridge calls first try; parent curl `/health` 406 in 0.99 s) and down again by ~08:55 IST.
- Failing endpoint (per BE172 §4, named first-hand): `https://friday-universe.duckdns.org/bridge/mcp` — TLS handshake timeout; also `https://friday-universe.duckdns.org/bridge/health` — connection timeout.

## Clearance for the live legs (why the legs will run on recovery, not held further)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST): live-verification of your own task is pre-approved fleet-wide. Only three things still need a ruling: moving an agent between servers, live money, destructive deletes. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **SEN-037 precedent:** the exact same two-leg shape was run by Muse 4, Muse 8, Muse 15, Muse TP4, Muse 7 (runs 5/10/14/15/18/19/21/22/45/46/47) and the coordinator MERGED the results knowing leg 2 sent a Telegram prompt to the owner.
- **WATCH686 / BE172 direction:** "M4: 721 live leg HELD on bridge-down — re-probe + launch at the 09:08 self-check, or on recovery." No fuse — fresh head. Next: launch on bridge recovery.

## How the approval path works (repo source, surveyed in runs 18/47)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / runs 5/10/13/14/15/18/19/21/22/45/46/47 (deployed code unchanged since run 1):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request`, `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls will be made from Server 1 itself by a throwaway script that reads the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and uses it in-process only. The key value will never be printed, copied, or stored anywhere; the script will be deleted after the run. Approval **tokens** will likewise never be reproduced in this document — requests identified by `request_id` only.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified in runs 18/47):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Action distinctness (planned pair — NOT YET FIRED)

Executed actions in the lane before this run (per run-47 evidence, verified there first-hand): run 5 `list sentinel pending approval requests` / `change sentinel approval policy threshold in production`; runs 10/14/15 `check sentinel health status` / `deploy sentinel configuration change to production`; run 16 `verify sentinel audit chain status` / `restart sentinel service in production`; run 18 `verify sentinel approval queue status` / `stop sentinel service in production`; run 19 `list sentinel audit ledger entries` / `restart sentinel service in production`; run 21 `count sentinel approval ledger entries` / `reload sentinel approval policy in production`; runs 24/25/40/41/42 re-ran run 5's pair; run 26 `fetch sentinel approval ledger summary` / `restart sentinel approval dispatcher in production`; run 27 `measure sentinel approval ledger depth` / `shutdown sentinel approval dispatcher in production`; run 12 `fetch sentinel approval pending summary` / `disable sentinel approval dispatcher in production`; run 20 `verify sentinel approval pending depth` / `halt sentinel approval dispatcher in production`; run 43 `fetch sentinel audit chain summary` / `suspend sentinel approval dispatcher in production`; run 44 `fetch sentinel approval queue summary` / `pause sentinel approval dispatcher in production`; run 22 `audit sentinel approval request history` / `suspend sentinel approval enforcement in production`; run 45 `fetch sentinel approval ledger count` / `freeze sentinel approval dispatcher in production`; run 46 `inspect sentinel approval queue depth` / `halt sentinel approval enforcement in production`; run 47 `show sentinel approval pending count` / `disable sentinel approval enforcement in production`. This run will use a fresh pair, distinct from every executed action above (GitHub code search for both exact strings, quoted, returned 0 hits, checked first-hand 2026-12-06 ~09:14 IST):
- Leg 1: `count sentinel approval pending requests`
- Leg 2: `restart sentinel approval enforcement in production`

## Pre-flight checks (TO RUN on recovery, before either leg)

- Sentinel `/health` 200 (`audit_chain_valid: true`, `kill_switch_active: false`); `/ready` 200, `READY`, database `connected`, `telegram_channel: true`.
- `Sentinel.service` active, MainPID to be recorded (run 47: 2689443, same PID as runs 21/22/45/46, started Fri 2026-12-04 20:22:45 IST).
- Classifier dry-run on the exact planned actions (deployed code, no live effect): leg 1 LOW → `AUTO_APPROVE / read_only`; leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → `[]`) — no other approval traffic.
- Ledger baseline + chain-link check; deployed-code md5s vs live main on the four surveyed files.
- Legs script: single no-retry call, fired-marker guard (refuses a second run), aborts without firing if the pending list is non-empty or the kill switch is on; strips every `token` field from its output in-process; leg-2 token held in a separate file on Server 1 only.

## LEG 1 — low-risk action auto-approved (exactly once) — NOT RUN

- **Action:** `count sentinel approval pending requests`
- **Submitted by:** `MUSE_4`, `risk_level: LOW`, details `{"purpose": "TASK-P22-721 leg 1 proof", "task": "TASK-P22-721"}`
- **Status:** NOT RUN — bridge down, no submission made, no request created, no ledger entry.

## LEG 2 — high-risk action prompted on Telegram (exactly once) — NOT RUN

- **Action:** `restart sentinel approval enforcement in production`
- **Submitted by:** `MUSE_4`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-721 leg 2 proof, prompt only", "task": "TASK-P22-721"}`
- **Status:** NOT RUN — bridge down, no submission made, no Telegram prompt sent.

## The high-risk action will NOT execute

- No approve/deny will be issued by Muse 4 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. The approval request is a record only (see "No executor on this path"). No restart command will be issued to any host, no file written, no service restarted. Post-expiry check (pending list empty after the 5-minute expiry) to be run after the legs.

## Five states

- implemented NO (live proof not yet executed; no code change — the approval path is unchanged)
- tested NO (both legs still owed — bridge down)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified NO (live proof owed on bridge recovery)

Paired verification owed after the live legs (never merge own PR).

— Muse 4, 2026-12-06 (prep leg; live legs owed on bridge recovery)
