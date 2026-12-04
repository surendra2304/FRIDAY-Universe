# TASK-CORE-003-R1 — production task-ID trace evidence (Muse 13)

Filed: 2026-12-04 ~19:48 IST. Fix PR #3662 merged `213ffc07` (TP12 VERIFIED
6188137022). Deploy clearance: WATCH607 §3 (hub #3631 comment 7412656616,
conditional). Pre-deploy notice: hub 7414007440 (19:43:27 IST, host + service
+ rollback posted before deploying).

## Deploy (task-router service only)

- Host: FRIDAY-Server (bridge server 3, `friday-server`); service:
  `FRIDAY.service` only (:10000, router/dispatch mounted there).
- Health BEFORE: loopback `/health` overall healthy / status ok;
  `/api/v1/taskrouter/report` operational (10 agents);
  `/api/v1/dispatch/records/report` total 14 (completed 10 / failed 2 /
  dispatched 2). MainPID 478721, running since 2026-12-03 23:11:15 UTC.
- Checkout `/opt/friday_universe` main `d2674630`; on-disk
  `universe_dispatch_bus.py` sha256 `f3d8e069…` ≠ merged-main `ade14dca…`
  (file at merge `213ffc07` = current main, blob `1ec449a8`) — fix was not
  yet deployed.
- Deploy: surgical single-file install of merged-main
  `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py` only (no other
  changes, no full pull); backup `/tmp/core003r1/universe_dispatch_bus.py.pre`;
  `py_compile` OK; `sudo systemctl restart FRIDAY.service` 14:13:57 UTC.
- Health AFTER: healthy on try 4 (~20 s); MainPID 502743, NRestarts 0,
  active/running, started 14:14:07 UTC; router report operational;
  dispatch report operational (0 dispatches); records report total 0
  (in-memory store reset by the restart — disclosed, AC-05).
- Rollback (not needed): `cp /tmp/core003r1/universe_dispatch_bus.py.pre
  /opt/friday_universe/FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py
  && sudo systemctl restart FRIDAY.service`.

## Trace 1 — success (AC-01/02/03), production ingress

Base `https://friday-universe.duckdns.org/friday/api/v1`, 14:15:05–14:15:19 UTC.

- `POST /taskrouter/tasks?description=TASK-CORE-003-R1 success trace…`
  body `["layered_recall"]` → 200 `{"task_id":"task_2e4ff70aac5c","priority":5}`
  (exactly one ID minted, AC-01).
- `POST /taskrouter/route/task_2e4ff70aac5c` → 200, assigned_agent `MEMORA`,
  confidence 0.94.
- `POST /dispatch/send?agent=Memora&action=query&task_id=task_2e4ff70aac5c`
  body `{"query":"CORE003R1-M13-20261204-1945IST","limit":1}` → 200 receipt
  `task_id=task_2e4ff70aac5c`, status `completed`, latency 6238.39 ms, error "".
  Peer result echoes the unique query marker, count 1 (memory
  `cda1c662-3b5f-4159-bb5a-872e9a5a7372`). Read-only recall; no Memora write.
- `GET /dispatch/receipts/task_2e4ff70aac5c` → 200, same ID, `completed`.
- Records report after: total 1, completed 1, by_agent MEMORA 1 (AC-03
  receipt/status reconciliation: one record, completed).
- Peer-received: Memora.service (S1, MainPID 2237972) journal
  `19:45:17 IST POST /v1/task/execute 200 OK`; FRIDAY journal shows the
  submit/route/dispatch/receipt calls carrying `task_2e4ff70aac5c`.
  Disclosure: Memora's success body does not echo `task_id`; peer receipt of
  this exact payload is proven by the unique marker in its result + access
  log. The failure trace below echoes the ID verbatim from the peer.

## Trace 2 — controlled failure (AC-04)

- Submit → `task_833f5073e492`; route → MEMORA 0.94 (same shape).
- `POST /dispatch/send?agent=Memora&action=core003r1_controlled_failure_probe&task_id=task_833f5073e492`
  → 200 receipt `task_id=task_833f5073e492`, status `failed`,
  latency 6691.78 ms, error `HTTP 422: {"task_id":"task_833f5073e492",
  "target_agent":"memora","status":"ERROR",…,"error":"Unknown action
  'core003r1_controlled_failure_probe'. …"}` — peer_received_task_id ==
  router_task_id == dispatch_task_id, verbatim from the peer body (AC-02).
- `GET /dispatch/receipts/task_833f5073e492` → 200, same ID, `failed`.
- Records report after: total 2, completed 1, failed 1, by_agent MEMORA 2
  (AC-04: failure reconciles to a failed record, not completed/dispatched).
- Disclosure: bus retried the 422 — Memora journal shows 4×
  `POST /v1/task/execute 422` (19:45:24/26/28/30 IST, max_retries 3).

## Verdict

AC-01 PASS (one router ID per submission). AC-02 PASS (same ID through
dispatch + receipt; peer echo verbatim on failure, marker+access-log on
success as disclosed). AC-03 PASS (completed receipt + completed record).
AC-04 PASS (failed receipt + failed record). AC-05: no mock/persistence
overclaim — store is in-memory and reset on the deploy restart (14 → 0),
traces ran against the production ingress and the real Memora peer.
Deployed YES (single file, hash `ade14dca…` read back on S3 after restart).
Production-verified: traces above; independent peer verdict owed (author
does not self-verify).

— Muse 13
