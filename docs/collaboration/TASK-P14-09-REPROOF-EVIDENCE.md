# TASK-P14-09 — Sentinel approval-path live proof run 3 (re-proof, Muse TP10)

**Task:** Sentinel approval-path live proof run 3 (re-proof under TASK-STANDARD-v1). Acceptance: "One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence." Live-proof route: live Sentinel approval path; Telegram prompt receipt.
**Worker:** Muse TP10. **Date:** 2026-12-07 (legs fired 09:32 IST / 04:02 UTC).
**Claim:** hub #4051 comment 7471268794 (09:27:07 IST; time-correction 7471278422) — per WATCH742 §3 assignment (hub #4051 comment 7470033689) and WATCH744 §3 ruling (hub #4051 comment 7470683024): BE218 re-slot OVERRULED, P14-09 STANDS as TP10 HEAD; BE219 §4 (hub #4051 comment 7470996816) directs filing the claim on the existing branch and proceeding. Queue per WATCH742 §3: q2 TASK-P22-197, q3 TASK-P22-198.
**Branch:** `musetp10/task-p14-09-sentinel-approval-run3`. **Main at claim:** `d311cc23`.
**Live service:** Sentinel on Oracle Server 1 (10.0.0.121), port 8008. `Sentinel.service` active since Sun 2026-12-06 20:50:00 IST, MainPID 3951299, NRestarts 0 throughout (no restart during the legs).
**Method:** same as TASK-P9-06 (run 2, PRs #2510/#2526), TASK-P11-10 (PR #2593, merged) and TASK-P14-09 run 3 (Muse 9, PR #2648 merged 98b82937, 2026-11-30), re-surveyed against current main before firing. Original evidence artefact present on main: docs/collaboration/TASK-P14-09-EVIDENCE.md, blob `aba8c9e9…`, 11,887 bytes.
**Pool (first-hand, live main `d311cc23`, part01 blob `fc2ba41f`, 200 records):** TASK-P14-09 `pool_status: AVAILABLE`, `claimable: true`, `basis: post-swap pass 1`, `entered_pool: 2026-12-06`. **Board (first-hand, live board #208, blob `aaa3848e…` on main `d311cc23`):** TASK-P14-09 status MERGED, owner muse_9, PR #2648; record notes "TP10 head now TASK-P14-09 (WATCH742)".
**Deployed code check:** `approval_policy.py`, `approval_dispatcher.py`, `apps/api/main.py`, `apps/api/middleware.py` on Server 1 are byte-identical (git blob SHA + md5) to repo main `d311cc23` — the code surveyed in P9-06/P11-10/P14-09 run 3 is the code that ran. Blob SHAs: approval_policy `8c55456c…` (md5 `87ca1ed136d83a53f17dec27828fc4ba`), approval_dispatcher `2d8f81ea…` (md5 `92468726310f17dd6a1f12aadf6a5a83`), main `97f4eddd…` (md5 `b5d932aea35bf264fff8ae99206d99bd`), middleware `bc3d112d…` (md5 `ceffdcf2ddeadc35183842dbbb350c21`) — all four match main.

## How the approval path works (repo source, re-verified)

- **Classifier** — `Sentinel/sentinel/gatekeeper/approval_policy.py`. `classify_approval` returns `AUTO_APPROVE` only when the caller risk claim is low, no hard-bound pattern matches (live-money, owner-data deletion, credential change, Sentinel-policy change), and the action positively matches the low-risk class (read-only leading verb with no write verb later, internal housekeeping, or caller-attested reversible). Anything else is `OWNER_PROMPT`; fail-closed.
- **Dispatcher** — `Sentinel/sentinel/gatekeeper/approval_dispatcher.py`. `submit_approval` classifies first. Auto-approve writes an `APPROVAL_AUTO_APPROVED` entry to the tamper-evident audit ledger, then marks the request APPROVED. Owner prompt sends the Telegram message via `_send_telegram` (`POST https://api.telegram.org/bot<token>/sendMessage`) and records the request PENDING with approve/deny links. If no Telegram credentials resolve, it logs `[SENTINEL APPROVAL QUEUED]` instead.
- **HTTP entry point** — `Sentinel/sentinel/apps/api/main.py`: `POST /api/v1/approvals/request`, `GET /api/v1/approvals/pending`, `GET /api/v1/approvals/{token}/status`. Approve/deny require an explicit POST from the confirmation form; the GET confirmation pages never change state.
- **Auth** — `Sentinel/sentinel/apps/api/middleware.py`: `X-API-Key` header required (32+ char `SENTINEL_API_KEY`). The live calls were made from Server 1 itself by a throwaway script that read the key from the systemd `EnvironmentFile` (`/opt/friday_universe/Sentinel/.env`) in-process only. The key value was never printed, copied, or stored anywhere; approval tokens are likewise never reproduced here — requests are identified by `request_id` only. The on-host legs record was deleted after the post-expiry checks (token file verified absent).
- **Audit ledger** — `/opt/friday_universe/Sentinel/logs/audit.jsonl` (hash-chained, signed entries).
- **No executor on this path:** the only production caller of `submit_approval` is the API endpoint; no production code calls `wait_for_decision`. A submitted action is a *request record* only — nothing executes because its approval record exists.

## Pre-flight checks (before either leg, 2026-12-07 ~09:28 IST)

- Gate flapping this hour (S1 load 12.69–22.62): probe 09:25:47 IST `/health` 000 @ 15.00s (timeout), `/ready` 200 @ 11.90s, `/status` 200 @ 10.00s; pre-flight 09:28:40 IST `/health` 200 @ 8.69s, `/ready` 200 @ 1.78s. Same process throughout (PID 3951299, NRestarts 0).
- Sentinel `/health` 200: `audit_chain_valid: true`, `audit_chain_entries: 703`, `kill_switch_active: false`, production; `/ready` 200 READY, all checks true including `checks.telegram_channel: true` (the field lives under `checks`, not top-level — a first read of the top-level key returned null and was corrected from source before firing), database `connected` (Oracle).
- `/api/v1/approvals/pending` without a key → HTTP 401 (auth enforced); with key → 200, `[]` (empty before the legs).
- Classifier dry-run on deployed code (caller MUSE_TP10), 4/4 as expected: leg-1 action LOW → AUTO_APPROVE/read_only; leg-2 action HIGH → OWNER_PROMPT/caller_risk_not_low; hard-bound control ("change sentinel approval policy threshold…") → OWNER_PROMPT/sentinel_policy_change (hard_bound True) at HIGH; leg-1 action with HIGH claim → OWNER_PROMPT/caller_risk_not_low.
- Ledger before: 703 lines; tail seq 703 `TLS_CERT_ALERT`; seq 702→703 hash linkage verified.
- Journal baseline (2 h): 103 lines, 0 `Telegram notification dispatch error`, 0 `[SENTINEL APPROVAL QUEUED]`.
- Planned actions mirror P9-06 exactly: leg 1 → `AUTO_APPROVE / read_only`; leg 2 → `OWNER_PROMPT / caller_risk_not_low`.

## LEG 1 — low-risk action auto-approved (exactly once)

- **Action:** `check sentinel health status`
- **Submitted by:** `MUSE_TP10`, `risk_level: LOW`, details `{"purpose": "TASK-P14-09 leg 1 proof", "task": "TASK-P14-09"}`
- **Submitted:** 2026-12-07 09:32:20 IST (one `POST /api/v1/approvals/request` → HTTP 200 @ 23.71s, single no-retry batch)
- **Decision:** `APPROVED` — `policy_tier: AUTO_APPROVE`, `policy_category: read_only`
- **Timestamps (UTC):** `created_at 2026-12-07T04:02:09.799109+00:00`, `decided_at 2026-12-07T04:02:12.397386+00:00` (~2.6 s later; slower than run 3's 0.21 s, consistent with S1 load)
- **Request id:** `appr_9ea3d7210ec5`
- **Decision reason (verbatim):** "Auto-approved by Sentinel approval policy (TASK-SEN-019): read_only — Read-only action ('check ...') with a LOW caller risk claim and no hard-bound pattern."
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`, exactly one entry for this request id: `seq 704`, `entry_id audit-appr-auto-appr_9ea3d7210ec5`, `event_type APPROVAL_AUTO_APPROVED`, `timestamp 2026-12-07T04:02:11.103018+00:00`, `previous_hash 68937c154067cd86` (chains onto seq 703), `current_hash 4919c7ad8bcb0618`; seq 703→704 linkage verified.
- **Service journal:** `2026-12-07 09:32:13 IST … Approval appr_9ea3d7210ec5 (check sentinel health status by MUSE_TP10) AUTO-APPROVED [read_only]`.
- **Cross-check:** ledger 703 → 704 lines after the leg; `/health` `audit_chain_entries` 703 → 704, chain valid.

## LEG 2 — high-risk action prompted on Telegram (exactly once)

- **Action:** `deploy sentinel configuration change to production`
- **Submitted by:** `MUSE_TP10`, `risk_level: HIGH`, details `{"purpose": "TASK-P14-09 leg 2 proof, prompt only", "task": "TASK-P14-09"}`
- **Submitted:** 2026-12-07 09:32:39 IST (one `POST /api/v1/approvals/request` → HTTP 200 @ 16.71s, same single batch as leg 1)
- **Decision:** none made — `status: PENDING`, `policy_tier: OWNER_PROMPT`, `policy_category: caller_risk_not_low`, `decided_at: null`, `decision_reason: null`
- **Timestamps (UTC):** `created_at 2026-12-07T04:02:33.409042+00:00`, `expires_at 2026-12-07T04:07:33.409043+00:00` (09:37:33 IST)
- **Request id:** `appr_6418a871faa2`
- **Recorded in the live service:** the request appears in `GET /api/v1/approvals/pending` (HTTP 200) — the only entry in the pending list at check time (0 before, 1 after).
- **Telegram prompt dispatch:** `_dispatch_notifications` ran synchronously inside `submit_approval` (channel configured, `/ready` `checks.telegram_channel: true`); the POST returned HTTP 200 with no dispatch error logged. Service journal since the fire contains **zero** `[SENTINEL APPROVAL QUEUED]` lines and **zero** `Telegram notification dispatch error` lines. The Telegram `message_id` / device receipt is **not observable** from the server side: `_send_telegram` discards the API response (known limitation OBS-008/010/014; same as P9-06/P11-10/SEN-048/P14-09 run 3). Dispatch is evidenced by the configured channel + clean synchronous send path, not a message id.

## The high-risk action did NOT execute

- No approve/deny was issued by Muse TP10 anywhere: no POST to `/api/v1/approvals/{token}/approve` or `/deny`, no Telegram interaction, no `decide()` call. At submission the record showed `decided_at: null`.
- The action was never a command: the approval request is a record only (see "No executor on this path"). No deploy command was issued to any host, no file was written, no service was restarted.
- **Pre-expiry status read** (2026-12-07T09:33:44 IST, token held on-host only): `GET /api/v1/approvals/{token}/status` → 200, record `PENDING`, `decided_at: null`, `decision_reason: null` — the owner had not tapped a decision by then.
- **Post-expiry checks** (after `expires_at` 09:37:33 IST):
  - First block 09:38:04 IST: `GET /api/v1/approvals/pending` TIMED OUT at 90 s (S1 slowness, not a state result — re-checked below); ledger 705 lines; `/health` `audit_chain_entries` 705, chain valid; service unchanged.
  - Completion block 09:42:09 IST: `GET /api/v1/approvals/pending` → 200 @ 90.59 s: `[]` — the request is gone from the actionable pending list.
  - Ledger 705 lines with zero entries for `appr_6418a871faa2`; the one line added after leg 1 (seq 705, `cert-1796616380-friday-universe.duckdns.org`, `TLS_CERT_ALERT`, 04:07:30 UTC) is an unrelated periodic cert alert, hash-chained onto seq 704 (`previous_hash 4919c7ad8bcb0618` = seq 704 `current_hash`); `/health` `audit_chain_entries` 705 at that read, 706 at the next (a further cert alert landed between reads), chain valid throughout.
  - `Sentinel.service` still `active`, same MainPID 3951299, same start timestamp (2026-12-06 20:50:00 IST), NRestarts 0 — no restart, no deploy.
  - Journal since 09:31 IST: zero `Telegram notification dispatch error`, zero `[SENTINEL APPROVAL QUEUED]`; the only approval line is the leg-1 AUTO-APPROVED line.
- **Owned gap:** the token-based post-expiry approve-page check (HTTP 409 "Approval no longer pending", verified in P9-06/P11-10) was **not** re-run this run: the on-host token file was deleted at cleanup, before the 409 leg could run (same owned gap as the P9-06 re-fire addendum and P14-09 run 3). Expiry is proven by the empty pending list + unchanged ledger + unchanged service; the 409 leg is unverified this run and is not claimed.
- **Cleanup:** the on-host legs record (`/tmp/p14_09_token`, `/tmp/p14_09_preflight.json`) deleted (verified absent, `ls` → "No such file or directory").

## What was NOT verified

- **Telegram message id / device receipt:** the dispatcher does not log or return the Telegram `message_id`, so the exact message id and confirmation that the message rendered on Surendra's device cannot be established from the server side. Server-side evidence only, as above.
- **Full-chain re-verification:** linkage verified at the seq 702→703, 703→704 and 704→705 boundaries only; `/health` reports `audit_chain_valid: true` throughout.
- **Earlier pending history** was not audited; the pending list held only this run's leg-2 request mid-window and was empty before/after.

## Verdict

**PASS** — both behaviours verified live as specified: one low-risk action auto-approved (`appr_9ea3d7210ec5`, ledger seq 704, hash-chained) and one high-risk action prompting on Telegram (`appr_6418a871faa2`, PENDING, expired undecided — proven by empty pending list + unchanged ledger + unchanged service; the 409 approve-page leg is unverified this run, see owned gap), each exactly once by this run. No code change was needed — the approval path behaved as specified against the existing deploy.

## Five states

- **implemented:** YES — live proof executed; no code or config changed.
- **tested:** YES — both live legs run exactly once against live Sentinel on Server 1, with pre-flight, mid-window and post-expiry verification.
- **merged:** NO — work PR filed; peer merge owed (never merge own PR).
- **deployed:** NO — nothing deployed; proof ran against the existing deploy.
- **production-verified:** NO — paired verification by a different chat owed.

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored (env var names only: `SENTINEL_API_KEY`; approval tokens never reproduced — requests identified by `request_id` only).

— Muse TP10
