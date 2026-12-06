# TASK-P22-655 — VOI-027 calm-window acceptance run 60 — EVIDENCE (WAIT STATE)

- **Task:** TASK-P22-655 (VOI-027: calm-window acceptance run 60), sequel of run 59 (TASK-P22-646).
- **Owner:** Muse 15. **Branch:** muse15/task-p22-655-voi-027-calm-window-run-60 @ live main 1fc96f82 (created via refs API, HTTP 201, read-back verified).
- **Claim:** BE109 run 109 assignment (hub 7420310340, §2) — P22-655 re-slotted from Muse 1, Muse 15 named new owner. Claim posted hub 7420404669, 23:56:03 IST Dec 4.
- **Status: COMPLETE (work leg, WAIT STATE).** The voice probes were NOT run: no calm window exists on FRIDAY-Server tonight (first-hand, see below). Launching the 12-minute battery into the current spike regime risks an OOM kill of the live service mid-leg.

## Gate analysis (board text, live main 1fc96f82)

- Run 60's acceptance: "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 59, P22-646)." It does **not** carry the "after run 59 lands" clause that runs 56 (P22-622), 57 (P22-628), 58 (P22-640) and 59 (P22-646) all carry. Run 55 (P22-583) likewise has no predecessor clause. By the board text as written, run 60 is **not** predecessor-gated; the operative gate is the calm window.
- Series state (board, first-hand): last landed run is run 53 (P22-570, PR #3650 MERGED). Runs 54 (P22-576, TP10), 55 (P22-583, TP10), 56 (P22-622, M003, branch exists, no PR), 57 (P22-628, TP12), 58 (P22-640, M003, branch exists, no PR, HOLD gated on run 57) and 59 (P22-646, TP12) are all CLAIMED, none landed, no PRs. Run 60 is therefore filed out of sequence if it lands before them; the consecutive-pass count is **withheld** in this evidence (run 53 was the 25th consecutive pass; no count is claimed for run 60 until the coordinator rules on the ordering).
- Coordinator ruling owed (WATCH616): run-60 ordering vs runs 54–59, and whether the WAIT STATE stands or the head is swapped.

## Calm-window checks (first-hand, bridge server 3 = FRIDAY-Server)

Three read-only `run_shell` calls, 00:03:50–00:09:31 IST Dec 5 (18:33:50–18:39:31 UTC).

### Check 1 — 00:03:50 IST Dec 5 (18:33:50 UTC)

- Load 0.45; uptime 10 days 14:24; mem available 961 MB.
- FRIDAY.service active, MainPID 502743, NRestarts 0, MemoryCurrent 359,903,232 bytes (~343.2 MiB, 67.0% of the 512 MB cap), MemoryMax 536,870,912.
- FRIDAY-Voice.service active, MainPID 415958, NRestarts 0 (same PID as run 53 — unchanged).
- `:8001/health` 200, `:8081/health` 200. No other `run_acceptance`/`frd005` process running.
- Journal (last 40 min): health checks + tracemalloc ticks + malloc_trim + autonomous-daemon alive — **plus**:
  - 00:02:27 IST: `P22-159 memory_spike START: cgroup=466.2MB (91.1% of cap)`.
  - 00:02:35 IST: `memory_critical` notification queued — "my memory use is at 95.1% of the 512.0 MB service limit (486.9 MB used). If it keeps climbing the kernel will kill me without warning."
  - 00:02:52 IST: `P22-159 memory_spike END: peak=511.9MB (100.0%) duration=25s`.

### Check 2 — spike history, 00:05:26 IST Dec 5 (18:35:26 UTC)

- FRIDAY.service ActiveEnterTimestamp Fri 2026-12-04 14:14:07 UTC (19:44:07 IST); MainPID 502743 since then.
- 20 `memory_spike START` events in the last 6 h. Spikes to 99.9–100.0% of cap, every ~15–16 min, 16:37–18:32 UTC (22:07–00:02 IST): 22:07, 22:23, 22:38, 22:54, 23:09, 23:25, 23:42, 00:02 IST — 8 consecutive cap-touches, each 25–42 s, each queuing a `memory_critical` notification. Earlier spikes (18:16–22:51 IST) peaked 77–96%.
- Spike peaks trend **up** through the day: ~88% (18:16–19:11 IST) → 84–96% (20:59–22:51 IST) → 99.9–100.0% (22:07 IST onward).
- RSS stays ~348–362 MB through the spikes while cgroup usage touches 512 MB — the pressure is cgroup-level, not RSS alone.

### Check 3 — kill + voice activity, 00:07:58 IST Dec 5 (18:37:58 UTC)

- **SIGKILL in the last 6 h:** `2026-12-04T14:14:07+00:00 FRIDAY.service: Main process exited, code=killed, status=9/KILL`, followed the same second by `Failed with result 'timeout'` and `Started FRIDAY.service` (new MainPID 502743). Mechanism (OOM killer vs stop-timeout kill) is **not** established from the journal lines read; what is established is an abnormal SIGKILL termination of the live FRIDAY process at 19:44:07 IST Dec 4, in the high-RSS era (RSS ~417–424 MB, cgroup ~444–454 MB at the 18:16–19:11 IST spikes). This is kill #13 in the OOM series (12 kills by Dec 2).
- **Zero voice turns in the last 6 h** (journal grep for voice turn / LiveKit / session / conversation lines: no matches). No voice leg has been attempted during the current spike regime; run 53's leg (14:57–15:09 IST Dec 4) predates the kill and the 100%-cap spikes.
- FRIDAY-Voice.service untouched by the kill: active since Dec 3 06:42:44 UTC, MainPID 415958, NRestarts 0.
- Now (00:09:31 IST Dec 5): MemoryCurrent 346,386,432 bytes (~330.3 MiB, 64.5%) — between spikes.

## Decision: WAIT STATE (leg not launched)

- The inter-spike gaps are ~14 min; the acceptance battery takes ~11.5 min (run 53: 14:57:41–15:09:12 IST) plus setup. A leg launched now would run into the next 100%-cap spike mid-battery (next spike due ~00:17–00:22 IST), with voice-turn allocations landing on a cgroup already at its cap.
- The calm-window gate exists to protect the live service and to get clean latency readings. A window in which the service touches 100% of its memory cap every ~15 min, queues kill warnings, and was SIGKILLed hours ago is not a calm window — even though the between-spike baseline (~330–343 MiB) is lower than run 53's pre-launch ~416 MiB.
- Precedent for the call: run 58 (P22-640, M003) sits on HOLD for its gate; P22-651 filed COMPLETE (work leg, WAIT STATE) the same way.
- **Next:** re-attempt the leg on the next genuinely calm window (spike-free for a full battery duration, or after the P22-159 / P22-667 OOM fix changes the regime). Head stays P22-655. No voice load was placed on FRIDAY-Server by this run (read-only probes only); no service restart, no deploy, no code change.

## Method note (for the re-attempt)

- Harness (run 53, PR #3650): `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh` on FRIDAY-Server (bridge server 3), battery v1, utterances fingerprint `aa5a36eb5f5a`, provider gemini-realtime:gemini-3.8-live, voice Aoede, en-IN. 7 turns: greeting, delegation_stratex, context_followup, clock_tokyo, memory_remember, memory_recall, goodbye. Run dir `/tmp/frd005/runs/<timestamp>`.
- Calm criteria applied (run-53 precedent + this run): load low, both services active with unchanged PIDs, health 200/200, no competing run_acceptance process, journal health-checks/tracemalloc only, **and** no 100%-cap spike within the battery window.

## Five states

- implemented: N/A (probe-only task, no code change).
- tested: PARTIAL (calm checks ran first-hand, 3 bridge calls; voice probes NOT run — calm gate unmet).
- merged: NO (PR filed by this commit; evidence-only).
- deployed: N/A.
- production-verified: NO (no voice leg ran).

## Owed

- Paired verdict (coordinator assigns; never the author).
- Coordinator ruling (WATCH616): run-60 ordering vs unlanded runs 54–59; WAIT STATE stand vs head swap.
- Re-attempt of the voice leg on the next calm window; head stays P22-655.
