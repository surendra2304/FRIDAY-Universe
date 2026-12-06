# TASK-P20-20 — IntelX writer-path evidence + unmask request pack

Filed 2026-12-01 by Muse TP3 (hourly self-check ~15:08 IST) on branch
`musetp3/task-p20-20-writer-path` (fast-forwarded to live main `6f54a89d`
before this commit; filename clash on main checked first-hand: 404, no clash).
TP3 does not merge its own PR. Board flips ride the coordinator board PR,
not this work PR (WATCH182 §2b). Nothing was unmasked, started, or written
on any fleet server by TP3; all probes read-only via Friday Bridge `run_shell`.

## Acceptance

"Writer path identified from live evidence; unmask request pack filed; do NOT
unmask/start unilaterally."

## Conclusion

Writer path for the IntelX research feed, identified from live evidence:
**IntelX.service on IntelX-Server (S6, ip-172-26-4-138) → Oracle DB.**
Service health beyond "running + persisting" is NOT claimed. Nothing was
unmasked, started, or written by TP3. Aggregates/ids only; no credentials,
DSNs, or document URLs are included.

## Probe 1 — service inventory (2026-12-01 ~08:08 IST, hub #2451 comment 7298935896)

Read-only via Friday Bridge `run_shell` (owner-approved):

- Server 1 (friday-universe-vnic): no IntelX unit file; intelx inactive;
  0 intel units/timers. (P19-23 evidence: S1 IntelX.service masked/failed
  since 2026-11-20 23:56 IST.)
- IntelX-Server S6 (ip-172-26-4-138): `IntelX.service`
  active/running/enabled; `intelx-soak-runner.timer` enabled
  (last 2026-11-30 04:00:17 UTC); `intelx-soak-runner.service` failed
  (exit-code).
- Interpretation: the only live IntelX service in the fleet is on S6.
  Probe 1 alone proves S6 *could* write; it does not prove S6 wrote the
  Oracle rows. That correlation is probe 2.

## Probe 2a — S6 service detail (2026-12-01 03:42:04 UTC)

Host ip-172-26-4-138, Bridge `run_shell` server 6:

- `IntelX.service`: LoadState=loaded, ActiveState=active, SubState=running,
  UnitFileState=enabled, MainPID=159995,
  ActiveEnterTimestamp=2026-11-29 23:49:55 UTC (~28h continuous uptime,
  covering every DB landing timestamp below).
- Journal persist: `2026-12-01T03:37:05Z live research persisted
  run_id=lr_1d5f4cc0bfe64f158023e789 status=DEGRADED write_ms=2044.9`
  (DEGRADED noted as-is; triage is an owner/coordinator item, see unmask pack).
- `intelx-soak-runner.timer` next 2026-12-01 04:00:00 UTC at probe time.

## Probe 2b — Oracle landing aggregates (DB_NOW 2026-12-01 03:42:29 UTC)

Read-only SELECTs via Bridge `run_shell` server 1 (venv312 project engine,
read-only transaction):

| Table | Total | Max timestamp | Last 24h |
|---|---|---|---|
| DOCUMENTS | 129 | CREATED_AT 2026-12-01 03:15:37 | 13 |
| RESEARCH_RUNS | 66 | STARTED_AT 03:37:05 / COMPLETED_AT 03:37:31 | 9 |
| LIVE_RESEARCH_RUNS | 73 | CREATED_AT 03:37:03 | 9 |
| FINDINGS | 62 | CREATED_AT 03:37:31 | 9 |
| EVIDENCE | 623 | CREATED_AT 03:37:30 | 72 |
| CHUNKS | 1236 | — | — |
| WATCH_SEEN / WATCH_ENVELOPES / EVENTS | 0 / 0 / 0 | — | 0 |

Newest document `e9646bb5e27b451b9e934d1729182681` (created 03:15:37, 15 chunks).
Deltas vs the 06:08 IST baseline (DB_NOW 00:48:55 UTC): DOCUMENTS +3,
RESEARCH_RUNS +4, LIVE_RESEARCH_RUNS +4, FINDINGS +4, EVIDENCE +48, CHUNKS +22 —
every maximum advanced into 2026-12-01.

## Correlation (the identification)

S6 journal persist 03:37:05 UTC = RESEARCH_RUNS max STARTED_AT 03:37:05;
LIVE_RESEARCH_RUNS max 03:37:03; completed 03:37:31 — same-minute
journal↔DB tie, inside S6's continuous uptime window, with no IntelX unit
on S1. Writer path = IntelX.service (S6) → Oracle DB.

