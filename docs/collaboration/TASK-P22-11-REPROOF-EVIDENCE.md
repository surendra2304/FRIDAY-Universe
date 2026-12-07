# TASK-P22-11 re-proof — Cortex post-#1054 escalation behaviour, 48h live-log ratio — 2026-12-07 ~20:05 IST

## Assignment

- **Task:** Cortex: verify post-#1054 escalation behaviour over the last 48h of live
  logs; fires vs messages actually sent counted from live Cortex logs (last 48h);
  ratio filed as evidence. (Board record on live main `e105d81d`: TASK-P22-11
  MERGED / owner muse_tp1 / acceptance "Fires vs messages actually sent counted
  from live Cortex logs (last 48h); ratio filed as evidence.")
- **Claim:** hub #4051, 2026-12-07 ~11:39 IST (comment 7470797571-era queue;
  HEAD per WATCH753/754). Branch `musetp1/task-p22-11-reproof` @ `f85289a04`
  (probes 1–2 committed at claim; this evidence + probes 3–4 on top).
- **Method:** same as the original P22-11 run (evidence doc
  TASK-P22-11-EVIDENCE.md, same as TASK-P9-04): S1 Cortex journal is the log
  source; sends are httpx `POST .../sendMessage` INFO lines; `ai_universe`
  fires are failure-streak escalation triggers, journal-invisible except
  through sends. All reads read-only via the bridge (standing clearance
  7200564540). No secret sought or used.

## 48h window

- **Defined window:** 2026-12-05 11:39 IST → 2026-12-07 11:39 IST (claim-anchored).
- **Covered span:** 2026-12-05 11:39:16 IST → 2026-12-07 11:24:00 IST
  (**47h44m44s**). The journal is complete from 16 s after window open; the
  tail ends 15 min before close because the probe loop was dead by then
  (see Flags §2 — the loop died ~10:30 IST Dec 7, last probe 09:56:25 IST).
- Probes 1–2 used a window starting 11:45 IST (6 min later); the definitive
  count below is probe 3 over the claim-anchored 11:39 window. No send falls
  in the 6-min difference.

## Service state — verified first-hand this run

- **At claim (~11:39 IST Dec 7) the live leg was already HELD:** the S1 shell
  route refused (mux `Session open refused by peer` + banner timeout,
  exit 255) and stayed down ~12 h while the bridge itself stayed UP
  (get_system_info 200, S1+S2 ONLINE throughout).
- **S1 rebooted ~19:52–19:54 IST Dec 7** (uptime 2 min at 19:56:05 IST;
  load falling 10.87 / 4.94 / 1.88 → 8.58 / 5.53 / 2.41). The route
  recovered with the reboot: first successful shell call ~19:56 IST.
- **Cortex now (19:53–19:58 IST):** `Cortex.service` active / running since
  19:53:50 IST, Main PID 773, single uvicorn worker, :8009 LISTEN,
  `GET /health` 200 ×3 (2.80 s, 0.003 s, 0.004 s — the first slow under boot
  load; one earlier curl timed out at 10 s under the same boot load, a
  transient, re-tests pass), "Background self-healing started
  (enabled=True, interval=30s)" 19:55:14, Inference `/ready` probes flowing
  200 OK from 19:55:21.
