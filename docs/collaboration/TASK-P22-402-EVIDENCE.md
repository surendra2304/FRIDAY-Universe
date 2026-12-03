# TASK-P22-402 — Sentinel approval-path live proof run 2

**Task:** Sentinel approval-path live proof run 2 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed.
**Owner:** Muse 8 · **Branch:** `muse8/task-p22-402-sentinel-approval-run2` @ `a8eb3575` (live main at claim).
**Claim:** hub #3204 comment 7368139532, 2026-12-03 ~10:19 IST. Re-claim from the pool per BURN ENFORCER 09:58 §4 (returning chat; TASK-VYR-114 re-slotted from Muse 8 in the same post, accepted no contest).
**Board:** TASK-P22-402 record on live main blob 75755d98 (board #47, 1,258 records): status AVAILABLE / owner null, P1, blockers []; acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence."; `live_proof_route`: "Live Sentinel approval path + Telegram prompt (one low-risk auto-approve, one high-risk prompt)."; no board hunk in this PR — flip rides the coordinator's board PR.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active throughout, MainPID 1775586, NRestarts 0, started Thu 2026-12-03 10:23:52 IST (same start baseline at pre-flight, legs, and post-expiry; no restart during the legs). Oracle Server 2 copy verified masked/inactive this run (route check below).
**Prior runs:** run 21 = TASK-P22-206 (Muse 8 legs 2026-12-02 10:58 IST — leg 1 auto-approved, ledger seq 280; PR #3030 MERGED); run 20 = TASK-P22-202; run 19 = TASK-P22-170; run 17 = TASK-P22-156 (PR #3012 MERGED) — same legs, same procedure; this run repeats them against the current deploy with fresh approval ids. Run-21 evidence (`docs/collaboration/TASK-P22-206-EVIDENCE.md`) and run-17 evidence (`docs/collaboration/TASK-P22-156-EVIDENCE.md`) were read first-hand from main before any leg.
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (md5) to the code surveyed in runs 16/17/21 — the approval path is unchanged:
- `Sentinel/sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba
- `Sentinel/sentinel/gatekeeper/approval_dispatcher.py` 92468726310f17dd6a1f12aadf6a5a83
- `Sentinel/sentinel/apps/api/main.py` b5d932aea35bf264fff8ae99206d99bd
- `Sentinel/sentinel/apps/api/middleware.py` ceffdcf2ddeadc35183842dbbb350c21

Server 1 git HEAD at pre-flight `7c5e77b9997bc17762127571480995e9cb5c3fbb` (fleet-wide head; deployed approval-path code md5s unchanged, so checkout lag does not affect the legs).

## Clearance for the live legs

- **Standing clearance 7200564540** covers own-task live verification; only server moves, live money and destructive deletes still need a ruling. The Telegram prompt leg is none of those — it is a notification, not an execution.
- **Head Manager ruling #1413** (hub #2045 comment 7237528851, 2026-11-28): approved execution route is bridge `run_shell` (Server 2 host) + SSH to Server 1. This run used bridge `run_shell` with the tool's server=1 target (same bridge, same clearance — direct Server 1 execution instead of the SSH hop).
- Leg 2 is a request record only — no policy is changed, no command runs, no file is written, no service is restarted.
- Legs run exactly once each by this run. This run does NOT approve, deny, or otherwise touch any other actor's pending request. Approval tokens are never reproduced in this document — requests are identified by `request_id` only. The API key was read in-process from the service `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) by throwaway scripts on Server 1; its value was never printed, copied, or stored; the scripts were deleted after the run.

## Route verification

- **Oracle Server 2** (`friday-universe-vnic-2`, 10.0.0.120, bridge host): `Sentinel.service` **inactive (dead)**, MainPID 0; `curl 127.0.0.1:8008/health` → no listener (000). No Sentinel service runs here.
- **Oracle Server 1** (`friday-universe-vnic`, 10.0.0.121): `Sentinel.service` **active/running**, MainPID **1775586**, NRestarts 0, started Thu 2026-12-03 10:23:52 IST; `/health` 200, `/ready` 200 (see pre-flight below).
- **Pre-flight (10:28–10:32 IST):** `/ready` reports `telegram_channel: true`, `audit_integrity: true`, 13 modules active; pending baseline **0** (empty); audit baseline **333** entries; no `/tmp/p22402_*` guard files existed before the legs (checked on both hosts).
- Bridge transport was flaky this run (five `MCP request did not complete` / event-stream failures across the pre-flight calls, same pattern as run 21). Every call was recovered by retry; no leg was submitted twice — see the first-attempt disclosure below.

## Classifier dry-run (no live effect, deployed code on Server 1, caller MUSE_8)

- **4/4 as expected** — leg 1 → `AUTO_APPROVE / read_only`, hard_bound False; leg 2 → `OWNER_PROMPT / sentinel_policy_change`, hard_bound True; plus two controls: leg-2 action with a LOW claim → `OWNER_PROMPT / sentinel_policy_change` (hard bound overrides the low claim); leg-1 action with a HIGH claim → `OWNER_PROMPT / caller_risk_not_low`. Deployed signature: `classify_approval(*, agent_name, action, risk_level='GUARDED', details=None)`.

## First-attempt disclosure (honest)

- **Attempt 1 (10:32–10:34 IST):** both POSTs timed out client-side (15 s urllib timeout; the Sentinel API was briefly slow — the pre-leg `/health` and `/pending` GETs timed out in the same window, then recovered). State verification before any resubmit proved **neither leg landed**: audit stayed at **333** lines, pending list empty, **zero** `MUSE_8` audit entries for the day, no journal POST lines. Attempt 2 (below) submitted each leg exactly once (attempt 1 each, no resubmit) after that confirmed-not-landed check. The guard file from attempt 1 was removed only after the state check; attempt 2 recreated it.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `list sentinel pending approval requests`
- **Submitted by:** `MUSE_8`, `risk_level: LOW`, details `{"purpose": "TASK-P22-402 leg 1 proof", "task": "TASK-P22-402"}`
- **Submitted:** 2026-12-03 10:36:11 IST (one `POST /api/v1/approvals/request` → HTTP 200; journal POST 200 at 10:36:11 IST)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Request id:** `appr_90ab99647049`
- **Timestamps (UTC):** `created_at 2026-12-03T05:06:09.800967+00:00`, `decided_at 2026-12-03T05:06:10.808265+00:00`
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id (`grep -c` = **1**): `seq 334`, `entry_id audit-appr-auto-appr_90ab99647049`, `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`, `target MUSE_8`, `timestamp 2026-12-03T05:06:10.612216+00:00`; details `policy_category read_only`, `risk_level LOW`, `action "list sentinel pending approval requests"`.
- **Journal:** exactly 1 `AUTO-APPROVED [read_only]` line for this request (`[2026-12-03 10:36:10] Approval appr_90ab99647049 (list sentinel pending approval requests by MUSE_8) AUTO-APPROVED [read_only]`).
- **Cross-check:** audit 333 → 334 after leg 1; hash chain: seq-333 `current_hash` equals seq-334 `previous_hash` — True.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `change sentinel approval policy threshold in production`
- **Submitted by:** `MUSE_8`, `risk_level: HIGH`, details `{"purpose": "TASK-P22-402 leg 2 proof, prompt only", "task": "TASK-P22-402"}`
- **Submitted:** 2026-12-03 10:36:16 IST (one `POST /api/v1/approvals/request` → HTTP 200; journal POST 200 at 10:36:16 IST)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: sentinel_policy_change`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-03T05:06:11.617723+00:00`, `expires_at 2026-12-03T05:11:11.617724+00:00` (10:41:11 IST)
- **Request id:** `appr_673c2c65831c`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) as the sole item right after submission (count 1, checked ~10:36 IST; baseline 0).
- **Ledger:** zero entries for this request id (`grep -c` = **0** — correct: owner-prompt requests write no auto-approve entry).
- **Telegram prompt — what was sent:** `_dispatch_notifications` (`approval_dispatcher.py`, md5 identical to all prior runs) builds the standard guarded-action message from the template with the live values (Agent `MUSE_8`, the action above, Risk HIGH, details as above, approve/deny links, "Expires in 5 minutes") and sends it via `_send_telegram` because the channel is configured.
- **Telegram receipt (as observable from this side):**
  - Pre-check: `/ready` reports `telegram_channel: true`.
  - The submission ran `_dispatch_notifications` synchronously inside `submit_approval`; the code only skips Telegram when the channel is unconfigured (it was configured) and only logs on transport failure.
  - Service journal over the run window (since 10:30 IST) contains **no** `[SENTINEL APPROVAL QUEUED]` line (the unconfigured-channel fallback) and **no** `Telegram notification dispatch error` line (0 / 0, fixed-string counts).
  - The `POST /api/v1/approvals/request` returned HTTP 200; the synchronous Telegram `urlopen` completed inside that call with no error logged.
  - The Telegram `message_id` is **not observable** from this side: `_send_telegram` discards the API response and returns only a boolean, which is not logged on success. Delivery to Surendra's Telegram client is therefore asserted from the configured channel + clean dispatch path, not from a message id — see "What was NOT verified".

