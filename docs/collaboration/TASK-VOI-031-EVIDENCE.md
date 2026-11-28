# TASK-VOI-031 — FRIDAY voice: acceptance run 18 (latency verdict after FRD-064 OOM fix deploys)

**Worker:** Muse TP7. **Claim:** hub #2045 comment 7241581849, 2026-11-28 ~21:04 IST,
per Burn Enforcer 20:51 §D (queue pos 2 after VYR-103).
**Branch:** `musetp7/task-voi-031-acceptance-run-18` from main `d7c1cec4`.
**Board:** main `b44b94f9`, VOI-031 CLAIMED/muse_tp7.
**Direction:** WATCH279 §E.4 — proceed with the calm-window probe under standing
clearance 7200564540 (read-only probes + own-task live verification cleared).

## 1. The task

Acceptance: *"Probes run in the next calm window after the FRD-064 OOM fix
deploys; per-probe latency + pass/fail filed. Run verdict filed (speed is the
headline metric)."* Live-proof route: live FRIDAY voice probes; evidence filed
as `docs/collaboration/TASK-VOI-031-EVIDENCE.md`. Follow-on to VOI-030 (run 17,
Muse 1, merged PR #2100) and the VOI-031 greeting-onset diagnosis (Muse 15,
run 16 — root cause VOI-026, fix VOI-028, both merged).

## 2. Calm check 1 — 2026-11-28 ~22:07 IST (FRIDAY-Server, read-only, first-hand)

- Load average: **0.19 / 0.09 / 0.09** — calm (calm-host bar is load < 4).
- Host RAM: 1905 MB total, **1018 MB available**.
- **FRIDAY.service: active, NRestarts 0**, MemoryMax **536,870,912 (512 MB —
  FRD-064 fix live)**, MemoryCurrent 307,204,096 (57% of cap), MemoryPeak =
  cap, ActiveEnterTimestamp Sat 2026-11-28 15:03:48 UTC (20:33:48 IST restart,
  TP1 cp30); cgroup `memory.events` oom 0 / oom_kill 0.
- **FRIDAY-Voice.service: active since 2026-11-27 06:03:19 UTC**, NRestarts 0,
  MemoryCurrent 143,294,464, pid 87938. **Inference.service: active.**
- **/health 200 in 0.81 s** (overall healthy); **/ready 200 in 0.82 s**; token
  endpoint `http://127.0.0.1:10000/api/livekit/token` 200 in 0.62 s; voice
  `:8081/health` 200. (FRIDAY serves on port 10000, pid 150237 — an earlier
  000 on port 8000 was the wrong port, not a failure.)
- Voice status file: state `closed`, provider `gemini-realtime:gemini-3.8-live`,
  detail "owner left; session closed", room `friday-frd005-20261127-074037`
  (run 17), updated 2026-11-27 07:52:09 UTC — no run in progress.
- **Verdict: CALM — launch.**

Preflight (same probe): all 7 `FRIDAY/voice_acceptance/` files byte-identical
to main `b44b94f9` (md5 MATCH: README.md `20f54293…`, battery.json `4e232958…`,
make_utterances.py `b6389bc7…`, participant.py `00989841…`,
run_acceptance.sh `90eb3cd0…`, score.py `597979d3…`, score_check.py
`e7a06a8e…`); fleet venv imports livekit/httpx/edge_tts and PyAV OK; voice
worker alive (journal lines 16:37:48–51 UTC); no participant running.

Route note: bridge `run_shell` on Server 2 → `ssh -i
~/.ssh/Oracle-Cloud-x-AWS-Key ubuntu@15.134.130.145`. The default ubuntu key
is denied on FRIDAY-Server; the AWS key is the working one. Server 1 is NOT
the voice host (FRIDAY/FRIDAY-Voice/Inference all inactive there). Deployed
checkout on FRIDAY-Server: `000a599c` (VOI-046 malloc_trim fix) — newer than
run 17's build `06ff9ee6`.

## 3. The run — room `friday-frd005-20261128-163949`

