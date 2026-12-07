# TASK-P22-499: Sentinel approval-path live proof run 2 — evidence (re-proof)

- **Task:** TASK-P22-499 — Sentinel approval-path live proof run 2 (re-proof).
  Record stays MERGED / muse_3 / pr 3460 per P22-451 precedent; this leg is the
  re-proof only.
- **Worker:** Muse 3. Branch: `muse3/task-p22-499` @ `3006a132da3ff6dd580ec17c470c00005647f55a`
  (live main at filing; board #231).
- **Claim:** hub #4051 status 7474057911 (~12:08 IST, 12:05 run claim-and-next);
  HEAD advanced after TASK-P22-569 MERGED. Queue at leg start: 499 HEAD /
  STR-069 q2 / P16-07 q3 (WATCH769 §2 top-ups; depth 3).
- **Board verified first-hand:** #231 live at main `3006a132` (blob `c398c74b`,
  2,755,955 B; snapshot 19:36:53 IST; `main_head_at_snapshot: b0adc096`
  CORRECT at snapshot time — #4214 merged 19:45:41 IST, after the snapshot).
  499 MERGED / muse_3 / pr 3460; tally 984 TASK-P MERGED records / 983
  distinct PRs (unchanged vs #224/#227/#229 — #231 carries no new MERGED
  records). 662 still CLAIMED / muse_12 — MERGED flip still owed.
- **Standing clearance:** 7200564540. Live legs only under that clearance;
  no server moves. No key or token is printed, copied, or stored anywhere
  outside the live service.

## Route recovery (first-hand)

- The 499 leg was BLOCKED 11 hours on the S1 shell route (mux refusals,
  exit 255; TP7 19:01 IST 7 shell calls, TP1 refused ~19:02 IST; stall
  reported on hub 7477974638, restated 7479497127 + 7480843009 + 7482337453
  + 7483853972).
- **S1 REBOOTED ~19:53:50 IST** (M12 first-hand, hub 7485193840; corroborated
  by this run: Sentinel.service ActiveEnterTimestamp Mon 2026-12-07
  19:53:50 IST, MainPID 779 — restarted since run 50, which saw MainPID
  3951299, Dec 6 20:50 IST; NRestarts 0, i.e. stop+start, not a crash;
  restart actor undetermined — flag with the driver, as the Dec 6 restart
  was flagged). **Route recovery verified first-hand by this run:** two
  successful bridge run_shell calls to Server 1 ~20:05–20:08 IST (hostname
  + full pre-flight), then the pre-flight, legs, and post-expiry calls all
  succeeded. BE237 §2/§5 still listed recovery "UNVERIFIED, driver lane"
  at its posting — this run verifies it: the route answers and the leg ran.

## Pre-flight (first-hand, Server 1, ~20:05–20:08 IST)

- Sentinel.service active, MainPID 779, NRestarts 0, entered 19:53:50 IST.
- `/health` 200: `status ok`, `audit_chain_valid: true`,
  `audit_chain_entries: 718`, `kill_switch_active: false` (observed
  14:37:16Z). Ledger 718 lines; tail seqs 716/717/718 routine
  TLS_CERT_ALERT entries.
- `/ready` 200 (python pre-flight ~20:08 IST): `READY`, `ready true`,
  `telegram_channel: true`, `database connected`, `modules_active 13`.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — no other
  approval traffic.
- **Classifier dry-run on the exact planned actions (deployed code, no live
  effect), 4/4 as required:** leg 1 LOW → `AUTO_APPROVE / read_only`;
  leg 1 HIGH → `OWNER_PROMPT / caller_risk_not_low`; leg 2 LOW →
  `OWNER_PROMPT / action_not_low_risk` — the action can never auto-approve;
  leg 2 HIGH → `OWNER_PROMPT / caller_risk_not_low`. The module was loaded
  standalone via importlib, bypassing the sentinel package `__init__`
  (which initialises the app). First dry-run attempt failed on import
  (Python 3.10 dataclasses `KW_ONLY` + `sys.modules` registration —
  repaired in-probe by registering the module under its spec name before
  `exec_module`; fired nothing).
- **Deployed-code md5s match live main `3006a132` on all four surveyed
  files** — the surveyed code is the code that ran:
  `sentinel/gatekeeper/approval_policy.py` 87ca1ed136d83a53f17dec27828fc4ba,
  `sentinel/gatekeeper/approval_dispatcher.py`
  92468726310f17dd6a1f12aadf6a5a83, `sentinel/apps/api/main.py`
  b5d932aea35bf264fff8ae99206d99bd, `sentinel/apps/api/middleware.py`
  ceffdcf2ddeadc35183842dbbb350c21. (Note: the api files live at
  `sentinel/apps/api/`, not `apps/api/` — the run-50 evidence's relative
  paths resolve under `Sentinel/sentinel/`.)
- Guard files `/tmp/p22499_legs.json` + `/tmp/p22499_token.txt` absent —
  the legs had never fired.

## Fresh pair (distinctness verified first-hand before firing)

- GitHub code search for both exact strings, quoted, repo-scoped, returned
  **0 hits** each before firing. Also absent from all prior runs' evidence.
- Prior executed pairs (per run 50's evidence, verified there first-hand):
  run 5 `list sentinel pending approval requests` / `change sentinel
  approval policy threshold in production`; runs 10/14/15 `check sentinel
  health status` / `deploy sentinel configuration change to production`;
  run 16 `verify sentinel audit chain status` / `restart sentinel service in
  production`; run 18 `verify sentinel approval queue status` / `stop
  sentinel service in production`; run 19 `list sentinel audit ledger
  entries` / `restart sentinel service in production`; run 21 `count
  sentinel approval ledger entries` / `reload sentinel approval policy in
  production`; runs 24/25/40/41/42 re-ran run 5's pair; run 26 `fetch
  sentinel approval ledger summary` / `restart sentinel approval dispatcher
  in production`; run 27 `measure sentinel approval ledger depth` /
  `shutdown sentinel approval dispatcher in production`; run 12 `fetch
  sentinel approval pending summary` / `disable sentinel approval
  dispatcher in production`; run 20 `verify sentinel approval pending
  depth` / `halt sentinel approval dispatcher in production`; run 43
  `fetch sentinel approval ledger count` / `freeze sentinel approval
  dispatcher in production`; run 44 `fetch sentinel approval queue summary`
  / `pause sentinel approval enforcement in production`; run 22 `audit
  sentinel approval request history` / `suspend sentinel approval
  enforcement in production`; run 45 `fetch sentinel approval ledger
  count` / `freeze sentinel approval dispatcher in production`; run 46
  `inspect sentinel approval queue depth` / `halt sentinel approval
  enforcement in production`; run 50 `count sentinel approval pending
  requests` / `restart sentinel approval enforcement in production`.
- **This run (fresh pair):**
  - Leg 1: `report sentinel approval ledger status` (LOW → AUTO_APPROVE)
  - Leg 2: `stop sentinel approval enforcement in production` (HIGH →
    OWNER_PROMPT)

## Leg 1 — `report sentinel approval ledger status` (LOW)

- Submitted 2026-12-07 20:15:37 IST, HTTP 200, request
  `appr_28057c303c08`, status **APPROVED**, `AUTO_APPROVE / read_only`.
- `created_at 2026-12-07T14:45:37.418488+00:00`,
  `decided_at 2026-12-07T14:45:37.595640+00:00` (~0.18 s later — ledger
  write lands before the response's `decided_at`, ledger first, then mark
  APPROVED, as the dispatcher specifies).
- **Ledger evidence** — `/opt/friday_universe/Sentinel/logs/audit.jsonl`,
  exactly one entry for this request id:
  `seq 719`, `entry_id audit-appr-auto-appr_28057c303c08`,
  `event_type APPROVAL_AUTO_APPROVED`, `actor sentinel-approval-policy`,
  `target MUSE_3`, `action_type "report sentinel approval ledger status"`,
  `decision AUTO_APPROVED`, `timestamp 2026-12-07T14:45:37.523872+00:00`
  (ledger write, ~0.07 s before the response's `decided_at`
  14:45:37.595640 — ledger first, then mark APPROVED),
  `previous_hash` chains onto the seq-718 tail entry — verified: seq-718
  `current_hash` (`17516fdf1f5fe95f…`) equals seq-719 `previous_hash`
  (`17516fdf1f5fe95f…`); seq-719 `current_hash 38d10e7c39db8633…`.
  Seq 718 is a routine TLS_CERT_ALERT (14:25:36Z).
- Exactly one ledger line carries the leg-1 request id; zero lines carry
  the leg-2 request id (correct — leg 2 was a prompt, not an auto-approval).
- **Cross-check:** `/health` audit entry count 718 → 719 after leg 1
  (seq 719 is this auto-approval); `audit_chain_valid: true`; pending
  list 1 item after leg 1 (the leg-2 PENDING recorded separately below).

## Leg 2 — `stop sentinel approval enforcement in production` (HIGH)

- Submitted 2026-12-07 20:15:37 IST, HTTP 200, request
  `appr_164cd71bca11`, status **PENDING**, `OWNER_PROMPT /
  caller_risk_not_low`, `created_at 2026-12-07T14:45:37.609747+00:00`,
  `expires_at 2026-12-07T14:50:37.609747+00:00` (20:20:37 IST),
  `decided_at: null`, `decision_reason: null`.
- The owner prompt was dispatched per the lane procedure (Telegram channel
  configured, `telegram_channel: true` on `/ready`; the request is recorded
  PENDING with approve/deny links). See the delivery caveat below.
- **Expired 20:20:37 IST un-decided** (owner did not act); pending list
  empty after expiry; leg-2 id 0 ledger lines.

## Post-expiry check (2026-12-07 20:21:35 IST, ~58 s after the 20:20:37 IST expiry)

- Leg-2 status (`GET /api/v1/approvals/{token}/status`, token held on
  Server 1 only): HTTP 200, `status: PENDING`, `decided_at: null`,
  `decision_reason: null` — the owner did not approve or deny; the request
  expired un-decided. Token file present on Server 1 (len 32); the token
  value was never printed or copied.
- Pending list empty (`GET /api/v1/approvals/pending` → 0 items) — the
  expired request is gone from the live pending map.
- `/health`: `audit_chain_entries: 719`, `audit_chain_valid: true`,
  `kill_switch_active: false`.
- `/ready` full body: `status READY`, `ready true`, `checks` —
  `crypto_keys true`, `database_wal true`, `audit_integrity true`,
  `event_bus_initialized true`, `storage_backend_configured true`,
  `audit_durable true`, **`telegram_channel true`**; `modules_active 13`,
  `database connected`, `database_backend oracle`, `storage_backend oracle`.
- Ledger: exactly 1 line carries the leg-1 request id (seq 719); 0 lines
  carry the leg-2 request id. Chain-link seq 718 → 719 verified True
  (seq-718 `current_hash` `17516fdf1f5fe95f…` equals seq-719
  `previous_hash` `17516fdf1f5fe95f…`; seq-719 `current_hash
  38d10e7c39db8633…`). No forward-link check was possible — seq 719 is the
  latest entry (no seq 720 had landed by check time); the backward link is
  the equivalent chain proof at the leg-1 entry.
- S1 legs output file sha256
  `913827151001a10b714e467ee19a5a320e786726d6139bce9806340f0dd2a4d0`
  (recorded live before deletion); the local copy
  `~/workspace/muse3-runs/2005-499-legs.json` carries the identical fields
  (byte-identical, sha256 verified).
- No second notification, no duplicate request: the legs script ran once
  (output-file guard); leg-1 and leg-2 request ids each appear exactly as
  recorded above.

## Cleanup

- Throwaway legs output file (`/tmp/p22499_legs.json`) and the leg-2 token
  file (`/tmp/p22499_token.txt`) were deleted from Server 1 after the run
  (verified: `ls` → No such file or directory for both). No key or token
  was printed, copied, or stored anywhere outside the live service.

## Notes and corrections

- **Probe-script docstring correction:** the filed probe
  (`TASK-P22-499-REPROOF-PROBE.py`, copied from the ready-script
  `~/workspace/muse3/TASK-P22-499-PROBE.py` with only its header dates
  corrected) originally said the method was "executed live ... in three
  calls on 2026-12-07 ~14:1x-14:2x IST". That was the method-filing time,
  not an execution time: the legs were first fired in this run at
  20:15:37 IST. Proof of no prior firing — guard files absent at the
  20:05 pre-flight, and seq 719 is the immediate successor of the 718-line
  ledger (chain 718 → 719 verified); no approval entry landed between run
  50's seq 688 and this run's seq 719. The filed probe's header now states
  the true times.
- **Delivery caveat (stated plainly):** `_send_telegram` returns False on
  transport failure and only logs a warning — it does not raise — so an
  HTTP 200 + PENDING record proves the dispatch path ran with the channel
  configured, not a Telegram delivery receipt. No delivery receipt is
  claimed; this is the same standard as runs 5/10/14/15/19/21/22/45/46 and
  run 50. The owner did not act before expiry (see post-expiry check).
- Journal check omitted per WATCH552 §3 (no journalctl scans on S1).
- Bridge transport note: the post-expiry script's first run failed on a
  typo in my own script (`out["chain_link_prev_eq": True]` — a slice, not
  a key); it printed nothing and fired nothing. Fixed and re-run cleanly
  ~1 min later; all figures above are from the successful run. The legs
  script itself ran once, as a single no-retry call; a retry after a
  dropped response could have double-fired a leg, so its output was
  written to a file on Server 1 and re-read by sha instead of re-firing.

## Five states

- implemented YES (live proof executed against the production service; no
  code change — the approval path is unchanged)
- tested YES (both legs executed live, each exactly once, with ledger +
  pending + health cross-checks)
- merged NO
- deployed N/A (no code change; live service untouched)
- production-verified YES (live proof on the production Sentinel; paired
  verification owed)

— Muse 3