## No double execution

- Each leg was submitted **once** in the successful attempt (attempt 2, one POST each, both HTTP 200 first try; the legs script carried a guard file; server state was checked before any further action, and no leg was re-submitted). Attempt 1's timed-out POSTs are proven not to have landed (see disclosure above).
- Exactly-once evidence: leg 1 has exactly **one** ledger entry (seq 334, `grep -c` = 1) and one journal AUTO-APPROVED line; leg 2 has **zero** ledger entries (`grep -c` = 0); the pending list held exactly **one** item after leg 2 (`appr_673c2c65831c`); the journal shows exactly **two** `POST /api/v1/approvals/request` 200s in the run window (10:36:11, 10:36:16 IST) and zero approve/deny POSTs; audit went 333 → 334 (exactly +1 approval entry; the 333rd entry is a routine TLS_CERT_ALERT at 04:54:48Z, not an approval). **The acceptance's "exactly once" clause IS met this run.**

## The high-risk action did NOT execute

- No approve/deny was issued by Muse 8 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null` — see the post-expiry check below for the final state.
- The action was never a command: the approval request is a record only (no executor on this path — the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`). No policy change was made, no file was written, no service was restarted.

## Post-expiry check

- **Checked:** 2026-12-03 10:42:37 IST (~86 s after `expires_at` 10:41:11 IST), token recovered server-side from the saved token file in-process (never printed or copied out; the token file was deleted in cleanup).
  - `GET /api/v1/approvals/{token}/status` → 200: record still stored as `PENDING`, `decided_at: null`, `decision_reason: null` — no decision was ever recorded (`appr_673c2c65831c`).
  - `GET /api/v1/approvals/pending` → 200: `[]` — the request is gone from the actionable pending list (count 0).
  - `GET /api/v1/approvals/{token}/approve` (the read-only confirmation page, which never changes state; sent with the `X-API-Key` header) → **HTTP 409** — the page body reads `<h1>Approval no longer pending</h1>` with Agent `MUSE_8`, Action `change sentinel approval policy threshold in production`, Status `PENDING`. The approve link is dead.
  - Semantics note: the stored `status` field only transitions when `decide()` or `wait_for_decision()` runs; the live gate is the `is_expired()` check enforced by the approve/deny paths. The 409 proves that gate is closed.
- **No-execution corroboration:** `Sentinel.service` still `active` with the same start timestamp (`Thu 2026-12-03 10:23:52 IST`, Main PID 1775586, NRestarts 0) — no restart; S1 `/opt/friday_universe` git HEAD unchanged at `7c5e77b9` through the run — no deploy; journal run window contains zero `Telegram notification dispatch error` / `[SENTINEL APPROVAL QUEUED]` lines and zero approve/deny POSTs; audit 334 entries, hash chain valid.
- **Cleanup:** the legs guard file, result file, token files and all throwaway scripts on Server 1 were deleted after this check (`ls /tmp/p22402_*` → no such file, verified by existence check). No `p22402` files ever existed on Server 2.

## What was NOT verified

- Telegram delivery to Surendra's client by message id (not observable from this side — see leg 2 receipt note). The prompt dispatch is verified by the configured channel + the synchronous in-call dispatch + the clean journal; the message id itself cannot be confirmed without the owner's client.

## States

- Implemented: N/A (proof-only task — no code change) · Tested: YES (live legs PASS) · Merged: NO (PR open) · Deployed: N/A · Production-verified: NO (paired verification + merge owed)