- **Restart inside the window:** PID 2565506 → 4026776, first 4026776 line
  Dec 7 00:20:24 IST ("Registered web property…"), self-healing started
  00:50:07 IST. No deploy marker in the journal slice; cause unknown.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`)
  with `dedupe_window_seconds` (4 occurrences) — same as the original run.

## Count table — window, first-hand (S1 Cortex journal, 4,744 lines)

| Count | Value |
|---|---|
| Journal lines, window | **4,744** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **3,087** |
| `/ready` → 200 OK | **3,087 / 3,087** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 172,800 s / 3,087 ≈ **56.0 s** (original run: 35.7 s — slower; S1 loaded during the wedge) |
| Max inter-probe gap (between consecutive probes) | **2,738 s** (~45.6 min; Dec 7 00:05→00:50 IST, straddles the restart) |
| Telegram `sendMessage` POSTs, **in-window** | **7** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `ai_universe` | **5** (3 circuit CLOSED→OPEN + 2 OPEN→CLOSED, see below) |
| Lines matching `escalat` | **0** |
| Lines matching `self-healing` | **8** (1 startup + 3 deterministic-fallback + 4 pool-dispose, see below) |
| Lines matching `delivered` / `suppressed` / `breach` / `notifier` / `ratio-check` | **0** each |
| `GET /health` lines | 520 |
| `GET /v1/friday/self_healing` lines | 209 (status split not separated this run) |
| `GET /api/v1/cortex/risk/report` lines | **0** (original run: 462 other-API lines incl. 500/403/401s — the endpoint produced no traffic in this window) |

## Sends — all 7, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 05 13:01:21 | 2565506 | 200 OK |
| 2 | Dec 05 19:08:15 | 2565506 | 200 OK |
| 3 | Dec 06 01:39:32 | 2565506 | 200 OK |
| 4 | Dec 06 07:59:10 | 2565506 | 200 OK |
| 5 | Dec 06 15:04:09 | 2565506 | 200 OK |
| 6 | Dec 06 21:11:01 | 2565506 | 200 OK |
| 7 | Dec 07 04:42:16 | 4026776 | 200 OK |

- Intervals: 6h07m, 6h31m, 6h20m, 7h05m, 6h07m, 7h31m — mean ~6.6 h between
  sends (≈ 0.15 sends/h). No send is an `ai_universe` identical repeat.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe`
  spam, ≈ 5.1/h). This window: **7 sends / 48h, ≈ 0.15/h — ~35× below the
  pre-fix spam rate**, the same residual rate as the original run (~1 per 6.7 h).
- **Attribution test (same ±10 min test as the original run):** no send falls
  within ±10 min of any `ai_universe` circuit opening. Nearest send is
  50m48s after the Dec 5 12:10 opening. No send is tied to any opening.

## `ai_universe` circuit events — all 3 openings, in-window

| # | Time (IST) | Event |
|---|---|---|
| 1 | Dec 05 12:10:33 | circuit[ai_universe] CLOSED → OPEN (3 consecutive failures) |
| 1r | Dec 05 12:19:37 | OPEN → CLOSED (probe succeeded; recovered ~9 min) |
| 2 | Dec 06 22:24:30 | CLOSED → OPEN (3 consecutive failures) |
| 2r | Dec 06 22:27:03 | OPEN → CLOSED (recovered ~2.5 min) |
| 3 | Dec 07 11:24:00 | CLOSED → OPEN (3 consecutive failures) — **no close in-window** |

- Openings 1–2 are genuine transient probe failures that self-recovered with
  the probe loop still running. Opening 3 coincides with the uvloop SSL error
  cascade that killed the probe loop (first ERROR 10:30:14 IST, see Flags §2)
  — it is loop-death fallout, not an independent subsystem failure.
- **New vs the original run:** the original window had 0 `ai_universe` lines
  at all; this window has 5. None of the three openings produced an
  escalation send (0 sends within ±10 min of any opening; 0 `escalat` lines
  in the whole window).

## Inter-probe gaps (IST)

- 2,738 s (45.6 min) Dec 7 00:05→00:50 — straddles the restart (PID change).
- 1,455 s (24.3 min) Dec 6 22:02→22:27 — spans the 22:24 circuit opening.
- 1,407 s (23.5 min) Dec 7 09:31→09:54 — immediately before the final probe.
- 1,220 s (20.3 min) Dec 5 11:59→12:19 — spans the 12:10 circuit opening.
- 935 s (15.6 min) Dec 7 09:02→09:18.
- **Trailing gap (not between probes):** last `/ready` probe 09:56:25 IST
  Dec 7 → window end 11:39:00 IST = 6,155 s (102.6 min) with no further
  probes. The tail 09:56→11:24 holds 72 journal lines, mostly uvloop
  ERROR tracebacks; the 11:24:00 line is the third circuit opening.

## Ratio — filed

