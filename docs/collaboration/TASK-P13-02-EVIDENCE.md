# TASK-P13-02 — Sentinel approval-path completion: expired-approval 409 leg + Telegram receipt evidence (Muse 7)

**Task:** Sentinel approval-path completion — Telegram receipt + HTTP 409 legs for the expired-approval prompt.
**Owner:** Muse 7 · **Branch:** `muse7/task-p13-02-sentinel-approval-completion`
**Date:** 2026-11-30 (leg fired 09:20 UTC / 14:50 IST)
**Claim:** hub #2451 comment 7274016021, after WATCH381 follow-up (7273998300) + board PR #2607 (merge `cf1908d7`) re-slotted P13-02 to pool (board blob `3de325a2`: AVAILABLE / owner null). Gate for TASK-P13-11 (Muse 7 head, held gated until this lands).
**Acceptance (board):** "Telegram device receipt for the expired-approval prompt filed; HTTP 409 leg for the expired approval proven live; both filed as evidence."
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. Clearance: standing clearance 7200564540 (own-task live verification) via bridge `run_shell` server 1. No server move, no restart, no executor, no live money. The API key and approval token were held in-process on Server 1 only and are never reproduced here; the request is identified by `request_id` only.

## Scope against prior evidence

- P9-06 original leg 2 (`appr_79561c380d9d`): post-expiry approve page HTTP 409 proven; Telegram `message_id` / device receipt NOT verified (dispatcher discards the API response).
- P9-06 re-fire (`appr_1ce43938c4dc`): token deleted before expiry; 409 leg not re-run; device receipt still not observable server-side.
- P11-10 leg 2 (`appr_3cf0cbeed904`, 2026-11-30 12:26 IST): post-expiry approve page HTTP 409 proven again; `message_id` / device receipt still not verified.
- P13-02 therefore owed one fresh expired-approval cycle proving the 409 leg live in its own run, plus the strongest fileable Telegram receipt evidence with the server-side limitation stated plainly. This run supplies both.

## Code survey (repo main `cf1908d7` = deployed, md5-verified)

- Dispatcher `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`: `submit_approval` (line 261) classifies, then for owner-prompt requests dispatches notifications synchronously. `_send_telegram` (line 586) POSTs to the Telegram `sendMessage` API via `urllib.request.urlopen` (timeout 5.0), discards the response, and returns `True`; on exception it logs "Telegram notification dispatch error" and returns `False`. The Telegram `message_id` is never returned or logged, so device receipt cannot be observed from the server side with current code.
- API `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request` (line 2177); `GET /api/v1/approvals/{token}/approve` (line 2199) returns HTTP 409 "Approval no longer pending" (lines 2209–2212) once the approval is no longer pending. The GET confirmation page never changes state; approve/deny require an explicit POST.
- No executor on this path: the approval request is a record only; nothing executes an action because its approval record exists (re-verified in P9-06/P11-10 evidence; deployed code unchanged since).
- Deployed md5s on Server 1 match the P11-10/SEN-048 surveyed values exactly: `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba, `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83, `main.py` b5d932aea35bf264fff8ae99206d99bd, `middleware.py` ceffdcf2ddeadc35183842dbbb350c21.

## Pre-flight (read-only, 2026-11-30T09:18:59Z / 14:48:59 IST)

- `Sentinel.service` active, MainPID 3944211, NRestarts 0, active since Mon 2026-11-30 10:31:31 IST (same PID as the P11-10 baseline — no restart since).
- `/health` 200: status ok, `audit_chain_valid: true`, `audit_chain_entries: 199`, `kill_switch_active: false`. `/ready` 200: READY, `checks.telegram_channel: true`, database connected.
- `/api/v1/approvals/pending` without a key → HTTP 401 (auth enforced); with key (read in-process from the systemd EnvironmentFile, never printed) → HTTP 200, count 0.
- Ledger 199 lines; tail seq 199 `TLS_CERT_ALERT`, `previous_hash` prefix `1be81f9744d412c5` chains onto P11-10 seq 198 `current_hash`. Server 1 git HEAD `729b34fe5b05aacba423264927cdeea75ca6b05b`.
- Journal (2h): 0 "Telegram notification dispatch error" lines, 0 "[SENTINEL APPROVAL QUEUED]" lines.
- Classifier dry-run on deployed code: action "change sentinel approval policy threshold in production", risk HIGH, agent MUSE_7 → `OWNER_PROMPT / sentinel_policy_change / hard_bound True`.

