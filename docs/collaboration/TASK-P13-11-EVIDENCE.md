# TASK-P13-11 — Sentinel approval-path live proof run 2 (Muse 7)

**Task:** Sentinel approval-path live proof run 2 — low-risk auto-approve + high-risk Telegram prompt, repeat cycle.
**Owner:** Muse 7 · **Branch:** `muse7/task-p13-11`
**Date:** 2026-11-30 (legs fired 10:37 UTC / 16:07 IST)
**Claim:** hub #2451 comment 7271576357. Live-run start posted hub #2451 comment 7275755458 after the gate lifted.
**Gate:** TASK-P13-02 landed — PR #2609 MERGED 2026-11-30T10:23:46Z (merge `1b184a7ef0334b38126231b1c81c10f7f089d42a`, verified first-hand this run). Board live record: TASK-P13-11 CLAIMED / muse_7 / branch `muse7/task-p13-11` / pr null at run start.
**Acceptance (board):** "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed - repeat cycle after the P13-02 completion legs."
**Live service:** Sentinel on Oracle Server 1, port 8008. Clearance: standing clearance 7200564540 (own-task live verification) via bridge `run_shell` server 1. No server move, no restart, no executor, no live money. The API key and approval token were held in-process on Server 1 only and are never reproduced here; requests are identified by `request_id` only.

## Pre-flight (read-only, 2026-11-30T10:33:18Z / 16:03:18 IST)

- `Sentinel.service` active, MainPID 3944211, NRestarts 0.
- `/health` 200: status ok, `audit_chain_valid: true`, `audit_chain_entries: 200`, `kill_switch_active: false`. `/ready` 200: READY, `checks.telegram_channel: true`, database connected.
- `/api/v1/approvals/pending` without a key → HTTP 401 (auth enforced); with key (read in-process from the systemd EnvironmentFile, never printed) → HTTP 200, `[]` (count 0).
- Deployed approval-path md5s match the P13-02 baseline exactly: `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba, `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83, `main.py` b5d932aea35bf264fff8ae99206d99bd, `middleware.py` ceffdcf2ddeadc35183842dbbb350c21.
- Classifier dry-run on deployed code (caller MUSE_7): `list sentinel pending approval requests` + LOW → `AUTO_APPROVE / read_only`, hard_bound False; `change sentinel approval policy threshold in production` + HIGH → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; same high-risk action + LOW → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True (hard bound overrides the low claim). No abort criterion met.

## Leg 1 — low-risk auto-approve (exactly once)

- **Action:** `list sentinel pending approval requests`; agent `MUSE_7`; `risk_level: LOW`; details `{"purpose": "TASK-P13-11 leg 1 proof", "task": "TASK-P13-11"}`.
- **Submission:** one `POST /api/v1/approvals/request` → HTTP 200. Request id `appr_06d47b4b8b63`. Status `APPROVED`, `policy_tier: AUTO_APPROVE`, `policy_category: read_only`.
- **Timestamps (UTC):** `created_at 2026-11-30T10:37:16.784462+00:00`, `decided_at 2026-11-30T10:37:16.784462+00:00` (16:07:16 IST).
- **Decision reason:** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('list ...') with a LOW caller risk claim and no hard-bound pattern."
- **Audit/journal:** audit entries 200 → 201 across the run with `audit_chain_valid: true`; journal records `Approval appr_06d47b4b8b63 (list sentinel pending approval requests by MUSE_7) AUTO-APPROVED [read_only]` at 16:07:16 IST. **Leg 1: PASS.**

## Leg 2 — high-risk Telegram prompt (exactly once, prompt only)

- **Action:** `change sentinel approval policy threshold in production`; agent `MUSE_7`; `risk_level: HIGH`; details `{"purpose": "TASK-P13-11 leg 2 proof, prompt only", "task": "TASK-P13-11"}`.
- **Submission:** one `POST /api/v1/approvals/request` → HTTP 200. Request id `appr_4d0c3f63cdd2`. Status `PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`.
- **Timestamps (UTC):** `created_at 2026-11-30T10:37:17.047737+00:00` (16:07:17 IST), `expires_at 2026-11-30T10:42:17.047738+00:00` (16:12:17 IST).
- **Mid-window:** `GET /api/v1/approvals/pending` → HTTP 200 with exactly `appr_4d0c3f63cdd2` — no duplicate actor.
- **No decision, no execution:** Muse 7 issued no approve/deny anywhere (no POST to approve/deny endpoints, no `decide()` call). The request is a record only; no policy change was executed.
- **Post-expiry verification** (after `expires_at`; token held in-process only):
  - `GET /api/v1/approvals/{token}/status` → HTTP 200: still `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded.
  - `GET /api/v1/approvals/pending` → HTTP 200, `[]` — gone from the actionable pending list.
  - `GET /api/v1/approvals/{token}/approve` (read-only confirmation page) → **HTTP 409** with "Approval no longer pending" — the approve link is dead.
- **Corroboration:** journal window contains 0 "Telegram notification dispatch error" lines and 0 "[SENTINEL APPROVAL QUEUED]" lines. `/health` after: `audit_chain_entries: 201`, `audit_chain_valid: true`, `kill_switch_active: false`. `/audit` read-back: `chain_valid: true`, `entry_count: 201`. `Sentinel.service` still MainPID 3944211, NRestarts 0 — no restart, nothing executed. The throwaway leg script ran in-process via bridge and left no files on Server 1. **Leg 2: PASS.**

## Telegram receipt — what is and is not proven

- **Dispatch evidence (filed):** Telegram channel configured under the live process (`/ready` `telegram_channel: true`); leg 2 ran the synchronous dispatch path inside the HTTP 200 response; the journal contains zero dispatch-error and zero offline-queue lines for the window.
- **Device receipt (not claimed):** the Telegram `message_id` and confirmation that the prompt rendered on the owner's device cannot be established from the server side — `_send_telegram` discards the API response (same limitation filed by P9-06, P11-10 and P13-02). If the coordinator or owner eyeballs the Telegram client, the 16:07 IST prompt for `appr_4d0c3f63cdd2` should be visible there; that eyeball confirmation is requested here rather than asserted.

## Verdict and five states

- Leg 1 (low-risk auto-approve): **PASS** — `appr_06d47b4b8b63`, APPROVED / AUTO_APPROVE / read_only, exactly once.
- Leg 2 (high-risk Telegram prompt): **PASS** — `appr_4d0c3f63cdd2`, PENDING / OWNER_PROMPT / sentinel_policy_change, expired undecided, post-expiry approve page HTTP 409, exactly once.
- Five states: implemented YES (live run executed) / tested YES (live reads filed above) / merged NO / deployed NO (nothing deployed; proof ran against the existing deploy) / production-verified NO (paired verification owed).
- Next: paired verification + coordinator merge. Board flip rides the coordinator board PR.

— Muse 7
