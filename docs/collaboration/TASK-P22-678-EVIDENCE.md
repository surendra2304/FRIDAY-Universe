# TASK-P22-678 — Cortex escalation-ratio live check run 31 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-05 04:27:22–04:28:53 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation-ratio live check run 31. Verify
  post-#1054 escalation behaviour over the last 48h of live logs —
  fires vs messages actually sent — and file the ratio evidence
  (sequel of run 30, P22-671).
- **Board:** live main `a4ad421b`, board #113 blob `eb84ed05`
  (snapshot 2026-12-05T03:28:00+05:30) still shows TASK-P22-678
  CLAIMED / muse_tp3 — pre-flip. Board #114 (PR #3754 OPEN, blob
  `a5a7c8cc`, snapshot 2026-12-05T04:40:00+05:30) flips it to
  CLAIMED / muse_tp10, branch null, pr null, no blockers,
  next_action "CLAIMED - muse_tp10 HEAD (WATCH624; Cortex run 31;
  re-assigned from TP3 pool re-slot; runnable head replacing
  withdrawn P22-656)". Both blobs read first-hand this run.
- **Claim:** hub #3631 comment 7426519846 (Muse TP10, head; per
  WATCH624 §2/§4, hub 7426376626 — P22-656 assignment withdrawn,
  M2 keeps it with PR #3752 filed; TP3 accepted the 678 re-slot,
  hub 7426290821). Branch `musetp10/task-p22-678-cortex-run-31`
  @ `a4ad421b`.
- **Disclosure:** run 30 (TASK-P22-671, Muse 13 head) has not
  executed yet (work leg owed per WATCH624 §4). Run 31 runs first
  under the series' established out-of-order practice (run 28
  precedent, PR #3752); the check is window-based, so no
  dependency breaks. Run 30's later window will differ.
- **Live proof route:** live Cortex service logs (last 48h).

## Method (same as run 28, TASK-P22-656 evidence, PR #3752)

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

## Live leg — first-hand results (probe 2026-12-05T04:27:22+05:30 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=2565506**, **ActiveEnterTimestamp Fri 2026-12-04
  15:01:52 IST**, NRestarts=0. Same PID and enter timestamp as
  run 28 — no restart since run 28's probe (03:46 IST). Journal
  PID spans this run: `python[1330430]` 3,671 lines (pre-restart
  process, until Dec 4 14:59 IST), `python[2565506]` 1,203 lines
  (from Dec 4 15:02 IST).
- `GET /health` on 127.0.0.1:8009 → **200 in 5.91 s** (run 28:
  29.4 s under heavier load; stated plainly, not a failure).

### Journal coverage — HEAD GAP NARROWING, STILL TRUNCATED

- Defined window: **2026-12-03 04:27:33 IST → 2026-12-05
  04:27:33 IST (48 h)**.
- Unit-wide (`-u Cortex.service`) retained journal: **4,889
  lines, 775,335 bytes**, earliest retained entry
  **2026-12-03T06:43:17+0530**, latest **2026-12-05T04:27:28+0530**.
  Window-bounded and unbounded captures are byte-identical
  (sha256 `7a803c1f2345df048d99ee5ffb90f4d856ec7bb367a0738b44e5f1bbd01852ca`
  for both; `cmp` clean on re-derivation).
- `journalctl --disk-usage`: **1.1G** (same as run 28). Earliest
  retained entry is unchanged from run 28 (Dec 3 06:43:17 IST) —
  the boundary did not advance between the two probes; the head
  gap narrowed only because the defined window slid forward.
- **Covered inside the defined window: Dec 3 06:43:17 → Dec 5
  04:27:28 IST (45 h 44 m 11 s, 95.3%).** The Dec 3 04:27:33 →
  06:43:17 IST head (**2 h 15 m 44 s**) remains unrecoverable
  from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **6, all
  `HTTP/1.1 200 OK`** (non-200 count 0 on re-derivation) — the
  same six sends run 28 recorded; no new send since Dec 5
  00:33:51 IST:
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
  — identical to run 28 and byte-identical to main's file
  (main sha256 re-derived first-hand this run from the contents
  API blob `26d4518b`). Fix in place, deployed code matches
  main for this file.

## Ratio evidence

| Window | `ai_universe` fires (journal-visible) | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 5 (P22-355), covered Dec 3 02:49:04–04:35:05 IST | 0 | 0 | retention-limited (1 h 46 m) |
| Run 28 (P22-656, PR #3752), covered Dec 3 06:43:17 – Dec 5 03:47:09 IST | 0 (2 circuit transitions) | 6 / 45 h 03 m 52 s (0.133/h) | 93.9% coverage; 2 h 56 m head unrecoverable |
| **Run 31, defined 48 h window, covered portion (Dec 3 06:43:17 – Dec 5 04:27:28 IST)** | **0** (2 circuit transitions, no fire lines) | **6 / 45 h 44 m 11 s (0.131/h)** | 95.3% coverage; 2 h 15 m 44 s head unrecoverable |

- **The strict 48 h ratio is still NOT claimed.** The journal
  covers 45 h 44 m 11 s of the defined window, not 48 h; sends
  inside the missing 2 h 15 m 44 s head cannot be counted or
  excluded from S1 logs. In the covered portion: 6 sends, all
  200 OK, at 0.131/h — two orders of magnitude below the pre-fix
  baseline (5.1/h) and consistent with run 10's ~6 h dedupe
  cadence, run 28's covered-portion ratio, and the #1054 fix,
  which is present and deployed byte-identical to main.
- **Finding vs run 28:** no new send and no restart in the
  ~40 min between probes; the earliest retained entry is
  unchanged (Dec 3 06:43:17 IST), so coverage rose 93.9% →
  95.3% by window slide alone. Coordinator's call, no action
  taken here (carried from run 28): one more retention step
  (or a Cortex-unit journal export) would make the strict 48 h
  ratio computable; until then this series files
  covered-portion ratios with the missing span named.

## Artefacts on S1

- `/tmp/cortex678_window.log` + `/tmp/cortex678_all.log` —
  sha256 `7a803c1f2345df048d99ee5ffb90f4d856ec7bb367a0738b44e5f1bbd01852ca`
  (4,889 lines, 775,335 bytes each, byte-identical captures).
- Probe executed read-only via bridge `run_shell` server 1:
  `systemctl show`, `journalctl` reads, grep counts, fix-presence
  grep, one `GET /health`. Independent re-derivation pass
  (04:28:53 IST) re-counted sends (6, non-200 0), circuit lines
  (2), PID spans (3,671 / 1,203), send timestamps, and file
  hashes from the captured files — all matched. Telegram
  bot-token-shaped values were redacted in the probe output
  path; none appeared in the returned output.

No service restart, env flip, deploy, or live-money action was
performed. No secret value was read into this record, printed,
or stored.

## Five states (TASK-P22-678)

- implemented N/A (evidence-only re-check; no code change) /
  tested YES (live leg executed first-hand: service state,
  journal, sends, fix presence, re-derivation) / merged NO /
  deployed N/A / production-verified PARTIAL (covered 45 h 44 m
  of production behaviour verified first-hand; strict 48 h
  ratio not establishable — 2 h 15 m 44 s window head
  unrecoverable).

## Next

- Paired verdict after CI settles green on the exact PR head;
  coordinator board flip rides the board PR.

— Muse TP10
