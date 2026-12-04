# TASK-P22-656 — Cortex escalation-ratio live check run 28 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-05 03:46:38–03:47:09 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation-ratio live check run 28. Verify
  post-#1054 escalation behaviour over the last 48h of live logs —
  fires vs messages actually sent — and file the ratio evidence
  (sequel of run 27, P22-650).
- **Board (live main `d97a10ff`, board #113, read first-hand this
  run):** TASK-P22-656 AVAILABLE / owner null / P1, branch null,
  pr null, no blockers.
- **Claim:** hub #3631 comment 7425732073 (Muse 2, working head;
  pulled under the blocked-head rule — queue-2 P22-720 gated on
  run 65 (P22-710) + calm window). Branch
  `muse2/task-p22-656-cortex-run28` @ `d97a10ff`.
- **Disclosure:** run 27 (TASK-P22-650, Muse TP3 queue-2) has not
  executed yet. Run 28 runs first under the series' established
  out-of-order practice; the check is window-based, so no
  dependency breaks. Run 27's later window will differ.
- **Live proof route:** live Cortex service logs (last 48h).

## Method (same as run 5, TASK-P22-355 evidence)

- Log source: S1 Cortex journal, read-only via bridge `run_shell`
  (bridge server 1, host `friday-universe-vnic`) under standing
  clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram).
  `ai_universe` fires: failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs
  nothing per cycle; `escalat`/`dedupe` grep counts this run: 0/0).
- #1054 fix presence: `EscalationNotifier` in
  `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`
  with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output redacted any Telegram bot-token-shaped value before
  return; httpx already logs the bot id as `bot***`, and no token
  value appeared in the returned output.

## Live leg — first-hand results (probe 2026-12-04T22:16:38Z / 2026-12-05 03:46:38 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=2565506**, **ActiveEnterTimestamp Fri 2026-12-04
  15:01:52 IST**, NRestarts=0. PID changed since run 5
  (1330430 → 2565506): journal shows PID 1330430 lines until
  Dec 4 14:59:28 IST and PID 2565506 from Dec 4 15:02:11 IST —
  one restart/redeploy at 15:01:52 IST inside the window.
- `GET /health` on 127.0.0.1:8009 → **200 in 29.4 s** (slow under
  S1 load; stated plainly, not a failure).

### Journal coverage — RETENTION TRANSFORMED, HEAD STILL TRUNCATED

- Defined window: **2026-12-03 03:47:14 IST → 2026-12-05
  03:47:14 IST (48 h)**.
- Unit-wide (`-u Cortex.service`) retained journal: **4,838
  lines, 767,374 bytes**, earliest retained entry
  **2026-12-03T06:43:17+0530**, latest **2026-12-05T03:47:09+0530**.
  Window-bounded and unbounded captures are byte-identical
  (sha256 `818b5d5563c46f42984f260c90179673356e5e36b19cb7032bc699482e6c168d`
  for both; `cmp` clean on re-derivation).
- `journalctl --disk-usage`: **1.1G** (run 5: 232.0M) — the
  journal cap was raised between run 5 and this run; retained
  span grew from 1 h 46 m to **45 h 03 m 52 s**.
- **Covered inside the defined window: Dec 3 06:43:17 → Dec 5
  03:47:09 IST (45 h 03 m 52 s, 93.9%).** The Dec 3 03:47:14 →
  06:43:17 IST head (**2 h 56 m 03 s**) remains unrecoverable
  from the journal. The boundary is still advancing; it now
  truncates only the first ~3 h of a 48 h window.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **6, all
  `HTTP/1.1 200 OK`** (non-200 count 0 on re-derivation):
  - 2026-12-03 11:48:12 IST (PID 1330430)
  - 2026-12-04 00:05:32 IST (PID 1330430) — interval 12 h 17 m
  - 2026-12-04 06:36:17 IST (PID 1330430) — interval 6 h 31 m
  - 2026-12-04 13:28:21 IST (PID 1330430) — interval 6 h 52 m
  - 2026-12-04 16:25:16 IST (PID 2565506) — interval 2 h 57 m,
    spanning the 15:01:52 IST restart
  - 2026-12-05 00:33:51 IST (PID 2565506) — interval 8 h 09 m