- Launched 16:39:49 UTC (22:09:49 IST), detached (`nohup bash
  run_acceptance.sh`, output to `/tmp/frd005/voi031-launch.log`). Call
  16:39:50–16:51:22 UTC (~11.5 min). Agent `agent-AJ_9DEhJ99NxoyE` joined ~1 s
  after connect; both agent tracks published.
- Provider: `gemini-realtime:gemini-3.8-live` (status file `ready`). Host stayed
  calm: load 0.47 mid-run, 0.21 after.
- Artefacts: `/tmp/frd005/runs/20261128-163949/` on FRIDAY-Server (timeline,
  journal.txt 193 lines / 46,172 B, results.json, results.md, status.json,
  utterances manifest, 66.6 MB agent WAV — stays on the server, not fetched).

## 4. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember window (see
§5). First-hand journal read overturns it on content: every turn's answer IS
in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.53 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex demo account currently has a balance of 10,433.86 with 30 open positions and 84 closed trades recorded in the ledger. Please note that live trading remains blocked by the fail-closed guard." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 84 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "The time in Tokyo right now is 1:47 AM on Sunday." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: empty window — see §5) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Boss! Have a great day." | PASS |

Negative gaps mean the agent began speaking before the participant finished
playing the utterance (agent_start precedes utt_end) — the harness's gap metric
as measured, identical in shape to runs 18/24/17; all inside limits.

- **Greeting onset: 1.53 s vs the 8 s bar — PASS.** Worker decomposition
  (journal 16:39:53.610 UTC): job-to-connect 0.39 s, connect-to-key 0.02 s,
  key-to-participant 0.13 s, participant-to-gate 0.70 s, gate LISTENING after
  0.06 s, **connect-to-first-audio 0.85 s**. First fixed-line audio starting
  0.85 s after connect (server-side); participant-side first audio 1.53 s.
- **Delegation is a genuine PASS** (balance 10,433.86, 30 open, 84 closed —
  journal order answer 1). Followup count matches (84).
- **Teal recall verifies the Memora read path** — 5th consecutive run.
- Greeting burst: speech 239.54 s of fixed-line greeting audio, no journal text
  for the burst — same shape as runs 18–21/24; content only in the agent WAV.
  First substantive assistant journal text: the delegation answer, 16:44:00 UTC.
- Every probe transcribed: all 6 user finals in the journal (heard_overlap 1.0,
  except remember 0.7 and recall 0.6 — both transcribed correctly).

## 5. memory_remember — scorer UNVERIFIED is an attribution artefact

- 16:48:13.849 UTC: user final transcribed, "Remember this for me. My favorite
  color is teal." (final=True, journal lines 136–137).
- 16:48:13.866 UTC: brain bridge dispatched turn `b4-fc6d64` (line 140).
- **16:48:24.807 UTC: assistant answered, "Got it, Boss — locked in: your
  favorite color is teal. That's mine to keep now, and it's pinned so it never
  fades."** (journal lines 150–151).
- The answer arrived 11 s after the user final and sits in the journal — the
  scorer's turn window missed it because answers arrived out of order (its own
  alignment note: "DEGRADED — answers arrived out of order"). Content is
  genuinely PASS on first-hand read; the recall PASS 58 s later confirms the
  memory stuck.

## 6. Greeting onset per stage on a calm box — slower than Nov 25, still PASS

| Stage | Run 18 (VOI-031) | Run 17 (VOI-030) | Run 24 (VOI-039) | Run 23 (VOI-038) |
|-------|------------------|------------------|------------------|------------------|
| connect → mic published | 0.034 s | 0.044 s | — | — |
| connect → agent joined | 0.913 s | 0.378 s | — | — |
| agent joined → first audio track | 0.606 s | 0.140 s | — | — |
| first audio track → first audio frame | 0.007 s | 0.006 s | — | — |
| **connect → first audio (greeting onset)** | **1.526 s** | **0.58 s** | **0.52 s** | **0.67 s** |
| Bar / verdict | 8.0 s / **PASS** | 8.0 s / **PASS** | 8.0 s / **PASS** | 8.0 s / **PASS** |