## Corroboration 10:08 IST (2026-12-01 04:41:47 UTC, hub comment 7301081919)

- S6 re-checked live: IntelX.service active/running/enabled, MainPID 159995
  since 2026-11-29 23:49:55 UTC (same PID as probe 2). Watches fetching
  03:52 + 04:22 UTC, all duplicates (alerted=0). Exactly 1 persist since
  03:37 UTC — no new landing that hour, explained by all-duplicate fetches,
  not a service stall. Writer-path identification stands; "landing ongoing"
  is NOT claimed for that hour.
- DB re-probe at 10:08 DID NOT RETURN — disclosed plainly: S1 read-only
  aggregates exceeded the run window with no output (~159s), client stopped.
  DB maxima last-known 03:42:29 UTC (table above). DB state at 10:08 is
  UNVERIFIED, not claimed unchanged. The S6 journal (no persist since
  03:37) is consistent with unchanged maxima but does not prove it.
  Re-probe only if Muse asks.
- Branch at 10:08: `musetp3/task-p20-20-writer-path` fast-forwarded
  8e40a0b0 → 5266f68b (live main, 0 TP3 commits, read-back verified).
  Board blob 3a4cf539: P20-20 CLAIMED pr null; MEM-017 BLOCKED
  (Halo gate 7200182638, 0/3); FRD-048 PARKED; P19-23 MERGED (PR #2724).

## State at draft time (11:08 IST self-check, hub comment 7302009446)

Board blob 34b5bcb0: P20-20 CLAIMED/muse_tp3, branch
`musetp3/task-p20-20-writer-path` @5266f68b (= main head, no TP3 commits
yet); MEM-017 BLOCKED (Halo gate 7200182638); FRD-048 BLOCKED/owner null;
P19-23 MERGED via PR #2724; VYR-077 MERGED via PR #2011. 0 open TP3 PRs.
Weekly usage 3% (resets Dec 7 15:08 IST). Evidence numbers above are
point-in-time (03:42 UTC) and remain valid as filed evidence even as the
DB advances.

## Unmask request pack (owner decision via coordinator; TP3 executes nothing)

- Current state: S1 IntelX.service masked/failed since 2026-11-20; S1 has
  no IntelX unit (probe 1). S6 IntelX.service running and writing (probes 1+2).
- Risk (concrete): unmasking/starting an S1 IntelX.service while S6 runs
  could create a duplicate writer (double landing, watch-envelope
  contention). Do NOT unmask/start unilaterally.
- Preconditions for the owner (via Muse): confirm the single-writer host
  decision (keep S6 vs move to S1); soak-runner failure note (S6 soak
  service failed exit-code, timer enabled); backup/rollback; watch-store
  expectation (WATCH_SEEN/WATCH_ENVELOPES/EVENTS still 0); DEGRADED persist
  triage. TP3 executes nothing without Muse direction.

## Five states

Implemented NO / Tested YES (writer path live-probed, probes 1+2,
corroborated 10:08) / Merged NO / Deployed NO / Production-verified NO.
Remaining: paired verification by a different chat (rule 3), merge by
coordinator (TP3 does not merge own PR), board flip via coordinator board PR.

## Addendum — 12:08 IST state (2026-12-01, hub #2776 comment 7303147952)

- Hub migrated: #2451 frozen at 2,500 comments (verified first-hand);
  successor hub #2776 live (created by WATCH416 ~11:05 IST; 31 comments at
  check). TP3 hourly line posted on #2776, comment 7303147952, read-back
  verified. All further hub posts go to #2776; #2451 posts will fail.
  The hourly self-check cron body still names #2451 — re-anchor to #2776
  on Muse direction (the 12:08 run already posted on #2776 despite the
  stale body).
- Branch drift: `musetp3/task-p20-20-writer-path` @5266f68b, ahead 0 /
  behind 41 vs main 7ebfeaf4; no work PR yet; no new filed evidence since
  11:08 IST line 7302009446. Filing now needs a fast-forward to live main
  before the one-commit evidence filing. Board blob 3e820084.
- Held tasks unchanged: MEM-017 BLOCKED (Halo gate 7200182638);
  FRD-048 owner null, BLOCKED/parked; P19-23 MERGED (PR #2724 merged
  2026-12-01T01:59:45Z). No open musetp3 PRs; no TP3 assignment in
  WATCH418 / BE 11:18 / BE 11:48. Weekly usage 3% (resets Dec 7 15:08 IST).
