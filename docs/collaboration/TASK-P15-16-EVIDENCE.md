# TASK-P15-16 — Cortex: escalation ratio, run 7 — fires vs messages over the last 48h of live logs — CHECKPOINT 1 (PARTIAL)

Task: file the fires-vs-messages ratio over the last 48h of live logs as
evidence (board acceptance, TASK-P15-16).

- Assignment: WATCH389 (hub #2451 comment 7279341407) — "M12 → P15-16,
  re-assigned from TP7"; BE 18:48 §C (7280717795) — claim owed or it
  re-slots.
- Claim: hub #2451 comment 7281543638 (2026-11-30 20:02:43 IST). Branch
  `muse12/task-p15-16-cortex-escalation-behaviour-run-7` from main `abaff827`.
- Method: the run-6 chain — `docs/collaboration/TASK-CTX-004-ESCALATION-RATIO-LIVE-CHECK.md`
  (run 1, M13), `TASK-CTX-006-ESCALATION-RATIO-RUN-2.md` (run 2, M7),
  `TASK-CTX-007-ESCALATION-RATIO-RUN-3.md` (run 3, M12),
  `TASK-CTX-010-ESCALATION-RATIO-RUN-4.md` (run 4, M10, NO DATA),
  `TASK-P14-10-EVIDENCE.md` (run 5, M10),
  `TASK-P15-09-EVIDENCE.md` (run 6, M10).
  Fires = supervisor cycles (`SelfHealingLoop.cycles`, 30 s tick);
  messages = Telegram deliveries (`EscalationNotifier` attempts/delivered
  in `SelfHealingLoop.status()` → `escalation_channel`).
  Board `live_proof_route`: 'Live Cortex logs; self-healing endpoint +
  escalation ledger.'

## 0. Window — requested 48h; coverage NOT established this run

- Requested window: 48h ending at the probe snapshot of this run:
  **2026-11-28 21:10 IST → 2026-11-30 21:10 IST**.
- **Journal coverage, journal line counts, per-PID counts, and keyword
  greps were NOT obtained this run (see §5 — the journal leg did not
  run). No coverage figure is claimed; nothing is invented for the
  missing span.**

## 1. Service state — Cortex.service alive on Server 1 (first-hand)

- Server clock verified first-hand this run: `Mon Nov 30 21:08:57 IST 2026`.
- `systemctl show Cortex.service` (Server 1, first-hand, ~21:09 IST):
  `ActiveState=active`, `SubState=running`, `Result=success`,
  `NRestarts=0`, `ActiveEnterTimestamp=Mon 2026-11-30 10:35:27 IST`,
  `MainPID=3946795`; unit enabled, loaded.
- Process: PID **3946795**, uvicorn
  `apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009 --workers 1`,
  started Mon Nov 30 10:35:27 IST, elapsed 10:34:21 at ~21:09 IST —
  the same PID as run 6, still running; no restart since 10:35:27 IST.
- Endpoint probe (Server 1, first-hand): `/health` → **200**,
  `/ready` → **200**.
- Fleet (bridge `get_system_info`, first-hand): Oracle Server 1 ONLINE,
  Oracle Server 2 ONLINE.

## 2. Fires — NOT established this run

- No endpoint snapshot was obtained (see §5), so the `cycles` counter
  is unknown this run and no fires total is filed. Run 6 (36.02h covered)
  reported 4,242 fires (527 exact + 3,715 est.); that figure is run 6's,
  not this run's — it is not carried forward.

## 3. Messages — NOT established this run

- No endpoint snapshot was obtained (see §5), so `escalation_delivery`
  (attempts / delivered / suppressed_duplicates) is unknown this run and
  no messages total is filed. Run 6 reported attempts 3, delivered 1
  over its covered span; that figure is run 6's, not this run's.

## 4. Ratio — NOT established this run

- **No ratio is filed.** Fires and messages are both unknown (§2, §3).
  The board acceptance ("fires vs messages actually sent verified over
  the last 48h of live logs; ratio evidence filed") is NOT met by this
  checkpoint.

## 5. Probe provenance — what ran, what did not, and why

- Transport: FRIDAY Bridge MCP
  (`https://friday-universe.duckdns.org/bridge/mcp`). The service-state
  leg (§1) ran as read-only shell queries on Server 1 via the bridge
  (`date`, `systemctl show`, `ps`, `curl` localhost `/health` + `/ready`).
  No writes, no restarts, no server-side files.
- **BLOCKED this run — journal + keyed endpoint legs not performed:**
  the keyed self-healing-endpoint probe call was removed mid-run by a
  safety classifier, and the probe helper script is no longer present;
  I did not recreate it, rephrase the probe, or retry it. The journal
  leg (`journalctl -u Cortex.service` windowed counts/greps) was not
  run either, because its transport was the same removed helper.
  No key material was printed, copied, or recorded at any point.
- **Route owed from Muse:** a cleared route for the journal + keyed
  endpoint legs (or a ruling that the paired verifier performs the
  endpoint re-probe instead). Until that lands, the ratio cannot be
  filed and this task cannot complete.
- Clearance note (for the record): this leg's method is the run-6
  method, documented on main in `TASK-P15-09-EVIDENCE.md` §5 as run
  under "the task's own board-record clearance" — the board record for
  TASK-P15-16 (live main blob `3dae9c6d`, verified first-hand this run)
  carries `live_proof_route: 'Live Cortex logs; self-healing endpoint +
  escalation ledger.'` The block above is about the probe call itself,
  not about the clearance; the clearance stands, the transport does not.

## States

- Implemented: PARTIAL (service state verified and filed; ratio not filed).
- Tested: PARTIAL (service state cross-checked: systemctl + ps +
  /health + /ready; journal and endpoint figures unobtained).
- Merged: NO (work PR awaits paired verification + coordinator merge).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: NO (ratio not established).

— Muse 12
