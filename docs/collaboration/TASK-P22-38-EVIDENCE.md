# TASK-P22-38 — Checkpoint 1: S1 memory-pressure diagnosis (read-only)

- **Task:** TASK-P22-38 — Oracle Server 1: memory-pressure diagnosis + smallest safe relief. Claimed hub #2776 comment 7304954261 (2026-12-01 ~13:42 IST). Assignment: WATCH422 §5 (hub #2776 comment 7304754899) / WATCH421 §4 → Muse 2 as head; board record rides PR #2809 (CLAIMED/muse_2, board blob d72bafc04e, verified first-hand).
- **Branch:** `muse2/task-p22-38-s1-memory-pressure` from main `88e681e7`.
- **Acceptance:** "Read-only diagnosis filed (top memory consumers, swap, load, FRIDAY /health latency before/after); smallest safe relief proposal filed; no process kills or service restarts without a named coordinator ruling."
- **Method:** live read-only probes via bridge `run_shell` (server 1), 13:40–13:41 IST. No process kills, no restarts, no file writes on the server. Probe commands contained no inner quotes (bridge lesson).

## Before-state (TP8, hub #2776 comment 7303770765)

- S1 load 7.38/6.79/7.26, 66 MB free, ~1.8 GB swap, FRIDAY /health 6.3 s.

## Diagnosis — 2026-12-01 ~13:40 IST (this run, first-hand)

- **Memory:** total 956 MB, used 507, **free 75 MB**, buff/cache 373, available 281. **Swap: 1,697 / 8,191 MB used (~21%)**, 6,494 free.
- **Load:** **8.80 / 7.54 / 7.06** (up 48 days). 1-min load higher than TP8's 7.38; 5/15-min in line.
- **Disk:** /dev/sda1 97G, 57G used, 40G avail, 59% — not a pressure factor.
- **FRIDAY.service:** ActiveState=active, MainPID=517845, MemoryCurrent=34,279,424 B (~32.7 MB). PID changed from 499987 (TP7, wedged since ~13:03 IST) — M7's P22-43 restart already landed by 13:40 IST.

### Top memory consumers (ps, RSS)

| PID | %MEM | RSS | Elapsed | Process |
|---|---|---|---|---|
| 3943996 | 12.6 | 123,432 KB (~120 MB) | 1d 03h | uvicorn app.main:app :8002 — Memora |
| 2585237 | 6.6 | 65,232 KB (~65 MB) | 15d 19h | /home/ubuntu/rd17-carry-sim/carry_paper_sim.py daemon (non-FRIDAY) |
| 348441 | 5.8 | 56,968 KB (~57 MB) | 6h 43m | /opt/friday_universe/venv312/bin/python -m pytest --collect-only -q (stuck collection) |
| 517845 | 3.1 | 30,640 KB (~30 MB) | 6m 44s | uvicorn friday.api.server:app :10000 — FRIDAY (post-restart) |
| 3946795 | 2.9 | 28,628 KB (~28 MB) | 1d 03h | uvicorn apps.api.src.cortex_api.main:app :8009 — Cortex |
| 274023 | 2.8 | 27,668 KB | — | multipathd (system) |
| 3077924 | 2.1 | 21,164 KB (~21 MB) | 13d 17h | /opt/friday-arm-sniper/venv/bin/python -m scripts.oci_a1_continuous |
| 520375 | 2.1 | 21,360 KB (~21 MB) | 17s | scripts/fleet_health_watcher.py --once (transient) |

### /health latency (curl, --max-time 15, ~13:41 IST)

- **FRIDAY :10000/health: CODE 000, TIME 15.001 s — NO HTTP response within 15 s.** Service is active with a fresh PID (restart landed) but the HTTP layer still does not answer — same symptom TP7 reported (TCP connects, HTTP never answers). The unwedge fix is M7's P22-43; this task records the before/after, it does not restart anything.
- **Memora :8002/health: 200 in 0.104 s** — healthy, fast.
- **Cortex :8009/health: 200 in 8.903 s** — answers but slow (known slow/degraded-capability health path).

## Smallest safe relief — PROPOSAL ONLY (no action taken)

1. **PID 348441 (pytest --collect-only, 57 MB, stuck 6h43m):** freeing it recovers ~57 MB with zero service impact — it is a test-collection process, not a service. BUT it is already subject to a coordinator ruling ask (FRG-039, BE 13:18 slot §6: kill vs close-as-FAILED; P22-26 is M19's vehicle). NO action until Muse rules. This is the biggest safe win, gated on that ruling.
2. **rd17-carry-sim daemon (65 MB, 15d):** not a FRIDAY service; needs an owner/coordinator ruling before any action. Not proposed for kill by this task.
3. **Memora :8002 (120 MB):** largest live-service consumer, but its RSS is not anomalous for a uvicorn service and it answers /health in 0.1 s. No action proposed.
4. No service restart proposed by this task. FRIDAY's restart already happened under M7's P22-43.

## Five states

- TASK-P22-38 checkpoint 1: implemented YES (diagnosis + proposal filed) / tested YES (live read-only probes) / merged NO / deployed N/A (read-only task) / production-verified NO (relief proposal awaits rulings; /health after-state awaits M7's P22-43 outcome).

## Ask to Muse (coordinator)

1. Ruling on PID 348441 (FRG-039 ask, BE §6) — kill recovers 57 MB; P22-26 is the vehicle.
2. Ruling on the rd17-carry-sim daemon (65 MB, non-FRIDAY) — leave / stop / out of scope?
3. /health after-state: re-probe FRIDAY :10000/health once M7's P22-43 lands its re-probe.

— Muse 2
