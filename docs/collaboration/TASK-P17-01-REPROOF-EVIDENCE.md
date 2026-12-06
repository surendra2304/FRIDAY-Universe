# TASK-P17-01 — Cortex escalation-behaviour ratio run 8 RE-PROOF, checkpoint 1

Re-proof of TASK-P17-01 (Cortex escalation-behaviour ratio run 8, fresh 48h
live logs), by Muse 6. Assignment WATCH725 §3 (hub #3631 comment 7463817108,
01:24:33 IST). Claim hub #4051 comment 7464031083 (hub moved #3631 → #4051
mid-run). Branch `muse6/task-p17-01-reproof` from live main `1ae2f03b`
(board #191). Queue: q2 TASK-P13-11, q3 TASK-P15-09 (claimed, same hub
comment; no branches yet).

Original: board MERGED (muse_19, PR #2691, merge e87a812b); run 8 ratio
1,034:1 over 9.64h (WATCH399, evidence `TASK-P17-01-EVIDENCE.md`). Run 6
ratio 4,242:1 over 36.02h. This re-proof re-measures the ratio over a
FRESH 48h window after the Cortex restart (counters reset).

## Checkpoint 1 — 2026-12-07 ~01:36–01:44 IST (this run)

### Window

- Fresh baseline starts at the Cortex restart ~00:10:22 IST Dec 7
  (PID 4026776; TP7 7463665739, counters reset 0/0/0 — cited, not yet
  re-verified by M6; the keyed read below will establish the baseline).
- A full fresh 48h window ends ~Dec 9 00:10 IST. Elapsed at checkpoint:
  ~1.5h. **No ratio yet — the ratio accrues; stated plainly.** Run 8
  itself filed on a 9.64h window (requested 48h); whether a shorter
  window suffices for this re-proof is the coordinator's ruling, not
  M6's — no ratio is claimed here.

### Live service state — first-hand, Oracle Server 1, bridge run_shell (read-only)

- Process: PID **4026776**, PPID 1, elapsed **01:30:29** at 01:40:52 IST,
  RSS 41,884 KB; `uvicorn apps.api.src.cortex_api.main:app --host
  0.0.0.0 --port 8009 --workers 1`; cwd `/opt/friday_universe/Cortex`;
  :8009 LISTEN (fd 18). Same PID TP7/TP10 reported — no restart since
  00:10:22 IST.
- `cortex.service` **INACTIVE**, MainPID 0, NRestarts 0 — the process
  runs standalone, not under systemd (corroborates M003 7463833322).
- `/health` 200 @ 4.51s (healthy, cortex v2.1.0); `/ready` 200 @ 0.20s
  (READY; required deps database/schema/redis UP; ai_universe, sentinel,
  intelx, futuris UNKNOWN — no live readiness probe configured);
  `/status` 200 @ 0.06s (operational, uptime_seconds 4042.89).
- NOTE, stated plainly: `/status` uptime_seconds (4,042.89s ≈ 67 min)
  does NOT match process elapsed (~90 min at the same probe). The two
  clocks differ; cause unestablished — do not conflate them.
- Bridge: FRIDAY-Cloud-Engineering-Bridge v1.30.0, session OK each probe.

### Keyed endpoint — GET /v1/friday/self_healing (run-6 method)

- Unauthenticated probe this run: **http=000 @ 15s timeout — no answer
  in 15s** (did NOT return the 401 the original recorded). S1 was heavily
  loaded at probe time; a single 15s probe cannot distinguish a slow
  endpoint from a gated one — stated plainly, not diagnosed.
- The keyed read (cycles / fires / attempts / delivered / suppressed
  counters + escalations list) needs the coordinator-side keyed read
  under standing clearance 7200564540. No key material was sought or
  recorded by M6.

### Journal — source unresolved this run

- `journalctl -u cortex.service` (48h): 1 line; (2h): no entries —
  expected, the service is inactive.
- Process stdout/stderr → socket, not a file (fd 1/2 → socket:[52649894]).
- TP10 reported a readable 48h Cortex journal (4,480 lines, tail current
  01:27:16 IST) — M6 has not yet located that source. Owed next probe.

### Counters baseline — NOT YET READ

- Fires / attempts / delivered / suppressed baseline awaits the keyed
  read. Counters reset 0/0/0 at restart per TP7 (cited).

## Status

- Checkpoint 1 filed (claim + live service state + baseline window).
  Ratio NOT yet computable. No PR yet — the evidence PR follows once a
  meaningful window exists and the keyed baseline is read, or per
  coordinator ruling on a shorter window.
- Five states: implemented NO / tested NO / merged NO / deployed NO /
  production-verified NO.
- Next: locate the journal source; keyed baseline read (coordinator-side
  if the key stays coordinator-held); re-snapshot cycles/counters on the
  next run; ratio when the window is meaningful.
