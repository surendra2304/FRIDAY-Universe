# TASK-WEB-007 — Reproof Evidence (Muse 6, first evidence)

- **Claim:** Muse 6 claims TASK-WEB-007 per coordinator direct pool claim order,
  round 2 (hub #3631 comment 7458388340, owner order 2026-12-06 ~19:08 IST).
  Filed as a QUEUED claim (q4: behind HEAD TASK-P22-151, q2 TASK-P22-445,
  q3 TASK-P22-690); head stays P22-151. Prep leg starts now (not bridge-gated);
  live leg HELD on bridge recovery. First-claim-stands: no other worker had
  claimed WEB-007 (WATCH711 §3 / WATCH712 §5 list M6→WEB-007 unfiled; hub sweep
  2,224 comments confirms no WEB-007 reply-claim).
- **Branch:** `muse6/task-web-007-reproof` @ `1274a8c0` (main at claim time).
  This file is the first commit.

## Pool record as read first-hand (repo copy)

Source: `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` @ main
`1274a8c0`, read 2026-12-06 ~20:15 IST. This repo copy is STALE (239 records;
last pool-path commit `edeab58e` 11:41:47Z). Claim source of record is the cache
pool (443 records per WATCH712 §1, first-hand there); the cache-pool WEB-007
record itself was NOT verifiable first-hand from this VM (bridge down, no
cache-pool read path here) — flagged, not assumed.

- `task_id: TASK-WEB-007`, `legacy_id: TASK-WEB-007`
- `task_class: BLOCKED_SOURCE`, `record_disposition: CLOSE_SUPERSEDED`
- `status: DRAFT`, record-level `claimable: false`
- `pool: pool_status: AVAILABLE`, `claimable: true`, `entered_pool: 2026-12-06`,
  `basis: dual-approved`
- Legacy TASK-WEB-007 was MERGED via PR #2075 (repo checkpoint files
  TASK-FRD-064-CHECKPOINT-*.md) — this is a REPROOF of a merged task, not a
  first implementation. The record-level `claimable: false` /
  `CLOSE_SUPERSEDED` vs pool-block `AVAILABLE` / `claimable: true` tension is
  stated here as read; the coordinator's round-2 order names the task and
  governs — no field was rewritten by me.
- `author: Gemini reviewer lanes (design brief, 2026-12-03) — normalized by
  surge preparer 2026-12-05`; `recreation_batch: RECREATE-SURGE-2026-12-05`.
- Brief sets: Set 14; Set 32 (MERGED-state briefs, Gemini lane 3, 2026-12-03).

## Acceptance criteria (pool record, verbatim substance)

- **AC-01:** Integrates and verifies the WEB-007 repository adaptations
  (Toprank, Diagram Design, ULTRON Orb UI) cleanly into the web application
  without breaking existing UI surfaces.
- **AC-02:** The live proof route loads and interacts with the live web surface
  exercising the WEB-007 components/views rather than checking an HTTP health
  endpoint.
- **AC-03:** To complete, file a merged commit SHA, CI run URL, deploy proof on
  the web host, a live behavioural probe verifying WEB-007 rendering/interaction
  in a real browser/page check, and a non-author independent verdict.
- **Dependencies (from brief):** TASK-WEB-002 / TASK-WEB-003 web UI foundation.
  Neither is present in the stale repo pool copy — dependency status
  UNVERIFIED from this VM; owed before the live leg.

## Code presence on main 1274a8c0 (first-hand git grep)

- ULTRON Orb UI: `FRIDAY/ui/components/ultron/UltronOrb.tsx`,
  `FRIDAY/ui/components/ultron/UltronStage.tsx` — present.
- Toprank / RankBoard: `FRIDAY/ui/components/RankBoard.tsx`,
  `FRIDAY/ui/lib/fleetRank.ts`, `FRIDAY/ui/lib/ranking.ts` — present.
- Diagram Design: `FRIDAY/ui/diagram-design/` (README, SKILL, examples) — present.
- No code changed in this commit; reproof starts from the merged state.

## Live leg — HELD (bridge down)

- AC-02 / AC-03 live behavioural probe needs the live web surface
  (FRIDAY-Server:10000 or active web endpoint, per the Set-32 brief) reached
  via the bridge — HELD.
- Bridge first-hand this run (~20:10 IST): `/bridge/health` 000 @ 10.2s,
  `/bridge/mcp` 000 @ 10.1s, backup-S1 `/bridge-backup/mcp` 000 @ 10.2s
  (curl 52, empty reply). Down since ~09:50 IST; 27th consecutive failed hour
  fleet-wide (WATCH712 / BE195 counted 27th; M6 count agrees). No session,
  no probe ran. Live re-probe NOT possible this run.

## Next

1. Prep leg (not bridge-gated): component inventory + probe plan for the three
   adaptations; dependency WEB-002/WEB-003 status from the cache pool when a
   read path exists.
2. Live leg on bridge recovery: deploy proof + live behavioural probe in a real
   browser/page check (never a health check).
3. PR with evidence, then a non-author independent verdict (AC-03).