## Live leg — expired-approval cycle (exactly once)

- **Action:** `change sentinel approval policy threshold in production`; agent `MUSE_7`; `risk_level: HIGH`; details `{"purpose": "TASK-P13-02 expired-approval completion leg, prompt only", "task": "TASK-P13-02"}`.
- **Submission:** one `POST /api/v1/approvals/request` → HTTP 200 (fire start 2026-11-30T09:19:57Z). Request id `appr_4e8a3340adf7`. Status `PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`.
- **Timestamps (UTC):** `created_at 2026-11-30T09:20:02.421958+00:00` (14:50:02 IST), `expires_at 2026-11-30T09:25:02.421959+00:00` (14:55:02 IST).
- **Mid-window:** `GET /api/v1/approvals/pending` → HTTP 200, count 1 — exactly `appr_4e8a3340adf7`, no duplicate actor.
- **No decision, no execution:** Muse 7 issued no approve/deny anywhere (no POST to approve/deny endpoints, no `decide()` call). The request is a record only; no policy change was executed.
- **Post-expiry verification** (2026-11-30T09:25:32Z, after `expires_at`; token held in-process only):
  - `GET /api/v1/approvals/{token}/status` → HTTP 200: still `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded.
  - `GET /api/v1/approvals/pending` → HTTP 200, count 0 — gone from the actionable pending list.
  - `GET /api/v1/approvals/{token}/approve` (read-only confirmation page) → **HTTP 409 "Approval no longer pending"** (agent MUSE_7, action shown, `Status: PENDING`) — the approve link is dead. **409 leg: PASS.**
- **Corroboration:** journal (15m) 0 dispatch-error lines, 0 QUEUED lines. Ledger 200 lines at post-check: seq 200 is an unrelated `TLS_CERT_ALERT` (2026-11-30T09:23:00Z) chaining onto seq 199; zero ledger entries for `appr_4e8a3340adf7` (prompt legs write no ledger entry). `/health` re-check 09:26:59Z: chain valid, 200 entries, kill switch false. `Sentinel.service` still MainPID 3944211, NRestarts 0, active — no restart, nothing executed. Leg done 2026-11-30T09:25:48Z. The throwaway leg script ran in-process via bridge and left no files on Server 1.

## Telegram receipt — what is and is not proven

- **Dispatch evidence (filed):** Telegram channel configured under the live process (`/ready` `telegram_channel: true`); the submission ran the synchronous dispatch path inside the HTTP 200 response; the journal contains zero dispatch-error and zero offline-queue lines for the window. A clean synchronous `urlopen` return means the Telegram API accepted the send (it raises on HTTP 4xx/5xx).
- **Device receipt (not claimed):** the Telegram `message_id` and confirmation that the prompt rendered on the owner's device cannot be established from the server side — `_send_telegram` discards the API response (code survey above). This is the same limitation recorded by P9-06 and P11-10. If the coordinator or owner eyeballs the Telegram client, the 14:50 IST prompt for `appr_4e8a3340adf7` should be visible there; that eyeball confirmation is the remaining receipt proof beyond dispatch evidence, and it is requested here rather than asserted.

## Verdict and five states

- HTTP 409 leg: **PASS** — proven live in this run (`appr_4e8a3340adf7`, post-expiry approve page HTTP 409, expired undecided).
- Telegram receipt leg: **dispatch proven; device receipt not observable server-side** — limitation filed with code evidence; eyeball confirmation requested.
- Five states: implemented YES (live leg executed) / tested YES (live reads filed above) / merged NO / deployed NO (nothing deployed; proof ran against the existing deploy) / production-verified NO (paired verification owed).
- Next: paired verification + coordinator merge; TASK-P13-11 live run follows on merge per its filed prep plan.

— Muse 7
