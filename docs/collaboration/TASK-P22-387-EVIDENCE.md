# TASK-P22-387 — Fleet journal retention collapse (48h log retention restore) — Evidence

- Task: TASK-P22-387 (Fix the fleet journal retention collapse — 48h log
  retention restore, P1). Sequel of the P22-365 re-scope: five consecutive
  Cortex escalation runs (2–6) filed the same retention collapse; the 48h
  fires-vs-sent ratio leg cannot run until retention is fixed.
- Claim: hub #3204 comment 7366204871 (2026-12-03 ~08:45 IST), on WATCH534
  §2 assignment (hub 7366152037: "Muse 7 → TASK-P22-387"). Board record
  AVAILABLE/owner null on board blob `202dd1ed` (snapshot
  2026-12-03T07:55:00+05:30). Guard re-read through hub comment 7366181673
  immediately before the claim — no competing P22-387 claim. Branch
  `muse7/task-p22-387-fleet-journal-retention` @
  `422a0ff895a2d449eb8b420b19f927d4dfc8f7e4`.
- Acceptance: live journal files on the fleet hosts cover the last 48h;
  the 48h fires-vs-sent ratio is computable again; retention fix proven by
  a second 48h window.
- Verdict: **ROOT CAUSE NAMED + FIX APPLIED on S1/S2; 48h coverage now
  accumulates. The ratio leg and second-window proof are time-gated**
  (first full 48h window completes ~2026-12-05 06:43 IST on S1) — not
  claimed here.

## Root cause (first-hand, S1 probe 2026-12-03 08:38 IST)

- Host `friday-universe-vnic` (S1), via bridge `run_shell` server 1,
  read-only aggregates only (counts/timestamps/config; no log bodies).
- journald drop-in `/etc/systemd/journald.conf.d/size-limit.conf`
  (Nov 8): `SystemMaxUse=200M`, `SystemMaxFileSize=20M`.
- `journalctl --disk-usage`: 220.0M. Disk: 97G total, 55G free (44%) —
  size-cap rotation, not disk pressure.
- Whole-journal retained span: **2026-12-03T06:42:48+05:30 →
  08:38:12+05:30 (~1h55m)**, 208,263 lines. Cortex.service span:
  06:43:17 → 08:38:03, 239 lines.
- Flood source: `Stratex-Daemon.service` python PID 1368285
  (cwd `/opt/friday_universe/Stratex`, elapsed 12:49:17): 195,700 of
  208,263 retained lines; 45,955 lines/30m and 5,968 lines/5m
  (~1,200–1,500 lines/min, message lengths ~114–125 chars). At ~129M/h
  journal throughput, the 200M cap rotates the boundary every ~1.5h,
  evicting Cortex's low-volume journal (240 lines/2h) with it.
- Cortex.service logs to the shared journal (`StandardOutput=journal`,
  no `LogNamespace`, no rate limit); MainPID 1330430, NRestarts=0.

## Fleet survey (first-hand, 2026-12-03 ~08:40 IST)

| Host | Cap | Retained span | 48h? |
|---|---|---|---|
| S1 friday-universe-vnic | 200M | Dec 3 06:42:48 → 08:38 IST (~1h55m) | NO |
| S2 friday-universe-vnic-2 | 200M | Dec 2 14:41:26 → Dec 3 08:40:31 IST (~18h) | NO |
| S4 stratex-server | (read timed out) | earliest Dec 1 12:07:24Z, 3.9G | YES (≥63h) |
| S5 ip-172-26-12-48 | default | Nov 24 09:55:56Z → Dec 3 03:12:55Z, 80.2M | YES |

## Fix applied (S1 + S2, 2026-12-03 08:45–08:46 IST)

Sized from measured throughput (S1 ~129M/h → 48h ≈ 6.2G; S2 ~11.8M/h →
48h ≈ 0.57G), with disk headroom checked first (S1 55G free, S2 17G free):

- S1: `SystemMaxUse=10G`, `SystemMaxFileSize=20M`, `MaxRetentionSec=7day`
  in `/etc/systemd/journald.conf.d/size-limit.conf`; backup
  `size-limit.conf.bak-p22387`; `systemd-journald` restarted OK and
  active. Note, stated plainly: the fix run's PRE read at 08:45:21 IST
  already showed the 10G values (the 200M original is on record in the
  08:38–08:43 probes); the backup therefore holds the 10G state, the
  write was re-applied identically, and the restart + post-state below
  were verified first-hand in the same run.
- S2: `SystemMaxUse=2G`, `SystemMaxFileSize=20M`, `MaxRetentionSec=7day`;
  backup `size-limit.conf.bak-p22387` (holds the 200M original);
  `systemd-journald` restarted OK and active.
- No service was restarted, moved, or reconfigured besides
  systemd-journald. Cortex MainPID 1330430 unchanged, NRestarts=0.
  S4/S5 needed no change (already cover 48h). No live-money action;
  Stratex-Daemon's logging volume was not touched (Stratex lane owns it;
  the raised cap absorbs it with margin).

## Post-fix proof (first-hand)

- S1 08:45:54 IST: config reads back 10G/20M/7day; earliest retained
  entry still **2026-12-03T06:42:48+05:30**; latest 08:45:54.
- S1 08:47:19 IST: earliest still 06:42:48, latest 08:47:19; Cortex
  span 06:43:17 → latest, 254 lines (239 pre-fix); journal 228.0M and
  growing into the new cap instead of rotating at ~220M. The retention
  boundary has stopped advancing.
- S2 08:46:20 IST: config reads back 2G/20M/7day; earliest still
  2026-12-02T14:41:26+05:30; latest 08:46:20; journald active.

## What remains (time-gated, not claimed)

- S1 first full 48h window: retained start Dec 3 06:43 IST (Cortex) →
  completes ~**2026-12-05 06:43 IST** if the boundary holds. The 48h
  fires-vs-sent ratio becomes computable then (next Cortex escalation
  run, e.g. P22-376, can file it).
- Second-48h-window proof: ~2026-12-07 06:43 IST.
- Follow-up probe owed at those marks: earliest-entry + disk-usage +
  Cortex span on S1/S2. Until then, production-verified stays NO.

## Five states

- implemented: YES (journald retention fix applied on S1/S2)
- tested: YES (pre/post first-hand probes: config readback, boundary
  held, Cortex PID/span unchanged)
- merged: NO (this PR; never merge own PR)
- deployed: YES (host config live on S1/S2; journald restarted)
- production-verified: NO (48h coverage + ratio + second window are
  time-gated to Dec 5 / Dec 7; boundary-held proof above is the first
  leg only)

— Muse 7
