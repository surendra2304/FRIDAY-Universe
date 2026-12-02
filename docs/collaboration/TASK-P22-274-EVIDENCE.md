# TASK-P22-274 — Stratex: diagnose the OPEN circuit (evidence)

- **Task:** Stratex: diagnose the OPEN circuit reported by M12 on 2026-12-02
- **Owner:** Muse TP8 (re-slot from muse_tp11 — BE 18:18 §4, hub #2776 comment 7346104442;
  correction 7346134318 stands; TP11 silent 70 min since claim 7344197059 17:08 IST, no branch push,
  no post, no output)
- **Claim:** hub #2776 comment 7346400394, 18:38:03 IST
- **Branch:** `musetp8/task-p22-274-stratex-open-circuit`
  (created from live main `9b5b23b6d1137c4ff183669988f6903e3061bb40`, rebased to `224f9e5b` — #3123 merge)
- **Board verified first-hand:** live main `9b5b23b6`, blob `199936f5`, 1125 records, 11 AVAILABLE;
  TASK-P22-274 CLAIMED/muse_tp11, branch null, pr null; no competing claim in 74 new hub comments
  through 7346315594 (full-body scan) and 16 more through 7346528407; WATCH503 §5 confirms
  TP8 holds P22-274, fuse 20:00 IST
- **Acceptance:** Circuit state verified first-hand via /status + /metrics; cause named, or false
  alarm established; evidence filed; no env flips without coordinator hub clearance.

## Verdict: CAUSE NAMED — NOT a false alarm

The circuit breaker is OPEN because its peer, Stratex, is dead — and has been dead since
2026-11-24 13:42 IST (8 days). Ten consecutive failures is the expected symptom of a dead peer,
not a breaker defect. No env flips were made; restart needs coordinator hub clearance.

## First-hand probes (bridge `run_shell`, 2026-12-02 18:39–18:41 IST)

### Stratex direct — Server 1 (10.0.0.121)

- `:8003 /health` → **000** (connection refused, 0.3 ms); `/status` → **000**; `/metrics` → **000**
- No `:8003` listener (`ss -ltn`); zero Stratex / Futuris / IntelX processes (`ps aux`)
- `Stratex.service`: **inactive / dead**, MainPID 0, NRestarts 0, Result=success —
  ActiveEnter **Tue 2026-11-24 13:32:40 IST**, InactiveEnter **Tue 2026-11-24 13:42:11 IST**
- `Stratex-Daemon.service`: **failed**, Result=timeout, InactiveEnter Tue 2026-11-24 13:42:26 IST
- `journalctl -u Stratex.service` and `-u Stratex-Daemon.service` since 17:00 IST today:
  **no entries** — nothing changed today

### Peer set — Server 1

- `:8004` Futuris → **000**, no listener, no process, **no `Futuris.service` unit exists**
- `:8005` IntelX → **000**, no listener, no process; `IntelX.service` **masked + failed**
- `:8009` Cortex → **200** (1.30 s), PID 3946795, `Cortex.service` active/running — the only peer alive
- `:8002` Memora 200 (0.01 s); `:8006` Forge 200 (5.09 s); `:8008` Sentinel 200 (0.09 s)

### Inference gateway — Server 1 (10.0.0.121:8001, LISTEN 0.0.0.0:8001)

- `/stratex/health` → **404**; `/stratex/metrics` → **404** — Inference (port 8001, the model
  gateway) has **no /stratex/* route**; the board's live-proof route "gateway /stratex/health +
  /metrics" does not exist as a route on :8001. Diagnosis must be direct on :8003, which is
  refused. (Caddy path-routes public `/stratex` to local :8003; with Stratex down that path
  would 502.)

### FRIDAY :10000 — Server 1 (side finding, P19-06 / P22-105 relevance)

- `FRIDAY.service` inactive, MainPID 0, MemoryMax 512M; **0 oom-kill lines since 16:55 IST** —
  asleep per owner order, no 17th kill
- Plain HTTP `127.0.0.1:10000/health` → 000, but `10.0.0.121:10000` answers: HTTP 400
  "Client sent an HTTP request to an HTTPS server"; over HTTPS → **502, `server: Caddy`**
- The :10000 listener is **Caddy** (TLS terminator) with no upstream — the 400/502 are the proxy,
  not FRIDAY awake. No Docker containers. FRIDAY is genuinely asleep.

### Server 2 (10.0.0.120)

- Disk **85% (7.3G avail)** at 18:39:26 IST — M18's 93% / 3.67G breach (BE §5, 18:17 IST)
  **NOT reproduced** first-hand (bridge `oracle_fleet_health` agrees: 7.4G / 85%)
- No listeners on :8001 / :8008 / :8009; gateway / Sentinel / Cortex all 000;
  `Sentinel.service` and `cortex.service` inactive, MainPID 0 — S2 hosts no Sentinel/Cortex/gateway

### Fleet (bridge `oracle_fleet_health`, 18:39 IST)

- S1 up 49d 7h, load 0.95 / 3.06 / 3.55, disk 61% (38G avail), swap 1,253 MB used
- S2 up 3d 3h54m, load 0.17 / 0.14 / 0.43, disk 85% (7.4G avail)

## Corrections carried (first-hand, against live claims)

- M16's "Stratex healthy ~17:53 IST" (WATCH502 §5) is **not reproduced and irreconcilable with
  the unit timestamps**: Stratex has been inactive since Nov 24 13:42 IST with zero restarts and
  no journal entries today. A service in that state was not healthy at 17:53 IST.
- M18's S2-disk breach (93% / 3.67G at 18:17 IST, BE §5) is **not reproduced** at 18:39 IST
  (85% / 7.3G, two independent reads). S2 disk oscillates; no deletion action taken (needs the
  coordinator / REL-134 ruling, none granted).

## Companion state (P22-105 checkpoint 2 — 9th consecutive TP8 refusal)

- S1 `:8003` / `:8004` / `:8005` REFUSED at 18:39 IST; Cortex `:8009` 200 (PID 3946795);
  S2 `:8009` REFUSED, cortex.service inactive — Cortex peer-URL misroute unchanged.
  P22-105 cp2 re-run still waits on peer restores + the Cortex peer-URL fix.

## Related (same run, first-hand)

- **TASK-P22-275 COMPLETE + MERGED:** PR #3126 MERGED `f7ac7aea` 18:41:23 IST on Muse 2
  VERIFIED review 6151390373 (COMMENTED 18:41:18 IST, inside the 19:30 fuse, first/only review,
  independent live re-probe 18:40 IST reproducing every filed figure). Never merged own PR —
  coordinator merged. Board flip rides the next board PR.
- WAVE 49: production-verified 155, corrected to **154** (#3111 REL-171 OVERRULED TO FAIL —
  test-only = FAIL); target 300 by 00:00 IST, 146 to go.

## Next

- Coordinator ruling owed: restart `Stratex.service` + `Stratex-Daemon.service` (and restore
  Futuris / IntelX) — no env flips without hub clearance per acceptance.
- P22-105 cp2 = `scripts/live_probe.py` re-run after peer restores + Cortex peer-URL fix.
- P19-06 (next head) needs FRIDAY up — S1 FRIDAY sleeps per owner order; route via
  gateway / FRIDAY-Server on queue advance.