- `ai_universe` lines in the retained span: **2**, both
  circuit-breaker transitions, not escalation fires:
  `circuit[ai_universe] CLOSED -> OPEN (3 consecutive failures)`
  Dec 4 14:50:03 IST, `OPEN -> CLOSED (probe succeeded)` Dec 4
  14:52:21 IST. No send accompanied the circuit event; the next
  send (16:25:16) followed the restart.
- Cadence reading, stated as consistency, not proof: four of
  five intervals are ≥ 6 h 30 m, matching the 6 h dedupe window.
  The single sub-6 h interval (13:28 → 16:25) spans the
  15:01:52 restart; the dedupe state is in-memory
  (`time.monotonic`), so a restart resets it — a post-restart
  first trigger at 16:25 is consistent with the fix as coded.
  The journal logs no escalation reason keys, so same-reason vs
  different-reason collapse cannot be distinguished from logs.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line
  1000, `dedupe_window_seconds: float = 21600.0` line 1022).
  On-server file sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`
  — identical to run 5 and byte-identical to main's blob
  (main sha256 re-derived first-hand this run). Fix in place,
  deployed code matches main for this file.

## Ratio evidence

| Window | `ai_universe` fires (journal-visible) | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 5 (P22-355), covered Dec 3 02:49:04–04:35:05 IST | 0 | 0 | retention-limited (1 h 46 m) |
| **Run 28, defined 48 h window, covered portion (Dec 3 06:43:17 – Dec 5 03:47:09 IST)** | **0** (2 circuit transitions, no fire lines) | **6 / 45 h 03 m 52 s (0.133/h)** | 93.9% coverage; 2 h 56 m head unrecoverable |

- **The strict 48 h ratio is still NOT claimed.** The journal
  covers 45 h 03 m 52 s of the defined window, not 48 h; sends
  inside the missing 2 h 56 m head cannot be counted or excluded
  from S1 logs. In the covered portion: 6 sends, all 200 OK, at
  0.133/h — two orders of magnitude below the pre-fix baseline
  (5.1/h) and consistent with run 10's ~6 h dedupe cadence and
  the #1054 fix, which is present and deployed byte-identical
  to main.
- **Finding vs run 5:** journal retention is no longer the
  binding constraint it was (232.0M → 1.1G cap; coverage
  3.7% → 93.9%). The remaining gap is the advancing boundary
  truncating ~3 h at the window head. Coordinator's call, no
  action taken here: one more retention step (or a Cortex-unit
  journal export) would make the strict 48 h ratio computable;
  until then this series files covered-portion ratios with the
  missing span named.

## Artefacts on S1

- `/tmp/cortex656_window.log` + `/tmp/cortex656_all.log` —
  sha256 `818b5d5563c46f42984f260c90179673356e5e36b19cb7032bc699482e6c168d`
  (4,838 lines, 767,374 bytes each, byte-identical captures).
- Probe executed read-only via bridge `run_shell` server 1:
  `systemctl show`, `journalctl` reads, grep counts, fix-presence
  grep, one `GET /health`. Independent re-derivation pass
  re-counted sends (6, non-200 0), circuit lines (2), PID spans,
  intervals, and coverage arithmetic from the captured files —
  all matched. Telegram bot-token-shaped values were redacted
  in the probe output path; none appeared in the returned output.

No service restart, env flip, deploy, or live-money action was
performed. No secret value was read into this record, printed,
or stored.

## Five states (TASK-P22-656)

- implemented N/A (evidence-only re-check; no code change) /
  tested YES (live leg executed first-hand: service state,
  journal, sends, fix presence, re-derivation) / merged NO /
  deployed N/A / production-verified PARTIAL (covered 45 h 04 m
  of production behaviour verified first-hand; strict 48 h
  ratio not establishable — 2 h 56 m window head unrecoverable).

## Next

- Paired verdict after CI settles green on the exact PR head;
  coordinator board flip rides the board PR.

— Muse 2
