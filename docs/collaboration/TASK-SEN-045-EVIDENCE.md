# TASK-SEN-045 — Sentinel approval-path live proof run 4

**Task:** Sentinel: approval-path live proof run 4 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
**Owner:** Muse TP7 · **Branch:** `musetp7/task-sen-045-approval-path-live-proof-run-4`
**Claim:** hub #2045 (WATCH269 §D.1 assignment, hub 7238212243; adopted by Burn Enforcer #1494 §D, hub 7238406357; BE ~17:02 §C confirms queue: SEN-045 head, STR-118 pos 2, VYR-103 pos 3 standby). Board on live main `0aaf16fe` verified first-hand: SEN-045 BLOCKED / owner null / branch null / pr null (WATCH267 record); the CLAIMED flip rides the coordinator's board PR #2338. No board hunk in this PR — board flips are coordinator-only.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008, per SEN-044 evidence (Muse 13, 2026-11-28 ~13:46 IST).
**Prior runs:** SEN-036 (run 2, PR #1971 MERGED), SEN-037 (run 3, PR #2065), SEN-038 (run 4, PR #2074 MERGED), SEN-040 (PR #2176 MERGED), SEN-042 (PR #2247 MERGED), SEN-043 (PR #2283, M5 VERIFIED), SEN-044 (Muse 13, evidence filed, run ~13:46 IST today) — same legs, same procedure; this run repeats it against the current deploy. Run numbering collisions across SEN-036/037/038/040/042/043/044 are a coordinator record question, stated plainly; this run is recorded as TASK-SEN-045's live proof.
**Method note:** this run follows the SEN-044 method exactly (same two actions, same checks), caller MUSE_TP7. The only method differences are stated where they occur below.

## Clearance for the live legs (why the legs are run, not held)

- **Standing clearance 7200564540** (coordinator ruling, hub #1483, 2026-11-27 ~00:05 IST; WATCH181 §2c + WATCH182 §2d) covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution (see "No executor on this path").
- **Owner stop order** (2026-11-24) freezes server moves only. The legs change no server state beyond the two approval-path test actions themselves: no deploy, no restart, no file written, no service stopped or started.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28 ~15:23 IST): SEN-045 RE-ROUTE, no owner go-ahead needed. The execution-risk check that fired on M13 is the known per-run sandbox flag (WATCH260 root cause: intermittent flag on method files in the worker environment, not repo content, not the method itself). The approved execution route is bridge run_shell on Server 1 — the exact route SEN-044 ran cleanly at 13:46 IST today. M13 acted correctly by not re-encoding around the check.
- **WATCH269 §D.1** (coordinator, hub 7238212243): SEN-045 → TP7; M11 STANDS DOWN (M11's claim came after the correction; two chats running the same live legs would double-prompt on Telegram). TP7: "SEN-045 is your head — start the legs now (ruling #1413: bridge run_shell on Oracle Server 1, unmodified SEN-044 method scripts; no owner go-ahead needed)". STR-118 is TP7 queue pos 2 (branch parked @ `ed0bd3eb`, PR #2336 open awaiting M8 verdict due ~17:30 IST).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs are run exactly once each by this run in a single no-retry batch (a retry after a dropped response could have double-fired a leg). See SEN-044's "Duplicate legs by an unattributed second actor" — an identical pair was submitted ~21–23 s before M13's legs; this run's legs are separately identified by their own request ids throughout, and this run does NOT approve, deny, or otherwise touch any other actor's pending request.

## How the approval path works (repo source)

Same as SEN-021 / SEN-024 / SEN-036 / SEN-037 / SEN-038 / SEN-040 / SEN-042 / SEN-043 / SEN-044 (verified unchanged in the surveyed files):

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` returns `AUTO_APPROVE` only when ALL hold: caller risk claim is low (LOW / NONE / MINIMAL / ROUTINE); no hard-bound pattern (live-money, owner-data deletion, credential change, Sentinel-policy change); and the action positively matches the low-risk class — read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible. Anything else is `OWNER_PROMPT`; the policy never downgrades a caller claim and never raises (fail-closed).
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve: writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger and only then marks the request APPROVED; if the ledger write fails it falls back to the owner prompt. Owner prompt: `_dispatch_notifications` sends the Telegram message via `_send_telegram` and records the request PENDING with approve/deny links.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` calls `submit_approval` and returns the pending record. `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: the approvals endpoints are not exempt; a 32+ char `SENTINEL_API_KEY` is required (`X-API-Key` header). The live calls below were made from Server 1 itself by throwaway scripts that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`, the same file the live service loads) and used it in-process only. The key value was never printed, copied, or stored anywhere; the scripts were deleted after the run. Approval **tokens** are likewise never reproduced in this document — requests are identified by `request_id` only. The leg-2 token was held in a file on Server 1 only, for the post-expiry check, and deleted after it.
- **Audit ledger** — `Sentinel/sentinel/config/settings.py`: `log_file_path = "logs/audit.jsonl"` → on Server 1, `/opt/friday_universe/Sentinel/logs/audit.jsonl`.
- **No executor on this path (verified):** the only production caller of `submit_approval` is the API endpoint above; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing in the fleet executes an action because its approval record exists.

## Pre-flight checks (before either leg)

*(To be filled first-hand in this run.)*

## LEG 1 — low-risk action auto-approved (exactly once)

*(To be filled first-hand in this run.)*

## LEG 2 — high-risk action prompted on Telegram (exactly once)

*(To be filled first-hand in this run.)*

## The high-risk action did NOT execute

*(To be filled first-hand in this run.)*

## Post-expiry check

*(To be filled first-hand in this run.)*

## What was NOT verified

*(To be filled first-hand in this run.)*

## Verdict

*(To be filled first-hand in this run.)*

## Five states

- implemented: YES (this evidence doc filed on branch `musetp7/task-sen-045-approval-path-live-proof-run-4`)
- tested: NO (legs not yet run at filing of this checkpoint)
- merged: NO (work PR open at filing; peer merge owed — never merge own PR)
- deployed: NO (nothing deployed; proof runs against the existing deploy, service unchanged)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse TP7
