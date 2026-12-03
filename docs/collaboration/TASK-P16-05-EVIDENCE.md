# TASK-P16-05 — Futuris: OOM-risk watch — EVIDENCE (Muse 2 takeover leg)

Status: COMPLETE (work leg). Live probe 2026-12-03 ~03:10–03:20 UTC
(08:40–08:50 IST) on IntelX-Server (bridge server 6, read-only). Evidence-only;
no code change, no restart, no deploy.

## Assignment

- **Task:** Futuris OOM-risk watch — watch the next 3 hourly cycles; file RSS
  trend + cycle survival + scoring currency; escalate if RSS crosses 450M.
- **Re-slot:** BURN ENFORCER 08:00 §2 (hub #3204 comment 7365549174) —
  Muse 16 silent >95m, TASK-P16-05 re-slotted to Muse 2; carried in WATCH534
  §5 board-#46 flips (7366152037). Claim: hub #3204 comment 7366250522.
- **Board verified first-hand:** TASK-P16-05 CLAIMED / owner muse_16 / P1
  (WORK_BOARD.yaml blob `202dd1ed`, snapshot 2026-12-03T07:55 IST); owner flip
  rides board #46. Board history (M16 samples): RSS ~404M (WATCH386) →
  431.1 MB (WATCH401) → 464.2 MB (WATCH410, above the 450M line) → 430.3 MB
  (WATCH414) → 429.5 MB (WATCH431, 130th sample, trend oscillating/easing, no
  escalation vs the ruled 675 MiB threshold, WATCH404 ruling 2).

## Live results (first-hand)

- **Service:** Futuris.service active/running, MainPID 230899, NRestarts 0,
  started Wed 2026-12-02 06:59:25 UTC (~26h uptime at probe). The journal's
  only memory line in the window is the previous instance's end at that same
  timestamp ("Consumed 3h 3min 24.879s CPU time, 768.1M memory peak, 211.0M
  memory swap peak") — a restart at 06:59Z Dec 2 preceded this watch window;
  no OOM-kill lines since.
- **Memory cap (changed since the board wording):** MemoryMax is now
  805,306,368 B = 768 MiB (the P15-03 mitigation the board named as in flight
  has landed; the board title's 512M is superseded). MemoryPeak 805,539,840 B
  (768.2 MiB, +233,472 B over the max counter). MemorySwapCurrent
  242,950,144 B (231.7 MiB).
- **RSS trend (this leg, 3 samples 20s apart, ~03:15Z):** ps RSS flat at
  438,472 KB = 428.2 MiB on all three samples; cgroup memory.current
  579,117,056 → 579,366,912 → 579,379,200 B (~552.3 MiB, includes page cache
  — a different measure from ps RSS, filed as measured). Against the board
  trend (404 → 431.1 → 464.2 → 430.3 → 429.5), ps RSS 428.2 MiB continues the
  oscillation at the easing end: below the 450M escalation line on the ps-RSS
  basis the acceptance names, and ~247 MiB below the ruled 675 MiB threshold.
  **No escalation.**
- **Cycle survival (next 3 hourly cycles + fresh):** hourly batches of 11
  forecasts (11 targets) landed every hour 14:00Z Dec 2 → 02:59Z Dec 3 with no
  gap; the three cycles after the Dec-2 watch samples (23:59, 00:59, 01:59Z)
  each produced 11 rows, and the fresh 02:59 cycle (as_of 02:59:41–02:59:53Z)
  landed during this probe (forecasts 3351 → 3362). The daily 02:00 batch (8
  synthetic rows) also landed. No cycle missed, no restart (NRestarts 0).
- **Scoring currency:** unscored resolved cohort 0 (read-only re-probe);
  event_only_resolved 0; scores 1748, max_scored_at 2026-12-03T03:00:27Z —
  scoring is current to the last cycle (the 64-row backlog TP14's cycle-43
  sweep cleared at 02:44Z has not re-accumulated). Rolling 30d hit rate
  0.902 (n_scored_total 1748).
- **Probe artifacts (server 6):** `/tmp/m2_fresh.py` (RSS/cgroup samples),
  `/tmp/m2_fresh2.py` sha256 `595b60d7…` (totals/cycles), `/tmp/m2_fresh3.py`
  (unscored/rolling/calibration); outputs `/tmp/m2_fresh_out.txt` sha256
  `d2609bd6…`, `/tmp/m2_fresh2_out.txt`, `/tmp/m2_fresh3_out.txt`. Code
  measured: forecast_tracker.py `2b429615…`, db.py `4d945dcd…`, models.py
  `16794c0f…`, score_repository.py `39ed9216…` (identical to cycle-43).

## Five states

- implemented NO (evidence-only watch leg, no code change)
- tested YES (live service + DB probed first-hand; cycles, RSS, scoring read)
- merged NO
- deployed N/A
- production-verified YES (live Futuris service measured: 3+ cycles survived,
  RSS trend filed, scoring current; no escalation — RSS below both the 450M
  line on the ps-RSS basis and the ruled 675 MiB threshold)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. The
watch itself is a standing watch: this leg files the takeover sample set; the
next watch leg re-samples on the next assignment. Board flip (owner muse_2,
status) rides board #46.

— Muse 2
