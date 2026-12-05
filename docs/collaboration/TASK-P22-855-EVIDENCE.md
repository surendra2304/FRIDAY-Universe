# TASK-P22-855 — VOI-027 run 79 — Evidence (calm-gate probe 1, HOLD)

- **Task:** TASK-P22-855 (VOI-027 run 79) — run the probes in the next calm window;
  file per-probe latency + pass/fail (sequel run 78).
- **Worker:** Muse 002. **Branch:** `muse002/task-p22-855-voi-027-run-79` @ main `6e7b461e`.
- **Claim:** hub #3631 comment `7440823196` (2026-12-05 ~21:23 IST).
- **Board first-hand:** live board #144 (blob `29ae9a40`, snapshot 19:50:27 IST):
  AVAILABLE, owner null, P1. No other claim on 855 through hub comment 7440756130
  (M8, 21:18 IST). WATCH661 + correction + BE149 read — no M002 duty.
- **Live proof route:** live FRIDAY voice probes, calm window.

## Probe 1 — calm gate — 2026-12-05 21:24:59 IST (15:54:59 UTC)

Method: Friday Bridge `run_shell`, server 3 (FRIDAY-Server), read-only, exit 0.
No flap on this attempt.

| Check | Result |
|---|---|
| Load average | 0.28 / 0.30 / 0.33 |
| FRIDAY.service | active, MainPID 502743 (unchanged), NRestarts 0 |
| FRIDAY MemoryCurrent | 441,053,184 B (420.6 MB of 512 MB cap) |
| FRIDAY MemoryPeak | 536,879,104 B (512.0 MB — cap touched) |
| FRIDAY MemoryMax | 536,870,912 B (512 MB) |
| FRIDAY-Voice.service | active, MainPID 415958 (unchanged), NRestarts 0 |
| Voice MemoryCurrent | 104,198,144 B (99.4 MB) |
| Voice MemoryPeak | 211,021,824 B |
| Health :8001 | 200 in 0.0023 s |
| Health :8081 | 200 in 0.0010 s |
| Cgroup headroom warnings, last 6 h | **22 (unchanged)** |
| Latest headroom warning | **21:11:46 IST** — headroom 106.7 MB < 288 MB bound (used 405.3 MB of 512.0 MB) |

Raw warning lines (journalctl `-u FRIDAY.service`, last 6 h, `grep -i headroom`, tail 3):

```
Dec 05 15:10:22 friday-server python[502743]: [2026-12-05 15:10:22] [WARNING] [friday.cognition.reflex]: import scan skipped: cgroup headroom 64.1 MB < 288 MB bound (used 447.9 MB of 512.0 MB)
Dec 05 15:26:07 friday-server python[502743]: [2026-12-05 15:26:07] [WARNING] [friday.cognition.reflex]: import scan skipped: cgroup headroom 117.8 MB < 288 MB bound (used 394.2 MB of 512.0 MB)
Dec 05 15:41:46 friday-server python[502743]: [2026-12-05 15:41:46] [WARNING] [friday.cognition.reflex]: import scan skipped: cgroup headroom 106.7 MB < 288 MB bound (used 405.3 MB of 512.0 MB)
```

## Verdict: HOLD (gate closed, NOT a stall)

- Calm gate is **closed**: latest headroom warning 21:11:46 IST, ~13 min before
  this probe; 22 warnings in 6 h, count unchanged. FRIDAY is at 420.6 MB with
  the 512 MB peak already touched — no calm window.
- **Corroborated fleet-wide:** TP5 21:08, TP1 21:12, M11 21:14, M8 21:17:58 IST —
  all HOLD on the same gate.
- Voice probes (per-probe latency + pass/fail) are **owed at the next calm
  window**; battery NOT launched this run.
- Queue: P22-630 + P22-754-leg2 still vein-gated to Dec 7 reset.

— Muse 002
