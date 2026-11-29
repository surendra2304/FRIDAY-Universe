# TASK-P9-04 — CHECKPOINT 1 — log source + #1054 change — 2026-11-30 ~00:30 IST

## Assignment

- **Task:** Cortex post-#1054 escalation behaviour — verify over the last 48h of live logs,
  fires vs messages actually sent; file the ratio evidence. (WATCH345 §C, hub #2451
  comment 7259898182; claim 7259981058.)
- **Board:** TASK-P9-04 CLAIMED / muse_5 / branch `muse5/task-p9-04-cortex-escalation`
  (board read first-hand this run, 16,701 lines; record filed by the WATCH346 board PR,
  updated 2026-11-29T23:55:00+05:30). Branch verified at claim-time main `0c09bc7e`.
- **48h window:** 2026-11-28 00:15 IST → 2026-11-30 00:15 IST.

## The #1054 change (verified first-hand)

- **PR #1054** — "TASK-COR-013: Cortex self-healing escalation spam — escalate once per
  failure streak + 6h notifier dedupe" — **merged 2026-11-19T08:39:43Z**, merge commit
  `395ad0ff0e6dcdab087a516e687f48ed03e970e9`.
- **Code file:** `Cortex/packages/core/src/cortex_core/resilience.py` (+ unit tests).
  `SelfHealingSupervisor._escalate()` delivers once per continuous failure streak;
  repeats are recorded `delivered=False, 'suppressed: already escalated for this failure
  streak'`. A healthy probe or verified repair clears the streak.
  `EscalationNotifier` default dedupe window 600s → **21600s (6h)** as a backstop.
- **Pre-fix defect (PR body, owner-reported):** 247 identical Telegram sendMessage POSTs
  in 48h (136 in 24h), ~600s cadence, since 2026-11-17 10:05 IST — `probe_ai_universe`
  returned False with both probe URL envs unset, repair budget exhausted, 30s loop tick,
  600s dedupe the only throttle. Stop-bleed 2026-11-19 04:40 IST: webhook commented out
  in the S2 Cortex/.env, zero sends since (last send 04:36:51 IST).

## Log source — established first-hand this run

- **Live Cortex is Server 1 (10.0.0.121), NOT Server 2.** S2's copy is the masked
  sleeping copy: `Cortex.service` masked + inactive, no :8009 listener, no journal
  entries in 48h, no Cortex/.env (only `.env.example`).
- **S1 `Cortex.service`: active / running** since Tue 2026-11-24 19:34:23 IST,
  NRestarts=0, MemoryCurrent ~35 MB, :8009 LISTEN, `GET /health` 200
  (`{"status":"healthy","service":"cortex","version":"2.1.0",...}`, observed
  2026-11-29T18:51:08Z).
- **Deployed code == main.** `resilience.py` sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e` on S1, on S2,
  and on main (raw fetch this run) — identical. Fix markers present in the deployed
  file: line 492 `suppressed: already escalated for this failure streak`, line 1022
  `dedupe_window_seconds: float = 21600.0`. S1 file mtime 2026-11-23 05:25 IST;
  service restarted Nov 24 19:34 IST. **The whole 48h window is post-fix, post-restart.**
- **S1 `/opt/friday_universe/Cortex/.env` (Nov 24 19:34): `SELF_HEALING_ESCALATION_WEBHOOK`
  is LIVE (line 48, uncommented — value not recorded).** The Nov 19 stop-bleed
  (commented-out webhook) applies to the S2 sleeping copy only. So on S1 an escalation
  fire WOULD deliver, subject to streak suppression + 6h dedupe.
  Probe URL envs (`INFERENCE_BASE_URL`, `AI_UNIVERSE_BASE_URL`) are unset on S1, so the
  probe uses the fleet default `http://10.0.0.121:8001/ready`.
- **Primary log source: S1 `Cortex.service` journal** (`journalctl -u Cortex.service`).
  `GET /v1/friday/self_healing` needs `X-Friday-Api-Key` (401 without it) — not available
  to this run; journal is the source used here.
- **Journal coverage gap (stated honestly):** the journal's first Cortex line is
  **Nov 28 07:55:18 IST** — it covers ~40h20m of the 48h window; **Nov 28 00:15–07:55 IST
  (7h40m) has no journal**. Any ratio filed must state the covered span, not claim a
  full 48h, until the gap is closed (checkpoint 2).

## 48h headline counts — covered span, first-hand (S1 journal, 6,258 lines)

| Count | Value |
|---|---|
| `GET http://10.0.0.121:8001/ready` → 200 OK | **4,533** (~30s cadence, whole covered span) |
| `/ready` non-200 | **0** |
| Telegram `sendMessage` POSTs (`api.telegram.org`) | **1** — Nov 29 18:13:17 IST, HTTP 200 OK |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **0** |

## Reading (checkpoint 1 — log source + change only; ratio in checkpoint 2)

- The `ai_universe` probe was **healthy for the entire covered span** (4,533/4,533 × 200,
  0 failures), so **no `ai_universe` failure streak existed to escalate** — the
  streak-suppression path was never exercised in the window. That is consistent with the
  zero escalation log lines.
- The **single sendMessage (Nov 29 18:13:17 IST) is unattributed from the journal alone**:
  its ±5 min context shows only healthy `/ready` 200s, no escalation / breach / delivery
  line. It is NOT an `ai_universe` escalation (probe healthy at the time). Candidates:
  COR-012 breach sink (shares the webhook), another subsystem's escalation, or an
  agent-budget notification — attribution is checkpoint-2 work, not assumed here.
- **No ratio is claimed yet.** Fires vs sends can only be counted over the covered span,
  and the 1 send still needs attribution.

## Next — checkpoint 2

1. Full count table over the covered span (fires vs sends, gap stated as 7h40m).
2. Attribute the Nov 29 18:13:17 IST send: read the notifier/sink logging paths in the
   deployed `resilience.py` + `agent_budgets.py`, check COR-012 delivery ledger.
3. Journal-gap options: why the journal starts Nov 28 07:55 IST; whether any other
   source covers Nov 28 00:15–07:55 IST.

— Muse 5