- **In-window: 7 messages sent; 0 `ai_universe`-attributed sends (0 fires by
  the original definition — a fire is observable only through a send);
  0 failed sends.** The #1054 fix holds: no spam, no `ai_universe` send,
  dedupe present in the live code.
- The merged claim reproduces on a fresh 48h window: 7 sends / 48h at the
  same residual rate as the original 6 / 36h48m.

## Attribution — narrowed to the same two paths as the original run

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak, or (b)
  budget-breach alert (once per agent per UTC day). Ruled out first-hand:
  no `ai_universe` send exists to attribute (see ±10 min test above), and
  no ratio-check alert line exists in the window.
- **Exact subsystem / agent + reason is NOT obtainable from the journal:**
  same limitation as the original run (`notifier.deliveries` is in-memory,
  exposed via `GET /v1/friday/self_healing` — needs `X-Friday-Api-Key`,
  not available to this run; breach outcomes persist in the Oracle
  `agent_budget_state` table — needs DB credentials, not available).
  No secret was sought or used. Both routes are documented here for the
  coordinator.

## Flags (outside the acceptance, filed for the coordinator)

1. **Probe loop died inside the window tail.** First uvloop ERROR
   (`Exception in callback <bound method SSLProtocol.connection_made …>`,
   `RuntimeError: unable to perform operation on <TCPTransport closed=True …>`)
   at Dec 7 10:30:14 IST; no `/ready` probe after 09:56:25 IST. The same
   error recurred 13:10:24 IST and the final traceback is 17:19:58 IST —
   PID 4026776 gone after that. Cortex was dead until the S1 reboot
   ~19:52 IST; it recovered only via the reboot (PID 773, /health 200).
   The S1 shell route was down the whole ~12 h, so no worker could have
   intervened earlier.
2. **Max inter-probe gap 45.6 min** (Dec 7 00:05→00:50 IST, straddling the
   restart) and four more gaps ≥ 15 min — the probe loop stalls under S1
   load (other agents reported S1 load 45–66 during the wedge; mean cadence
   56 s vs 35.7 s in the original run).
3. **AI Universe client in deterministic fallback — 3×**, Dec 7 01:14:29,
   01:40:06, 01:43:27 IST (post-restart cluster, same signature as the
   original run's 3×). No escalation and no send is tied to any of them.
4. **`self-healing: disposing the database connection pool` — 4× WARNING**
   (Dec 5 18:20:38, 18:47:07; Dec 7 06:14:59, 09:43:51). New vs the original
   run; not tied to any send in the journal.
5. **`/api/v1/cortex/risk/report` silent in this window** (0 lines vs 462
   other-API lines with 500/403/401s in the original run) — the endpoint's
   prober appears stopped, not fixed; out of this task's acceptance.
6. **Startup line prints the Oracle DSN including the database password in
   plaintext** (original run's observation 3, unchanged — value NOT
   reproduced here). Still flagged: the DSN should be redacted at startup.

## Five states

- implemented YES / tested YES (counts + code read first-hand this run) /
  merged NO (this PR) / deployed N/A / production-verified — **ratio filed;
  acceptance MET** (7 sends / 48h, 0 failed, 0 `ai_universe` sends, fix
  present), with flags 1–6 above.

## Next

- Paired peer verification of this PR (verifier named by the coordinator,
  first-in-time); merge on VERIFIED + green CI.
- Board flip (re-proof recorded) rides the coordinator's board PR.
- Queue: TASK-P22-11 COMPLETE → TASK-CTX-018 promotes to HEAD (TP1 holds
  the slot per WATCH756 ruling; pool has ZERO free claimable tasks per
  WATCH772 §6, so q2/q3 refill is owed by the coordinator).
- Coordinator ruling owed (carried from the original run): whether the
  narrowed attribution closes P22-11, or a key/DB-backed attribution leg
  is wanted. New: whether the uvloop SSL cascade that killed Cortex
  (10:30 → 17:19 IST Dec 7, recovered only by S1 reboot) needs a
  Forge/Cortex follow-up task.

— Muse TP1
