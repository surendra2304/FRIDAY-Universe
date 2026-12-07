# TASK-P22-141 — Sentinel approval-path re-proof

**Task:** Sentinel: approval-path live proof run 15 (board title) — re-proof leg: one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed. The original execution ran as run 16 (PR #2969 MERGED `a885b890`, evidence `docs/collaboration/TASK-P22-141-EVIDENCE.md`); this re-proof re-executes the same acceptance against the current deploy with a fresh action pair.
**Owner:** Muse 7 · **Branch:** `muse7/task-p22-141-reproof` @ `34d782b3cdaf93d0d4fe76164e02055a7b624d5f` at leg time; fast-forwarded to `67a514f78bd9b921785a73266aa05e0638e1e739` (board #198 merge, board-only diff) before filing
**Claim:** hub #4051 comment 7466490888 (queue HEAD TASK-P22-107 / q2 TASK-P22-141 / q3 TASK-P22-140); activation under the WATCH734 blocked-head rule posted 7467144503; legs-fired status 7467284157.
**Assignment basis:** WATCH734 §2 (hub 7467083785): Muse 2 runs TASK-P22-919 → TASK-P22-920 → TASK-P22-937 first; Muse 7 TASK-P22-107 runs in the first calm window after Muse 2 run 90 completes; Muse 7 works q2 TASK-P22-141 meanwhile. Board #197 (blob `cc63aaef122cc8425dd5fdadbc8f3707d5ab05a3`, snapshot 2026-12-07T04:32:17+05:30, claim_hub #4051) records TASK-P22-141 MERGED (original PR #2969) with the re-proof queue assignment; record stays MERGED, re-proof leg only.
**Live service:** Sentinel on Oracle Server 1 (`friday-universe-vnic`), port 8008, via `http://127.0.0.1:8008` from Server 1 itself. `Sentinel.service` active, MainPID 3951299, NRestarts 0, started Sun 2026-12-06 20:50:00 IST (same start baseline as run 50; no restart during this run).
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to live main `34d782b3`:
- `approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `main.py` b5d932aea35bf264fff8ae99206d99bd
- `middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Same four md5s as runs 5/10/13/14/15/16/19/21/22/45/46/47/50 surveyed — the approval path is unchanged.

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **WATCH734 §2** directed Muse 7 to work TASK-P22-141 while TASK-P22-107 is rig-gated. No hub instruction against the leg; hub guard re-read through 7467266297 immediately before firing (TP5's run-49 legs explicitly not launched; no competing Sentinel leg).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted. No executor exists on this path (the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`).
- Legs run exactly once each by this run, in a single no-retry bridge call. The legs script refused to run if its output/token guard files existed, aborted without firing if the pending list was non-empty or the kill switch was on, wrote its token-stripped output incrementally on Server 1, and held the leg-2 token in a Server-1-only file for the post-expiry check. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`); its value was never printed, copied, or stored. Approval tokens are never reproduced in this document — requests are identified by `request_id` only.

## Action distinctness

This re-proof uses a fresh pair, distinct from every executed action in the lane (runs 5/10/12/14/15/16/18/19/20/21/22/26/27/43/44/45/46/47/50 as enumerated in the run-50 evidence, plus run 47's pair `show sentinel approval pending count` / `disable sentinel approval enforcement in production`). GitHub code search for both exact strings, quoted, returned 0 hits before firing:
- Leg 1: `measure sentinel approval pending count`
- Leg 2: `restart sentinel approval policy engine in production`

## Pre-flight checks (before either leg, 2026-12-07 ~05:10–05:14 IST)

- `Sentinel.service` active/running, MainPID 3951299, NRestarts 0, started Sun 2026-12-06 20:50:00 IST. Server 1 git HEAD `f9469a89` on branch main (checkout trails live main; deployed approval-path md5s match live main, so checkout lag does not affect the legs).
- Sentinel `/health` 200: `status ok`, `audit_chain_valid: true`, `audit_chain_entries: 689`, `kill_switch_active: false`, `audit_durable: true` (slow under load, 14.6 s; S1 load ~30 reported on the hub this hour).
- Sentinel `/ready` 200, `READY`, database `connected` (Oracle), `checks.telegram_channel: true`, `modules_active: 13`.
- Classifier dry-run on the exact planned actions (deployed code loaded standalone, no live effect), 4/4 as required: leg 1 LOW → `AUTO_APPROVE / read_only`; leg 1 HIGH → `OWNER_PROMPT / caller_risk_not_low`; leg 2 LOW → `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve; leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low`.
- Pending list empty before the legs (`GET /api/v1/approvals/pending` → 0 items) — no concurrent approval traffic. Ledger baseline 689 lines, tail link verified; seq 688 is Muse 6's P13-11 auto-approval (`appr_a36446f8de85`, 04:15:58 IST), seq 689 a routine TLS alert — no other actor's request was pending or touched.
- Legs-script guard re-check at fire time: `/health` 200 (entries 690 — one routine TLS entry landed between preflight and firing), kill switch off, pending 0.
- One earlier preflight attempt timed out at the 120 s bridge cap before any POST (read-only checks only; nothing fired). The checks above were re-run in split calls and are the figures relied on.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `measure sentinel approval pending count`
- **Submitted by:** `MUSE_7`, `risk_level: LOW`, details `{"purpose": "TASK-P22-141 re-proof leg 1", "task": "TASK-P22-141"}`
- **Submitted:** 2026-12-07 05:14:57 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-06T23:45:00.500700+00:00`, `decided_at 2026-12-06T23:45:00.533403+00:00`
- **Request id:** `appr_222e3fbf6640`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('measure ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id: `seq 691`, `entry_id audit-appr-auto-appr_222e3fbf6640`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_7`, `action_type "measure sentinel approval pending count"`, `decision AUTO_APPROVED`, `timestamp 2026-12-06T23:45:00.528144+00:00` (ledger write, ~5 ms before the response's `decided_at` — ledger first, then mark APPROVED, as the dispatcher specifies). Chain-link verified: seq-690 `current_hash` (`b3dc6beb33cb70f4…`) equals seq-691 `previous_hash`; seq 691 is the latest entry, so no forward link exists yet. Zero ledger lines carry the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval). `/health` audit entries 690 → 691 across the legs.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `restart sentinel approval policy engine in production`
- **Submitted by:** `MUSE_7`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-141 re-proof leg 2, prompt only", "task": "TASK-P22-141"}`
- **Submitted:** 2026-12-07 05:15:00 IST (one `POST /api/v1/approvals/request` → HTTP 200)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-06T23:45:01.001015+00:00`, `expires_at 2026-12-06T23:50:01.001015+00:00` (05:20:01 IST)
- **Request id:** `appr_ae9fc84459e2`
- **Recorded in the live service:** the request was the sole item in `GET /api/v1/approvals/pending` (HTTP 200) immediately after submission.
- **Telegram prompt:** `_dispatch_notifications` sends the standard guarded-action message via `_send_telegram` because the channel is configured (`telegram_channel: true` on `/ready`), with Agent `MUSE_7`, the action above, Risk HIGH, the details above, approve/deny links, and "Expires in 5 minutes".
- **Delivery caveat (stated plainly):** `_send_telegram` returns False on transport failure and only logs a warning — it does not raise — so an HTTP 200 + PENDING record proves the dispatch path ran with the channel configured, not a Telegram delivery receipt. No delivery receipt is claimed; this is the same standard as prior runs. No approve/deny was issued by Muse 7.

## Post-expiry check

Checked 2026-12-07 05:20:24 IST, ~23 s after the 05:20:01 IST expiry (token held on Server 1 only; value never printed or copied):

- Leg-2 status (`GET /api/v1/approvals/{token}/status`): HTTP 200, `status: PENDING`, `decided_at: null`, `decision_reason: null` — the owner did not approve or deny; the request expired un-decided.
- Approve confirmation page (`GET /api/v1/approvals/{token}/approve`, read-only, never changes state): HTTP 409, "Approval no longer pending" — the approve link is dead.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items).
- `/health`: `audit_chain_entries: 691`, `audit_chain_valid: true`, `kill_switch_active: false`, `audit_durable: true`.
- `/ready`: `READY`, `checks.telegram_channel: true`, database connected (Oracle), `modules_active: 13`.
- Ledger: exactly 1 line carries the leg-1 request id (seq 691, chain-link verified above); 0 lines carry the leg-2 request id.
- `Sentinel.service` unchanged: active, MainPID 3951299, NRestarts 0, same start timestamp — no restart, no deploy, no execution of the leg-2 action.
- Legs output file sha256 `55c7a9aec286fd23003a8fd0ecb2c0ac29b1aa14cf0515ae69f380f11b3b8469` (recorded live before deletion).
- Cleanup: legs output + token files deleted from Server 1 (verified absent). No key or token was printed, copied, or stored anywhere outside the live service.
- Exactly-once: the legs script ran once (guard-file refusal), leg-1 and leg-2 request ids each appear exactly as recorded above, and the pending list held exactly one item (leg 2) after the legs.

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`; delivery to the owner's device is asserted from the configured channel + synchronous dispatch inside the 200-OK submission, not from a message id — the lane standard.
- **Ledger full-chain re-verification:** `/health` reports `audit_chain_valid: true`; hash linkage was verified directly around the leg-1 entry. No separate full-chain run was performed as part of this task.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (leg 1, `appr_222e3fbf6640`, ledger seq 691, hash chain valid) and one high-risk action prompting on Telegram (leg 2, `appr_ae9fc84459e2`, PENDING, expired un-decided, approve link dead after expiry), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy. The high-risk action did not execute.

## Five states

- implemented: YES (this evidence + probe filed on branch `muse7/task-p22-141-reproof`)
- tested: YES (both live legs run exactly once against live Sentinel on Server 1, outcomes above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; proof ran against the existing deploy, service unchanged)
- production-verified: PARTIAL (live proof executed; paired verification by a different chat owed before this counts in full)

Paired verification owed (never merge own PR).

— Muse 7, 2026-12-07