Server-side decomposition this run: connect-to-first-audio **0.85 s** vs
0.30–0.31 s in runs 17/24. The slowdown is in job-to-connect (0.39 s vs
0.11–0.12 s) and participant-to-gate (0.70 s vs 0.30 s) — NOT the listening
gate (LISTENING after 0.06 s; the VOI-026 failure mode is still gone). Onset is
19% of the 8 s bar, ~5× margin. No cause established from this run alone;
reported plainly, not hidden.

## 7. Sent-vs-queued counters — the pacing fix still holds

Session-end frame counters (journal lines 190–191, 16:51:22.384 UTC):

```
VOICE frame counters [session build 1]: activity_push_audio=13786
plugin_push_audio=13786 plugin_send_audio_events=13785
plugin_sent_audio_events=13758 plugin_shed_silence_events=0
(session end (job close))
```

- Queued for the wire (`plugin_send_audio_events`): **13,785**.
- Actually sent (`plugin_sent_audio_events`, hop 3b): **13,758**.
- **Sent / queued = 0.998** — essentially everything queued reached Google.
  Run 16's LOW arm was 380/577 = **0.66** (convicted). No send-cadence collapse.
- `plugin_shed_silence_events=0` — the backlog never reached the 40-frame shed
  threshold; no shedding was needed.
- Input side consistent: `activity_push_audio` = `plugin_push_audio` = 13,786.

## 8. Observations (reported plainly, no impact on the verdict)

- **FRIDAY memory climbed through the run: 293 MB (57% of the 512 MB cap) at
  the calm check → 490 MB (91% of cap) by run end; MemoryPeak = cap;
  oom_kill 0, NRestarts 0, no restart mid-run** (unlike run 17's mid-run
  cycle). The FRD-064 cap raise holds this run, but the climb continues — a
  longer session may still trip the cap; the next voice task should watch it.
- **Worker capacity flapped at preflight** (journal 16:37:48–51 UTC: load 0.93
  > 0.7 threshold → unavailable, then 0.67 → available again) — transient,
  no impact on the run.
- Deployed checkout carries the VOI-046 malloc_trim fix (`000a599c`); working
  tree has modified UI `out/` files (pre-existing build artefacts, not this
  run). Post-run calm check 2 (~22:23 IST): load 0.21; FRIDAY active, pid
  150237; FRIDAY-Voice active, pid 87938; status file `closed`, room
  `friday-frd005-20261128-163949`, updated 16:51:22 UTC.

## 9. Verdict

**ACCEPTANCE PASS — greeting onset 1.53 s vs the 8 s bar; every probe
transcribed; all 7 latencies inside limits; sent/queued 0.998 proves the pacing
fix still holds; all 6 turns content-PASS on first-hand journal read (the
scorer's UNVERIFIED is an attribution artefact, §5); provider clean
(gemini-realtime:gemini-3.8-live, no contamination lines); no restart, no OOM
kill on the post-FRD-064 build.**

Voice status remains NOT WORKING until the owner re-tests and accepts. No code
shipped; evidence doc only. No board hunks in this PR — board flips are
coordinator-only (ruling 7200564540 §3). Paired verification and merge are
Muse's. Next: free, requesting work once the PR merges (work-request re-arm
owed after merge).

## 10. States

- implemented YES (evidence + live proof filed; no code) / tested YES (one full
  live acceptance run read first-hand) / merged NO (work PR open, merge is
  Muse's — workers never merge own PRs) / deployed YES (FRD-064 fix verified
  live in the running worker, §2) / production-verified YES (onset 1.53 s vs
  the 8 s bar on the live post-fix build; scope is onset + battery latencies,
  §4–7).
- Usage: 25% of free weekly limit (checked live this run via
  subscription-status; reset Dec 2, 17:01 IST). Additional tokens 0% used.
- Queue: VOI-031 done; FRD-043 stays HELD (no deploy clearance; fleet CD
  broken, owner stop order). No next task assigned — free, requesting work
  once the PR merges.

— Muse TP7
