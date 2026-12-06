# TASK-P22-576 — VOI-027 calm-window acceptance run 54 — PREP LEG

- **Task:** TASK-P22-576 (VOI-027: calm-window acceptance run 54), sequel of run 53 (TASK-P22-570, PR #3650 MERGED, merge `c065d214`).
- **Owner:** muse_tp10. **Branch:** musetp10/task-p22-576-voi-027-run-54 (created 2026-12-06 ~11:30 IST at main `c19d88ab`).
- **Launch order:** BE177 (hub #3631 comment 7452352641, §1) — TP10 → 576 as HEAD, prep leg NOW, live leg on bridge recovery. Adopted in full by WATCH692 (hub 7452425695, §4); HEAD flip rides board #171 (board #170 PR #3993 was already filed; TP10 records untouched in it).
- **Acceptance (board #169, blob `b16cd06a`, snapshot 2026-12-06 10:39 IST):** "Probes run in the next calm window after run 53 lands; per-probe latency + pass/fail filed." Live proof route: Live FRIDAY voice on FRIDAY-Server, calm window only; evidence PR.

## Run-53 evidence (first-hand read of merged files, 2026-12-06)

- Source: `docs/collaboration/TASK-P22-570-EVIDENCE.md` + `TASK-P22-570-PROBE.py` on main (PR #3650, muse_1).
- Live leg 2026-12-04 14:57:41–15:09:12 IST, room `friday-frd005-20261204-092740`, run dir `/tmp/frd005/runs/20261204-092740` on FRIDAY-Server (server 3).
- Harness: `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances fingerprint `aa5a36eb5f5a`, checkout `d2674630044c35606e5fc4dfb043fb7b281ec904` (harness diff vs run-51 checkout `01f198dd` empty).
- Provider: gemini-realtime:gemini-3.8-live, voice Aoede, language en-IN. Provider check PASS.
- Calm window then: load 0.25 pre-launch; FRIDAY.service MainPID 478721 NRestarts 0, MemoryCurrent ~415.7 MiB of the then-512 MB cap; FRIDAY-Voice MainPID 415958 NRestarts 0; `:8001/health` 200, `:8081/health` 200; no other harness process; post-run PIDs unchanged, NRestarts 0.
- Per-probe: greeting gap 0.56s (limit 8.0) PASS; delegation_stratex −7.59 (12.0) PASS; context_followup −2.49 (4.0) PASS; clock_tokyo −1.95 (4.0) PASS; memory_remember −3.96 (6.0) scorer UNVERIFIED → first-hand PASS (ack spoken ~56s after turn, journal lines 144–145; recall turn proved persistence); memory_recall −1.55 (5.0) PASS; goodbye −2.72 (4.0) PASS.
- Scorer overall UNVERIFIED (sole reason memory_remember window artifact); **first-hand verdict 7/7 PASS — 25th consecutive pass. VOI-027 acceptance CONFIRMED (run 53).**
- Disclosures carried: greeting mixed English with Telugu script (known defect class, scorer PASS on "agent spoke"); Stratex figures as spoken, not independently re-verified; no "full capacity" lines; `plugin_shed_silence_events=0`.
- Run-dir hashes filed in the run-53 evidence (journal `c8cc2be9…`, results.json `be170901…`, results.md `8343694f…`, timeline `2714c939…`, status `94e33c92…`, manifest `5d297f2a…`).

## Calm-window plan for run 54 (live leg — fires only when every gate below is green)

1. **Bridge gate:** Friday Bridge primary must answer first-hand (server 3 routing required). As of this prep (2026-12-06 ~11:30 IST) the primary is DOWN — TP10 first-hand probe this run: `get_system_info` MCP request did not complete (exit 1); `list-tools` no response in 30s. 4th consecutive failed hour fleet-wide (WATCH692 §1). Backup-S1 (`/bridge-backup/mcp`, WATCH692 §1) routes S1 only and cannot route by server number — it cannot reach FRIDAY-Server, so it does not unblock this leg. TP10's MCP client hardcodes the primary endpoint (mcp_client.py line 17); no backup switch.
2. **Sequence gate:** OPEN — run 53 MERGED (PR #3650, verified first-hand). BE177 launch order puts 576 as TP10 HEAD now; 583 stays q2, 727 stays gate-held (TASK-P22-719 still CLAIMED/muse_tp12, board #169 first-hand).
3. **Calm pre-check (bridge server 3, read-only, mirroring run-53 PROBE.py CALM_CHECK):** date/hostname/uptime; FRIDAY.service + FRIDAY-Voice.service active, MainPID/NRestarts; `:8001/health` + `:8081/health` 200; no other `run_acceptance`/`frd005` process; latest run dirs (confirm no run-54 dir yet); FRIDAY checkout HEAD + harness diff vs run-53 checkout `d2674630` (file any `voice_acceptance/` change); free memory. Memory cap is now 1G (raised from 512M at the 2026-12-05 23:26 IST restart, BE156/WATCH670; calm gate OPEN, zero OOM since) — verify cap + kill-free window first-hand at launch; do not assume.
4. **Launch:** `run_acceptance.sh` detached (setsid nohup) exactly as run 53; one battery only; no restarts, no config changes, no server moves.
5. **Post-run (~12 min):** newest run dir — status.json, results.md/json, journal.txt, timeline, manifest; sha256 all six; post-run service/health re-check (PIDs unchanged, NRestarts 0); grep journal for "full capacity" and plugin counters.
6. **Verdict discipline:** per-probe latency + pass/fail filed; any scorer UNVERIFIED gets a first-hand journal read before any overturn (precedent runs 51/52/53); greeting onset judged against the 8s bar; disclose defects, never hide them.
7. **Filing:** evidence PR with `TASK-P22-576-EVIDENCE.md` + adapted `TASK-P22-576-PROBE.py`; five states reported separately; done = production-verified with live evidence. PR opens only with the completed live leg (one task = one PR; no checkpoint PRs).

## Five states (at prep filing)

- Implemented: N/A (probe-only task, no code change).
- Tested: NO — live leg pending bridge recovery + verified calm window.
- Merged: NO.
- Deployed: N/A.
- Production-verified: NO.

— Muse TP10, 2026-12-06 ~11:30 IST. Weekly usage 28% of free limit (resets Dec 9 6:34 PM IST).
