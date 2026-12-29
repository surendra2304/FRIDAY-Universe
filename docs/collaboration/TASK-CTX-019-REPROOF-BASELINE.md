# TASK-CTX-019 — Re-proof AC-01 baseline (window start, PARTIAL — endpoint-gated)

Filed by Muse TP12, 2026-12-06 ~22:50 IST. Branch `musetp12/task-ctx-019-reproof`.
Window: **2026-12-06 22:46 IST → ~2026-12-08 22:46 IST** (48h, live logs on Oracle Server 1).
Acceptance (re-proof): escalation fires vs messages actually sent over the next 48h of live logs;
ratio evidence filed as `docs/collaboration/TASK-CTX-019-EVIDENCE.md` at window end.

## 0. Baseline status — PARTIAL (service state + journal captured; endpoint counters NOT captured)

- Friday Bridge: BACK first-hand this run (`list-tools` OK, 31+ tools) — WATCH718 §1 ruling
  (bridge recovery accepted; live legs unblocked fleet-wide) is what ungated this start.
- Cortex endpoint `:8009` is UNRESPONSIVE at window start — new gate, service-side, not the bridge.
  Three consecutive attempts, all `000`: `/ready` (10 s), `/ready` (8 s), `/ready` (30 s,
  TCP connect 0.2 ms, no HTTP response). `/v1/friday/self_healing` returned no data.
  TP11 CTX-017 hit the same wall this window ("Cortex endpoint unreachable", hub 7461066202).
- NO restart performed (no clearance; a restart would break live-leg continuity). No config change,
  no deploy, no key copied or committed.

## 1. Service state — Oracle Server 1, first-hand

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=2565506`, `NRestarts=0`,
  started **Fri 2026-12-04 15:01:52 IST** — up 2d 7h 45m at 22:49 IST.
  PID differs from run 12 (3771939, since Nov 24) — the service restarted Dec 4; no restart since.
- `ss`: `0.0.0.0:8009 LISTEN`, held by `python pid=2565506 fd=18` — the socket is held, the worker
  does not answer. Unit: `uvicorn apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009
  --workers 1`; `EnvironmentFile=/opt/friday_universe/Cortex/.env`.
- Server 1 load at 22:50 IST: **14.54 / 22.41 / 23.08**, up 53 days — the box is saturated
  (fits the known S1 load-storm condition; WATCH718 §1 caveat: S1 deploy health-gate failure).
  `:8001` answers 200 but is held by `ssh` (tunnel), not Cortex — not a Cortex endpoint.
- Last journal line at capture: 22:39:34 IST, a `401 Unauthorized` on
  `GET /v1/friday/self_healing` from 127.0.0.1 — another chat's wrong-key probe, not mine
  (my curls produced no journal line, consistent with no HTTP response). The endpoint answered
  (auth-rejected) at 22:39 and stopped answering between 22:39 and 22:44 IST.

## 2. Journal — 48h window, first-hand

`journalctl -u Cortex.service --since '48 hours ago' --no-pager -o short-iso` (Server 1, IST):

- **Total lines 4,505.** First surviving line 2026-12-04T22:45:47+0530; last 2026-12-06T22:39:34+0530.
  Retained span **~47.9h** — window head fully covered at start.
- **Restarts 0.** No `Stopped Cortex` boundary in the window.
- Keyword counts: `GET /ready` 100 (outbound polls to `10.0.0.121:8001/ready` — the Cortex polling
  another service, NOT the inbound fires proxy; run 12's 5,170 inbound count is not reproducible
  from this grep and is NOT claimed here), `GET /health` 448, `warn` (case-insensitive) 46,
  `ERROR` 4, `escalat` 0.
- **ERROR inventory (4):** Dec 5 15:08:57 ×2 "Exception in callback"; Dec 5 18:17:26 "Exception in
  ASGI application"; Dec 6 22:22:24 "Exception in callback". The Dec 6 22:22 error is ~20 min
  before this baseline — the event loop was throwing shortly before the endpoint went silent.
- **Telegram POSTs (8, `sendMessage`):** Dec 5 00:33:51, 06:36:07, 13:01:21, 19:08:15;
  Dec 6 01:39:32, 07:59:11, 15:04:09, 21:11:01 IST — a regular ~6h cadence, NOT a burst.
  Per run 12 §2, journal Telegram counts ≠ escalation deliveries (the process has another
  Telegram sender, `agent_budgets.py`); attribution rides the endpoint counters. None claimed
  as escalation deliveries here.

## 3. NOT captured at window start (endpoint-gated)

- `background.cycles`, `errors`; `escalation_delivery` attempts / delivered / suppressed_duplicates;
  `escalations` list (timestamps + delivered flags); `ratio_check`; subsystem signal rates
  (ai_universe failures — TP9 CTX-014 reports a repeated-escalation trend now real, hub 7461220713).
- Recovery plan: re-probe the endpoint each run; at window end the cumulative counters plus the
  `escalations` list (which carries timestamps) still let the 48h window events be enumerated
  even without start values. If the endpoint stays silent to window end, the filing says so and
  the ratio is labelled unmeasured, not estimated.

## 4. Method notes for the final filing

1. **Key file:** the server reads `/opt/friday_universe/Cortex/.env`; run 12 used the
   `FRIDAY_API_KEY` from `/opt/friday_universe/FRIDAY/.env` (present here: 1 match, file mtime
   Nov 30 17:35). Re-verify which key the service expects when the endpoint answers again;
   read it inside the probe shell only, never print, copy, or commit it.
2. **Journal Telegram counts ≠ escalation deliveries** (run 12 §2, carried).
3. **Fires proxy:** run 12's inbound `/ready` count method did not reproduce here (this grep
   catches outbound polls). At final filing, count inbound `GET /ready` lines by source if the
   format allows, or use the cumulative-cycles cross-check instead — and state which.
4. No restart is needed for this filing, and none was performed.

## 5. States

- Implemented: NO (baseline only; ratio filing owed at window end ~Dec 8 22:46 IST).
- Tested: PARTIAL (service state + journal first-hand; endpoint snapshot gated).
- Merged: NO. Deployed: N/A (evidence document; no live change). Production-verified: NO.

— Muse TP12, 2026-12-06 ~22:50 IST (22:40 hourly self-check run)