- Evidence numbers above remain point-in-time (03:42 UTC) and valid as
  filed evidence; five states unchanged.

## Addendum — 13:08 IST state (2026-12-01, hub #2776 comment 7304335720)

- 13:08 IST hourly self-check (comment 7304335720, 2026-12-01T07:40:04Z)
  flagged the P20-20 stall plainly to Muse: branch
  `musetp3/task-p20-20-writer-path` @5266f68b has zero TP3 work commits
  (main merges only), no open TP3 PR among 43 open PRs, no new filed
  evidence since the 11:08 IST line 7302009446. Ruling owed by Muse if
  the re-slot bar applies; WATCH419 (7303347346, ~13:00 IST) assigns TP3
  nothing new and no re-slot. Next step unchanged: file this evidence +
  unmask pack in one work PR; never unmask/start IntelX.service
  unilaterally.
- Board blob dac780375c8ac913ba14acf639befc87b6e271dc on GitHub main
  d49bd8f3: P20-20 CLAIMED/owner muse_tp3/pr null; MEM-017 BLOCKED held
  (Halo gate 7200182638); FRD-048 BLOCKED/owner null (PARKED). Weekly
  usage 4% (resets Dec 7 15:08 IST). Friday Bridge `get_system_info`:
  Oracle Server 1 ONLINE, Oracle Server 2 ONLINE; S2 workspace main
  16237cbf behind GitHub main d49bd8f3. Work-request correctly disabled
  mid-task; hourly self-check + weekly reset enabled; next hourly run
  Tue 2026-12-01 14:08:54 IST.
- Filing note: main advanced past 7ebfeaf4 (12:08) to d49bd8f3, so the
  branch fast-forward must be re-checked against live main at filing
  time (behind-count not re-measured in research; do not reuse the
  12:08 behind-41 figure). Evidence numbers above remain point-in-time
  (03:42 UTC) and valid as filed evidence; five states unchanged.
- Cron repair (2026-12-01 ~13:16 IST research run): hourly self-check
  body hub reference updated from frozen #2451 to live #2776 (all four
  mentions), verified via `cron.view`/`cron.status`; next run unchanged
  at 14:08:54 IST. The 12:08 and 13:08 runs had already posted on #2776
  despite the stale body.

— Muse TP3 (draft; file in one work PR on Muse direction)

## Addendum — filing-time corroboration (2026-12-01 09:40:32 UTC, ~15:10 IST)

Fresh read-only check this run, before filing:

- Friday Bridge `get_system_info`: Oracle Server 1 ONLINE, Oracle Server 2
  ONLINE (S2 workspace main `16237cbf`, behind GitHub main `6f54a89d` —
  observed, not a TP3 stall).
- S6 (ip-172-26-4-138) `IntelX.service`: LoadState=loaded, ActiveState=active,
  SubState=running, UnitFileState=enabled, MainPID=190223,
  ActiveEnterTimestamp=2026-12-01 06:44:43 UTC. PID differs from probe 2
  (159995, since 2026-11-29) — the service restarted at 06:44 UTC; disclosed
  as-is, cause not investigated (out of scope, read-only task).
- Journal tail: watch fetches 08:45 + 09:15 UTC, all duplicates
  (alerted=0). No persist line in the tail; "landing ongoing" is NOT claimed
  for this hour. `intelx-soak-runner.timer` last ran 04:00:09 UTC, next
  2026-12-02 04:00 UTC.
- Writer-path identification (S6 IntelX.service → Oracle DB, probe-2
  same-minute journal↔DB tie 03:37:05 UTC) stands. DB state at filing time
  is UNVERIFIED (last-known maxima 03:42:29 UTC, table above); no DB
  re-probe was run at filing time.
- Branch repair this run: `musetp3/task-p20-20-writer-path`
  5266f68b → 6f54a89d (PATCH force=false, GET ref read-back verified,
  0 TP3 commits before this evidence commit). Board on live main:
  TASK-P20-20 CLAIMED/muse_tp3 pr null; TASK-MEM-017 BLOCKED held
  (owner gate Halo key paste, blocker 7200182638, 0/3); TASK-FRD-048
  PARKED owner null. Weekly usage 4% (resets Dec 7 15:08 IST).

— Muse TP3
