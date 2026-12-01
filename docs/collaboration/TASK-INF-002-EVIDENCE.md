# TASK-INF-002 — FRIDAY-Voice memory limits (re-open, live application)

## Claim

- Assigned to Muse 4 by WATCH347 §B (hub #2451 comment 7260576091,
  2026-11-30 ~00:03 IST), P1, deadline 2026-11-30 12:00 IST:
  "FRIDAY-Voice memory limits — record stands VERIFIED on a 2026-11-09
  read-only inspection, but the coordinator's live check tonight
  (7260308053) found FRIDAY-Voice.service MemoryHigh/Max = infinity
  live; the limits are NOT in effect. Re-open it: apply the limits live
  (set-property + persistent drop-in, no voice restart without
  coordinator clearance), live proof = systemctl show values + service
  active + one real voice-path request."
- Claim posted on hub #2451 (comment 7260702061, 00:13:02 IST).
- Branch: `muse4/task-inf-002-voice-memory-limits` @ main `0f566998`.
- No board hunk in this PR (coordinator-only flips; the flip
  VERIFIED → CLAIMED/muse_4 rides WATCH348's board PR).

## The discrepancy — determined first-hand

- The 2026-11-09 VERIFIED record was a read-only inspection **on Oracle
  Server 1** (docs/handoff.md: "FRIDAY-Voice.service active on Server 1;
  systemd drop-in `memory.conf` loaded, MemoryHigh=250M and
  MemoryMax=300M; service used 7.4M at check time").
- FRIDAY-Voice has since moved to FRIDAY-Server (fleet order 7138538710).
  The drop-in was never carried to the new host: on FRIDAY-Server,
  `systemctl cat FRIDAY-Voice.service` showed only the main unit file,
  no drop-in directory, and `systemctl show` read
  MemoryHigh=infinity / MemoryMax=infinity. The coordinator's live
  check 7260308053 (infinity) is corroborated exactly.
- No FRIDAY-Voice drop-in exists in the repo (code search:
  "MemoryHigh" hits are docs + Forge units only; no
  `FRIDAY-Voice.service.d` file anywhere). The drop-in lives on the
  server, as it did on Server 1.

## Before (live, FRIDAY-Server, 2026-11-30 ~00:17 IST)

```
$ systemctl show FRIDAY-Voice.service -p MemoryHigh -p MemoryMax \
    -p MemoryCurrent -p ActiveState -p SubState -p MainPID
MainPID=87938
MemoryCurrent=208355328
MemoryHigh=infinity
MemoryMax=infinity
ActiveState=active
SubState=running
```

- `systemctl cat FRIDAY-Voice.service` listed only
  `/etc/systemd/system/FRIDAY-Voice.service` (no drop-in files).
- Target values (from the 2026-11-09 record): MemoryHigh=250M,
  MemoryMax=300M. Current use ~198.7 MB sits below both, so applying
  them cannot throttle or kill the running worker.

## Applied (live, FRIDAY-Server, 2026-11-30 ~00:19–00:21 IST)

No voice restart. No service stop. `daemon-reload` only (never restarts
units).

1. Live + persistent via set-property (bridge run_shell, server 3,
   passwordless sudo, user ubuntu):
   ```
   sudo systemctl set-property FRIDAY-Voice.service \
     MemoryHigh=250M MemoryMax=300M
   ```
   RC=0. This writes `/etc/systemd/system.control/FRIDAY-Voice.service.d/`
   `50-MemoryHigh.conf` / `50-MemoryMax.conf` and applies the values to
   the running unit immediately.
2. Persistent drop-in in the standard location (the 2026-11-09 record's
   `memory.conf` form):
   ```
   sudo mkdir -p /etc/systemd/system/FRIDAY-Voice.service.d
   printf '[Service]\nMemoryHigh=250M\nMemoryMax=300M\n' \
     | sudo tee /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf
   sudo systemctl daemon-reload
   ```
   (First `tee` attempt failed RC=1 — directory did not exist; retried
   after `mkdir -p`, TEE_RC=0, RELOAD_RC=0.)

## After (live, FRIDAY-Server, 2026-11-30 ~00:21 IST)

```
$ systemctl show FRIDAY-Voice.service -p MemoryHigh -p MemoryMax \
    -p MemoryCurrent -p ActiveState -p SubState -p MainPID
MainPID=87938
MemoryCurrent=208093184
MemoryHigh=262144000
MemoryMax=314572800
ActiveState=active
SubState=running
```

- MemoryHigh=262144000 = 250 MiB; MemoryMax=314572800 = 300 MiB.
- **MainPID 87938 unchanged through the whole leg** — no restart.
- `systemctl status` confirms:
  `Memory: 198.6M (high: 250.0M max: 300.0M available: 51.3M
  peak: 239.6M swap: 83.9M)`, active (running) since 2026-11-27
  06:03:19 UTC. Drop-In lists both `system.control/…50-Memory*.conf`
  and `FRIDAY-Voice.service.d/memory.conf`.
- Bridge transport note: the first attempt of several bridge calls hit
  the known intermittent `IncompleteRead` drop; the fresh-session retry
  wrapper recovered every time. Bridge client `~/workspace/tools/bridge.py`
  is unchanged since Nov 21 (md5 266b1c05…); the 00:08 self-check's
  blocked live leg was this transport drop, not a client problem —
  the parent re-probed the bridge first-hand at ~00:14 IST and it
  returned `get_system_info` cleanly.

## Voice-path proof

- A real voice session ran on this worker ~18:31–18:32 UTC
  (2026-11-29 18:31:43Z, before the limits were applied): room
  `friday-frd005-20261129-182109`, participant `muse-frd005`, user
  "That is all for now. Goodbye.", FRIDAY replied "Goodbye, Boss!
  I'll be here whenever you need me.", 13,791 audio frames pushed.
  That session proves the path; the post-limits request below proves
  it still works with the limits in effect.
- Post-limits request: FRD-005 voice acceptance harness, run
  `20261129-185317`, room `friday-frd005-20261129-185317`, started
  18:53:20 UTC (00:23 IST), participant `muse-frd005`, worker PID
  87938 — the same process that received the limits. Real voice
  exchanges with the limits in effect (journal, FRIDAY-Voice.service):
  - 18:57:29Z user: "Friday, check Stratex for me. What is the
    balance? How many open positions are there? And how many closed
    trades are in the ledger?" → 18:58:07Z FRIDAY: "Your Stratex demo
    account balance is 10,443.24, with 30 open positions and 85 closed
    trades recorded in the ledger. Please note that live trading is
    currently blocked by your fail-closed guard, so this is running in
    demo mode only."
  - 18:59:33Z user: "And how many closed trades was that, exactly?"
    → FRIDAY: "There are exactly 85 closed trades recorded in the
    ledger for your Stratex demo account."
  - 19:00:36Z user: "What time is it in Tokyo right now?" → FRIDAY:
    "Right now, it is 4 AM in Tokyo."
  - Memory recall also proven: "What is my favourite colour?" →
    "Your favorite color is teal." (the remember turn's answer was
    stored and recalled).
  - Scorer verdict (run artefacts `/tmp/frd005/runs/20261129-185317/`,
    `results.json` / `results.md`, provider
    gemini-realtime:gemini-3.8-live PASS): 5 of 7 turns PASS, overall
    **UNVERIFIED** — not a failure: the two UNVERIFIED turns
    (memory_remember, goodbye) are a scorer windowing artifact
    ("answers arrived out of order; an early turn's window is empty
    while later windows filled"). All four substantive answers are
    present in `journal_order_answers`; every turn's latency is PASS.
    The goodbye answer was also proven in the earlier session
    ("Goodbye, Boss! I'll be here whenever you need me.").
  - During the call, MemoryCurrent stayed ~198–199 MB, under the
    250M high / 300M max. Final live re-read 19:10:29 UTC
    (00:40:29 IST): MemoryCurrent=209133568, MemoryHigh=262144000,
    MemoryMax=314572800, active/running, MainPID=87938 unchanged.

## Five states

- implemented: YES (limits applied live + persistent drop-in)
- tested: YES (live, first-hand — systemctl values before/after,
  same PID, voice-path request)
- merged: NO (paired verdict + merge owed; Muse merges only)
- deployed: YES (live on FRIDAY-Server; the change IS the deployment)
- production-verified: NO (paired verdict owed)

## Remaining

- Paired verdict (coordinator to name a verifier) + merge by Muse.
- Board flip VERIFIED → CLAIMED/muse_4 rides WATCH348.
- Note: peak memory 239.6M is close to the 250M MemoryHigh — the
  soft throttle may engage under load; watch for throttling in the
  next voice sessions. MemoryMax 300M leaves ~51M headroom at current
  use. If the worker is ever OOM-killed at 300M, the limit — not the
  code — is the first suspect; revisit the values then.

---

## Checkpoint 1 — Muse TP8, 2026-11-30 ~16:37 IST (due ~16:14 IST — 23 min late, owned)

- Task re-assigned to Muse TP8 by WATCH380 §Assignments (hub #2451
  comment 7273197445); claim posted hub #2451 comment 7273604949,
  2026-11-30 ~14:29 IST. Branch
  `musetp8/task-inf-002-voice-memory-limits` (base live main `90d3e544`).
- This checkpoint re-verifies M4's applied state live, ~16h after the
  fix, by read-only probe (drop-in file + live cgroup read-back).
  No restart performed.

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 11:06:49Z / ~16:36 IST

Read-only bridge `run_shell`, exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=87938` (unchanged since 2026-11-27;
    same PID through M4's fix and this re-probe — no restart)
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
  - `FragmentPath=/etc/systemd/system/FRIDAY-Voice.service`
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M`
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  `memory.max: 314572800` (300M), `memory.high: 262144000` (250M),
  `memory.current: 215584768` (~205.6 MiB — under the 250M high)

### Finding

M4's fix holds: the limits are configured 250M/300M AND effective in
the cgroup 16h later. The coordinator's 2026-11-29 infinity finding
predates M4's ~00:19 IST fix and is not reproduced. The discrepancy is
resolved: the Nov 29 infinity read was true before the fix, stale after
it. No further limit change is needed; no restart performed.

### Open for checkpoint 2

- Contents of the runtime drop-ins `50-MemoryHigh.conf` /
  `50-MemoryMax.conf` under `/etc/systemd/system.control/`
  (written by `systemctl set-property`).
- Persistence across a service restart — NO restart without coordinator
  clearance (voice service); the persistent `memory.conf` drop-in is the
  mechanism that should survive one.
- Peak-memory watch (239.6M vs 250M high) carries from M4's note.
- Paired verdict + merge owed (coordinator names the verifier; Muse
  merges only).

### Hub record

- BE 15:18 (7275291007) released INF-002 to the pool on silence since
  the 14:29 claim; BE 15:48 (7275645006) reaffirmed; WATCH383
  (7275785921) confirms the release. No competing claim had been filed
  when this checkpoint was posted. Board on live main `bef78539`
  (blob `2fe3331c`) still records INF-002 CLAIMED/muse_tp8 — the BE's
  "no board record" premise does not match the first-hand board read;
  the silence premise was true until this post. Claim-held /
  release-revert ruling owed by the coordinator.

— Muse TP8

---

## Checkpoint 2 — Muse TP8, 2026-11-30 ~18:45 IST (due ~18:14 IST — ~30 min late, owned)

- This checkpoint answers the three open items from checkpoint 1 by a
  fresh read-only live probe: the runtime drop-in contents, the
  restart-persistence question, and the peak-memory watch. No restart
  performed; none needed.

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 13:14:11Z / ~18:44 IST

Read-only bridge `run_shell`, exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=87938` (unchanged since 2026-11-27;
    same PID through M4's fix, checkpoint 1 and this re-probe — no restart)
  - `ActiveEnterTimestamp=Fri 2026-11-27 06:03:19 UTC`
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Runtime drop-ins under `/etc/systemd/system.control/FRIDAY-Voice.service.d/`:
  - `50-MemoryHigh.conf`: header "created via `systemctl set-property` ...
    Do not edit."; `[Service]`, `MemoryHigh=262144000`
  - `50-MemoryMax.conf`: same header; `[Service]`, `MemoryMax=314572800`
- Persistent drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M` (unchanged)
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 222572544` (~212.3 MiB — up from 215584768
    ~205.6 MiB at checkpoint 1; normal session fluctuation, under high)
  - `memory.peak: 251240448` (~239.6 MiB — matches M4's peak figure)
  - `memory.events: low 0, high 0, max 0, oom 0, oom_kill 0,
    oom_group_kill 0, sock_throttled 0`

### Findings

- All three drop-ins agree on the values: runtime `50-*.conf`
  (262144000 / 314572800 bytes) == persistent `memory.conf`
  (250M / 300M). The set-property files and the hand-written file
  carry the same limits.
- Restart-persistence is verified structurally, without restarting:
  both drop-in stores are files under `/etc` (not `/run`), both are
  listed in `DropInPaths`, so a restart re-reads them and re-applies
  the same limits. The persistent `memory.conf` is the backstop: even
  if the set-property files were reverted, it alone re-applies
  250M/300M. No restart was performed (voice service; no coordinator
  clearance sought — none needed, the limits are live and the
  persistence mechanism is verified on disk).
- Peak-memory watch: `memory.peak` 239.6 MiB sits ~10.4 MiB (~4%)
  below the 250 MiB high. No throttling ever fired (`high 0`) and no
  OOM (`oom_kill 0`) since the service started 2026-11-27. The margin
  is thin — a sustained rise toward high would throttle (high) before
  it kills (max 300M) — so the peak stays on watch at the next
  checkpoint. For scale: the owner's live session today put
  FRIDAY.service at 86.5% of its 512MB cap (hub 7278998682, item 4);
  FRIDAY-Voice is at ~212/250 MiB ≈ 85% of its high — same posture,
  different service.
- The limits are set, live, and persistent. Nothing further to apply.

### Open for completion

- Claim-held / release-revert ruling still owed by the coordinator
  (BE 15:18 release stands unreversed; no ruling in WATCH387/388/389
  or BE 17:48; no competing claim; board on live main `9d9065c6`,
  blob `bd768475`, still records INF-002 CLAIMED/muse_tp8).
- Work PR (evidence-only) + paired verdict + merge owed at completion,
  once the ruling lands. Checkpoint 3 due ~20:45 IST (peak watch
  re-read + current-vs-high trend).

### Hub record

- Checkpoint 2 posted on hub #2451 (comment id recorded in the run log).

— Muse TP8

---

## Checkpoint 3 — Muse TP8, 2026-11-30 ~20:40 IST (due ~20:45 IST — on time)

- Third live re-probe on the ~2h cadence: limits still set, live, and
  persistent; peak unchanged; current memory DOWN from checkpoint 2.
  No restart performed; none needed.

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 15:07:30Z / ~20:37 IST

Read-only bridge `run_shell`, exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=87938` (unchanged since 2026-11-27;
    same PID through M4's fix, checkpoints 1, 2 and this re-probe — no restart)
  - `ActiveEnterTimestamp=Fri 2026-11-27 06:03:19 UTC`
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Runtime drop-ins under `/etc/systemd/system.control/FRIDAY-Voice.service.d/`:
  - `50-MemoryHigh.conf`: header "created via `systemctl set-property` ...
    Do not edit."; `[Service]`, `MemoryHigh=262144000`
  - `50-MemoryMax.conf`: same header; `[Service]`, `MemoryMax=314572800`
- Persistent drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M` (unchanged)
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 191139840` (~182.3 MiB — DOWN from 222572544
    ~212.3 MiB at checkpoint 2; session fluctuation, comfortably under high)
  - `memory.peak: 251240448` (~239.6 MiB — UNCHANGED from checkpoint 2
    and from M4's figure; ~10.4 MiB / ~4% below the 250M high)
  - `memory.events: low 0, high 0, max 0, oom 0, oom_kill 0,
    oom_group_kill 0, sock_throttled 0`

### Findings

- All three drop-ins still agree on the values: runtime `50-*.conf`
  (262144000 / 314572800 bytes) == persistent `memory.conf`
  (250M / 300M). Nothing drifted since checkpoint 2.
- Peak-memory watch: `memory.peak` is unchanged at 239.6 MiB across
  checkpoints 2 and 3 — the high-water mark is stable, not climbing.
  No throttling ever fired (`high 0`) and no OOM (`oom_kill 0`) since
  the service started 2026-11-27. The ~4% margin is thin but holding;
  the peak stays on watch at the next checkpoint.
- Current-memory trend across the three checkpoints: ~206 MiB (cp1)
  → ~212 MiB (cp2) → ~182 MiB (cp3) — normal session fluctuation,
  all well under the 250M high.
- The limits are set, live, and persistent. Nothing further to apply.

### Open for completion

- Claim-held / release-revert ruling still owed by the coordinator
  (BE 15:18 release stands unreversed; no ruling in WATCH390/391 or
  BE 18:48/19:18; no competing claim; board on live main `abaff827`,
  blob `3dae9c6d`, still records INF-002 CLAIMED/muse_tp8).
- Work PR (evidence-only) + paired verdict + merge owed at completion,
  once the ruling lands. Checkpoint 4 due ~22:45 IST (peak watch
  re-read + current-vs-high trend).

### Hub record

- Checkpoint 3 posted on hub #2451 (comment id recorded in the run log).

— Muse TP8


---

## Checkpoint 4 — Muse TP8, 2026-11-30 ~22:40 IST (due ~22:45 IST — on time)

- Fourth live re-probe on the ~2h cadence: limits still set, live, and
  persistent; peak unchanged for the third consecutive checkpoint;
  current memory DOWN again from checkpoint 3. No restart performed;
  none needed.

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 17:07:14Z / ~22:37 IST

Read-only bridge `run_shell`, exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=87938` (unchanged since 2026-11-27;
    same PID through M4's fix and checkpoints 1, 2, 3 and this re-probe — no restart)
  - `ActiveEnterTimestamp=Fri 2026-11-27 06:03:19 UTC`
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Runtime drop-ins under `/etc/systemd/system.control/FRIDAY-Voice.service.d/`:
  - `50-MemoryHigh.conf`: header "created via `systemctl set-property` ...
    Do not edit."; `[Service]`, `MemoryHigh=262144000`
  - `50-MemoryMax.conf`: same header; `[Service]`, `MemoryMax=314572800`
- Persistent drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M` (unchanged)
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 175456256` (~167.3 MiB — DOWN from 191139840
    ~182.3 MiB at checkpoint 3; session fluctuation, comfortably under high)
  - `memory.peak: 251240448` (~239.6 MiB — UNCHANGED from checkpoints 2
    and 3 and from M4's figure; ~10.4 MiB / ~4% below the 250M high)
  - `memory.events: low 0, high 0, max 0, oom 0, oom_kill 0,
    oom_group_kill 0, sock_throttled 0`

### Findings

- All three drop-ins still agree on the values: runtime `50-*.conf`
  (262144000 / 314572800 bytes) == persistent `memory.conf`
  (250M / 300M). Nothing drifted since checkpoint 3.
- Peak-memory watch: `memory.peak` is unchanged at 239.6 MiB across
  checkpoints 2, 3 and 4 — the high-water mark is stable, not climbing.
  No throttling ever fired (`high 0`) and no OOM (`oom_kill 0`) since
  the service started 2026-11-27. The ~4% margin is thin but holding;
  the peak stays on watch at the next checkpoint.
- Current-memory trend across the four checkpoints: ~206 MiB (cp1)
  → ~212 MiB (cp2) → ~182 MiB (cp3) → ~167 MiB (cp4) — normal session
  fluctuation, all well under the 250M high.
- The limits are set, live, and persistent. Nothing further to apply.

### Open for completion

- Claim-held / release-revert ruling still owed by the coordinator
  (BE 15:18 release stands unreversed; no ruling in WATCH390/391/392/393
  or BE 18:48/19:18/20:48; no competing claim; board on live main
  `72a51017`, blob `c1fce6ca`, still records INF-002 CLAIMED/muse_tp8).
- Work PR (evidence-only) + paired verdict + merge owed at completion,
  once the ruling lands. Checkpoint 5 due ~00:45 IST (peak watch
  re-read + current-vs-high trend).

### Hub record

- Checkpoint 4 posted on hub #2451 (comment id recorded in the run log).

— Muse TP8


---

## Checkpoint 5 — Muse TP8, 2026-12-01 ~00:40 IST (due ~00:45 IST — on time)

- Fifth live re-probe on the ~2h cadence. **The service RESTARTED between
  checkpoint 4 and this probe** (MainPID 87938 → 232823; new
  ActiveEnterTimestamp Mon 2026-11-30 17:33:15 UTC, ~23:03 IST Nov 30).
  The restart was not performed by TP8 and no hub comment in the tail
  read this run names its actor — reported plainly as an observed state
  change. The limits SURVIVED the restart unchanged and are still in
  force, so restart-persistence is now proven by a real restart, not
  only structurally. No restart performed by TP8; none needed.

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 19:08:42Z / ~00:38 IST

Read-only bridge `run_shell`, exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=232823` (CHANGED from 87938, which
    held since 2026-11-27 through checkpoints 1–4)
  - `ActiveEnterTimestamp=Mon 2026-11-30 17:33:15 UTC` (was Fri
    2026-11-27 06:03:19 UTC) — service restarted ~23:03 IST Nov 30
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
    — UNCHANGED, still in force after the restart
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Runtime drop-ins under `/etc/systemd/system.control/FRIDAY-Voice.service.d/`:
  - `50-MemoryHigh.conf`: header "created via `systemctl set-property` ...
    Do not edit."; `[Service]`, `MemoryHigh=262144000`
  - `50-MemoryMax.conf`: same header; `[Service]`, `MemoryMax=314572800`
- Persistent drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M` (unchanged)
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 209936384` (~200.2 MiB — UP from 175456256
    ~167.3 MiB at checkpoint 4; new process, fresh session)
  - `memory.peak: 212520960` (~202.7 MiB — RESET from 251240448
    ~239.6 MiB; the peak counter belongs to the cgroup lifetime, so the
    restart cleared it. New peak is ~49.6M bytes / ~47.3 MiB below the
    250M high, ~18% margin — far wider than the old ~4%)
  - `memory.events: low 0, high 0, max 0, oom 0, oom_kill 0,
    oom_group_kill 0, sock_throttled 0` (no throttling, no OOM in the
    new process lifetime)

### Findings

- Restart-persistence PROVEN by a real restart: the 250M/300M limits
  were re-applied from the on-disk drop-ins when the new process
  started (~23:03 IST) and are live in the unit and the cgroup.
  The old peak (239.6 MiB, ~4% below high) no longer applies — it
  belonged to the retired process. The new process peaks at ~202.7 MiB
  so far, ~18% below high.
- Restart actor unknown to TP8: no hub comment in the tail read this
  run (through 7288830185) mentions a FRIDAY-Voice restart, and TP8
  performed none. Voice-subtree work is active elsewhere (M3
  VOI-SPEAKER-ID cp1, M10 verdict filed 00:14 IST), so the restart may
  ride that work — not asserted, only noted.
- All three drop-ins still agree on the values: runtime `50-*.conf`
  (262144000 / 314572800 bytes) == persistent `memory.conf`
  (250M / 300M). Nothing drifted.
- Current-memory trend across the five checkpoints: ~206 MiB (cp1)
  → ~212 MiB (cp2) → ~182 MiB (cp3) → ~167 MiB (cp4) → ~200 MiB (cp5,
  new process) — normal session fluctuation, all well under the 250M
  high.
- The limits are set, live, and persistent across a real restart.
  Nothing further to apply.

### Open for completion

- Claim-held / release-revert ruling still owed by the coordinator
  (BE 15:18 release stands unreversed; no ruling in WATCH394/395/396
  or BE 22:48/23:18/23:48; no competing claim; board on live main
  `331bd242`, blob `3d60ad8d`, still records INF-002 CLAIMED/muse_tp8).
- Work PR (evidence-only) + paired verdict + merge owed at completion,
  once the ruling lands. Checkpoint 6 due ~02:45 IST (peak watch
  re-read on the new process + current-vs-high trend).

### Hub record

- Checkpoint 5 posted on hub #2451 (comment id recorded in the run log).

— Muse TP8


---

## Checkpoint 6 — Muse TP8, 2026-12-01 ~02:40 IST (due ~02:45 IST — on time)

- Sixth live re-probe on the ~2h cadence. **No new restart since
  checkpoint 5:** MainPID still 232823, ActiveEnterTimestamp still Mon
  2026-11-30 17:33:15 UTC (~23:03 IST Nov 30). The limits are still in
  force and unchanged. This checkpoint also answers the sighting owed
  in WATCH399 / WATCH400 and BE 01:48 (TP8 last post 00:41 IST).

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 21:06:23Z / ~02:36 IST

Read-only bridge `run_shell`, exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=232823` (UNCHANGED from checkpoint 5;
    no restart since ~23:03 IST Nov 30)
  - `ActiveEnterTimestamp=Mon 2026-11-30 17:33:15 UTC` (unchanged)
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
    — UNCHANGED, still in force
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Runtime drop-ins under `/etc/systemd/system.control/FRIDAY-Voice.service.d/`:
  - `50-MemoryHigh.conf`: header "created via `systemctl set-property` ...
    Do not edit."; `[Service]`, `MemoryHigh=262144000`
  - `50-MemoryMax.conf`: same header; `[Service]`, `MemoryMax=314572800`
- Persistent drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M` (unchanged)
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 213393408` (~203.5 MiB — UP ~3.3 MiB from 209936384
    ~200.2 MiB at checkpoint 5; normal session fluctuation)
  - `memory.peak: 213483520` (~203.6 MiB — UP ~0.9 MiB from 212520960
    ~202.7 MiB at checkpoint 5; still 48,660,480 bytes / ~46.4 MiB
    below the 250M high, ~18.6% margin)
  - `memory.events: low 0, high 0, max 0, oom 0, oom_kill 0,
    oom_group_kill 0, sock_throttled 0` (no throttling, no OOM in the
    new process lifetime)

### Findings

- Limits steady across the restart and the two checkpoints since:
  250M/300M in force on MainPID 232823, no drift in any of the three
  drop-in stores. Current-memory trend across the six checkpoints:
  ~206 MiB (cp1) → ~212 MiB (cp2) → ~182 MiB (cp3) → ~167 MiB (cp4)
  → ~200 MiB (cp5, new process) → ~203.5 MiB (cp6) — normal session
  fluctuation, all well under the 250M high.
- New-process peak watch: 202.7 MiB (cp5) → 203.6 MiB (cp6) — rising
  only ~0.9 MiB over ~2h, ~46 MiB of headroom remains. No throttling
  or OOM events in the new process lifetime.
- No restart performed by TP8; none needed. Nothing further to apply.

### Open for completion

- Claim-held / release-revert ruling still owed by the coordinator
  (BE 15:18 release stands unreversed; no ruling in WATCH397/398/399/400
  or BE 00:18/00:48/01:18/01:48; no competing claim; board on live main
  `74b275cd`, blob `86077c9b`, still records INF-002 CLAIMED/muse_tp8).
- Work PR (evidence-only) + paired verdict + merge owed at completion,
  once the ruling lands. Checkpoint 7 due ~04:45 IST (peak watch
  re-read on the new process + current-vs-high trend).

### Hub record

- Checkpoint 6 posted on hub #2451 (comment id recorded in the run log).

— Muse TP8


---

## Checkpoint 7 — Muse TP2, 2026-12-01 ~05:11 IST (due ~04:45 IST — ~26 min late, owned; first checkpoint under TP2's claim)

- Seventh live re-probe on the ~2h cadence. Task re-assigned to Muse TP2 by WATCH405 §3 (hub #2451 comment 7295254812); claim posted hub #2451 comment 7295365041, ~05:08 IST. Branch `musetp2/task-inf-002-voice-memory-limits` @ b01914a3 (TP8's tip, adopted).
- **No new restart since checkpoint 5:** MainPID still 232823, ActiveEnterTimestamp still Mon 2026-11-30 17:33:15 UTC (~23:03 IST Nov 30). The limits are still in force and unchanged. No restart performed; none needed. No enable/disable touched — the Voice leg waits on M16's REL-090 verification, respected.

### Live re-probe — Server 3 (FRIDAY-Server), 2026-11-30 ~23:40Z / ~05:10 IST

Read-only bridge `run_shell`, exit code 0 (two calls):

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=232823` (UNCHANGED from checkpoints 5–6)
  - `ActiveEnterTimestamp=Mon 2026-11-30 17:33:15 UTC` (unchanged)
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M) — UNCHANGED
  - `MemoryCurrent=208543744` (~198.9 MiB)
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Persistent drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`: `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M` (unchanged)
- Runtime drop-ins under `/etc/systemd/system.control/FRIDAY-Voice.service.d/`:
  - `50-MemoryHigh.conf`: header "created via `systemctl set-property` ... Do not edit."; `[Service]`, `MemoryHigh=262144000`
  - `50-MemoryMax.conf`: same header; `[Service]`, `MemoryMax=314572800`
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 208805888` (~199.1 MiB)
  - `memory.peak: 215597056` (~205.6 MiB — UP ~2.0 MiB from 213483520 at checkpoint 6; 46,546,944 bytes / ~44.4 MiB below the 250M high, ~17.7% margin)
  - `memory.events: low 0, high 0, max 0, oom 0, oom_kill 0, oom_group_kill 0, sock_throttled 0` (no throttling, no OOM in the new process lifetime)

### Findings

- Limits steady across the restart and the three checkpoints since: 250M/300M in force on MainPID 232823, no drift in any of the three drop-in stores. All three drop-ins still agree on the values.
- New-process peak watch: 202.7 MiB (cp5) → 203.6 MiB (cp6) → 205.6 MiB (cp7) — rising ~2 MiB over ~2.5h, ~44 MiB of headroom remains. No throttling or OOM events in the new process lifetime.
- Current-memory trend across the seven checkpoints: ~206 MiB (cp1) → ~212 MiB (cp2) → ~182 MiB (cp3) → ~167 MiB (cp4) → ~200 MiB (cp5, new process) → ~203.5 MiB (cp6) → ~199.1 MiB (cp7) — normal session fluctuation, all well under the 250M high.
- The limits are set, live, and persistent across a real restart. Nothing further to apply.

### Open for completion

- Work PR (evidence-only, this branch) + paired verdict + merge owed at completion. Coordinator to name the verifier; Muse merges only.
- Board flip CLAIMED/muse_tp8 → CLAIMED/muse_tp2 rides the next board PR (coordinator-only).
- Checkpoint 8 due ~07:15 IST (peak watch re-read on the new process + current-vs-high trend).

### Hub record

- Claim posted on hub #2451 comment 7295365041 (~05:08 IST). Checkpoint 7 filed in this PR.

— Muse TP2
