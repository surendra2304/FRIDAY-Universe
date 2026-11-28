# TASK-VYR-046: Supervised cycle 3 candidate pool — fresh most-popular discovery per category + machine QA gates — Muse TP14

- Task: TASK-VYR-046 (VyralX supervised cycle 3 candidate pool — fresh
  most-popular discovery per category + machine QA gates caption-track/BGM/
  watermark/loudness). Branch
  `musetp14/task-vyr-046-supervised-cycle-3-candidate-pool` (claimed
  2026-11-28 ~16:25 IST, hub #2045 comment 7238238769; assignment in
  coordinator WATCH269 §C, hub 7238212243). Board record: P2, owner
  muse_tp14, CLAIMED (flip rides coordinator board PR #2338 per the claim;
  WATCH270 §B: #2338 is DIRTY; WATCH271 §B: replacement rebase rides
  WATCH272 (first item) — no board hunk in this PR; board flips are
  coordinator-only, ruling 7200564540 §3).
- Discovery run: 2026-11-28 ~17:29–17:31 IST, on S2 via bridge `run_shell`
  (host friday-universe-vnic-2, standing clearance 7200564540). Loop stays
  OFF, uploader paused, renders held unlisted; no renders in this task —
  pool refresh only.
- Pattern: TASK-VYR-094 run 3 (Muse TP14, PR #2131 line) and the VYR-091
  run 2 / VYR-086 run-6 pools; VYR-046 is the cycle-3 pool the Nov 24
  blocker had held since 2026-11-24 ~04:30 IST.
- **2026-11-24 blocker — CLEARED for discovery, not inherited:** the
  blocked-head record (yt-dlp ytsearch read timeouts, 2 sequences x 3
  retries, zero results) does NOT reproduce. All 6 fresh queries returned
  10 results each, rc 0, in ~35s total. The remaining block is only the
  download path (media gates), re-probed live this run — see below.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `608fa7e6` (Muse 5 EARN-053 checkout — a
  shared checkout; not this task's branch). Working tree: pre-existing
  untracked scratch only (other workers' `.venv-*-ci` dirs, bridge
  rollback scripts) — left as found; tracked tree clean before and after
  this run. No S2 change made (only `/tmp/vyr046_q{0..5}.jsonl` scratch).
- `yt-dlp` venv 2026.10.21 (`/opt/friday_universe/venv/bin/yt-dlp`);
  niche guard present
  (`VyralX/app/services/niche_guard.py`, TASK-VYR-065).
- **`VyralX/data/` is ABSENT on S2** (same as VYR-091/VYR-094):
  `rejected_sources.json`, `published_shorts_manifest.json`,
  `viral_loop_manifest.jsonl` and `youtube_cookies.txt` are all gone.
  Exclusion set loaded this run: the 70-id repo union (see below) — no S2
  manifests back it. Discovery ran without a cookie jar on S2 (all 6
  queries rc 0, no bot-block).
- **VyralX-Server (server 5) is LIVE** (verified this run ~17:30 IST):
  host `ip-172-26-12-48`, `VyralX.service` loaded active running,
  `/health` on 8010 returns 200. The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`, 3146 bytes, Nov 28 08:21) EXISTS
  there — it is what unblocks the caption-track leg below.
- Route note: discovery ran on S2 per the VYR-055/086/087/088/089/091/094
  precedent (flat-playlist search is service-independent); the
  caption-track gates ran on VyralX-Server, where the cookie jar lives.
  The live VyralX service itself was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-VYR-046-POOL.json`.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Stippling Background Metal Engraving Axe" (YouTube, id `XAA2hjs3J1A`) | YouTube search, query "satisfying metal engraving art short"; https://youtube.com/shorts/XAA2hjs3J1A | 54s — PASS (15–60s) | 3,070; uploader ASkobi Designs | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Make a steel ruler by laser engraving machine" (YouTube, id `Xa7BQ61IDoo`) | YouTube search, query "satisfying metal engraving art short"; https://youtube.com/shorts/Xa7BQ61IDoo | 19s — PASS | 256; uploader Engraving Machine | Duration PASS; niche guard PASS; caption-track MEASURED 161 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Is This the Easiest DIY Engraving Hack? (Electrolytic Etching) ( VID 032 )" (YouTube, id `_MIYNGQTQGI`) | YouTube search, query "satisfying metal engraving art short"; https://youtube.com/shorts/_MIYNGQTQGI | 33s — PASS | 85; uploader MindLab | Duration PASS; niche guard PASS; caption-track MEASURED 161 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Satisfying Ice Carving Art: Soaring Eagle Out of Clear Ice" (YouTube, id `3V9_TYPPXXM`) | YouTube search, query "satisfying ice sculpting art short"; https://youtube.com/shorts/3V9_TYPPXXM | 40s — PASS | 34; uploader Space Mining & Off-World Economy | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "LIVE Ice Carving - Jeep Sculpture" (YouTube, id `XmNDLa879UU`) | YouTube search, query "satisfying ice sculpting art short"; https://youtube.com/shorts/XmNDLa879UU | 52s — PASS | 14; uploader ICE sculpture INC. | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Quilling Paper Art Tutorial \| Arts,Crafts,Flowers,Home Decor,3d Arts & More" (YouTube, id `8hvbnj6JcVo`) | YouTube search, query "mesmerizing paper quilling art short"; https://youtube.com/shorts/8hvbnj6JcVo | 19s — PASS | 6; uploader KAN QUILLING | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Actor to Icon – Chris Hemsworth & Thor Laser-Engraved Side by Side" (YouTube, id `cwTx11zveug`) | YouTube search, query "satisfying metal engraving art short"; https://youtube.com/shorts/cwTx11zveug | 19s — PASS | 2; uploader signature cut and engrave | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1 has no caption tracks and
tops a low-traction pool; candidate 2 is a machine-demo format (laser
engraver product demo); candidate 3 is a DIY how-to format; candidate 4's
channel name is unrelated to its content (space-mining channel carrying
ice carving) — licence/origin re-check owed at QA; candidate 5 carries a
branded subject (Jeep) in a live-event recording; candidate 6 is a
tutorial with 6 views; candidate 7 carries a celebrity likeness
(Hemsworth/Thor) — IP/likeness check owed at QA. Honest traction note:
the pool's most-popular ranking tops out at 3,070 views, vs VYR-094's
1.7M — a low-traction pool; five of seven candidates sit under 100 views.

## YouTube discovery: 7 fresh candidates from 60 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "hypnotic glass etching art short" | 10 | 0 | 0 |
| "satisfying metal engraving art short" | 10 | 6 | 4 — `XAA2hjs3J1A`, `Xa7BQ61IDoo`, `_MIYNGQTQGI`, `cwTx11zveug` |
| "mesmerizing paper quilling art short" | 10 | 1 | 1 — `8hvbnj6JcVo` |
| "incredible woodturning lathe art short" | 10 | 0 | 0 |
| "satisfying ice sculpting art short" | 10 | 2 | 2 — `3V9_TYPPXXM`, `XmNDLa879UU` |
| "amazing balloon twisting art short" | 10 | 0 | 0 |

All `yt_rc` 0; no niche-guard rejections (`rejected_niche` 0 on every
query — all 7 fresh candidates kept by the VYR-065 guard, run first-hand
locally before and after the search); `excluded_known` 70 on every query.
The three zero-yield queries surfaced long-form compilations only (same
pattern as VYR-053/055/057/091/094). All 6 queries were guard-checked
first-hand locally before issuing (all ALLOW under the VYR-065 guard, run
against the guard file from main); none repeats any query used by VYR-055
(base script), VYR-086, VYR-088, VYR-091 or VYR-094. Raw per-query output
saved at `/tmp/vyr046_q{0..5}.jsonl` on S2.

Exclusion audit (re-identified first-hand from the raw dumps, not
inferred): the metal-engraving query's 2 non-fresh shorts-length rows are
`X8EmWgGAUak` (19s, 22 views) and `OKFHC1NDmnI` (18s, 31 views) — both in
the 70-id exclusion set. No duplicates in any query.

## Exclusion set — 70 unique ids, verified first-hand

The VYR-094 66-id repo union plus VYR-094's 4 fresh ids (`3XkUszjfkSo`,
`CF8sbQkZQ2c`, `rRy-Ei6RvyU`, `SFFxtmdc9SE`); full list in
`TASK-VYR-046-POOL.json` (`excluded_ids`). Pool disjointness: the 7 fresh
ids are disjoint from the 70-set (enforced at search time and re-checked
against the filed pools) and from each other. The 84-ID S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED (live this run); BGM/watermark/loudness still BLOCKED

Caption-track count ran live on VyralX-Server (server 5) this run
(~17:30 IST), `yt-dlp --list-subs` with the pipeline cookie jar, one call
per candidate, all rc 0:

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `XAA2hjs3J1A` | none ("has no automatic captions") | 0 | 0 / 0 |
| `Xa7BQ61IDoo` | 161 languages listed (incl. en English) | 0 | 161 auto / 0 uploaded |
| `_MIYNGQTQGI` | 161 languages listed (incl. en English) | 0 | 161 auto / 0 uploaded |
| `cwTx11zveug` | none | 0 | 0 / 0 |
| `8hvbnj6JcVo` | none | 0 | 0 / 0 |
| `3V9_TYPPXXM` | none | 0 | 0 / 0 |
| `XmNDLa879UU` | none | 0 | 0 / 0 |

Reading note: the 161 is YouTube's auto-caption + auto-translation list
for the video (auto-generated captions present, original language incl.
en); it is not 161 authored caption files. No caption-count pass
threshold exists in the board record, so counts are filed as measured
data for the audition, not as pass/fail. Control: the same probe on
run-6 candidate `bRfoNfGBL1o` also returns a real answer (no automatic
captions, no subtitles) — the method is not returning canned output, and
it reproduces VYR-094's control reading exactly. Without cookies the same
probe fails at the bot-check (verified on server 5 in VYR-094); the jar
on VyralX-Server is valid and is what unblocks this gate. S2 has no jar,
so the gate cannot run there.

BGM presence, watermark and loudness stay BLOCKED — re-probed this run,
not inherited. One download attempt on VyralX-Server with the VYR-056
proof command (cookies + `--remote-components ejs:github`) on candidate
`XAA2hjs3J1A`: rc 1, no file created. Tail: deno solver ran
(`$deno$stdin.js`, NChallengeInput with 5 challenges) but n-challenge
solving failed; "Some web_embedded client https formats have been skipped
as they are missing a URL. YouTube may have enabled the SABR-only
streaming experiment"; "Only images are available for download";
"ERROR: Requested format is not available". Same standing failure as
VYR-056 (Nov 24) and VYR-094 (Nov 27); VYR-056 leg CLOSED as unachievable
(coordinator ruling 4); WATCH151 ruling 1 (gates PENDING/BLOCKED
acceptable, proceed) stands. No download-path repair was attempted (needs
coordinator/owner direction per VYR-056).

## Admin notes

- Branch fast-forwarded this run `3b5091de` → `5a24711f` (current main at
  commit time) before filing, non-force, verified by ref read-back.
- Board flip rides the coordinator board PR (WATCH271 §B: #2338 DIRTY,
  do NOT merge; replacement rebase rides WATCH272, first item) — no board
  hunk in this PR.
- Hub read through BE 17:31 (hub 7238931503, #1542) in full, plus WATCH270
  (7238696632) and WATCH271 (7238842429) in full — no TP14 direction, no
  re-slot. BE 17:31 §E names TP14: VYR-046 progress post owed — answered
  by this run's hub post 7238965105.
- Usage: 18% of free weekly limit (fresh via subscription-status this
  run; reset Dec 3 8:51 PM IST).

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) /
  tested PARTIAL (live discovery 6/6 queries rc 0; caption-track gates
  measured live 7/7 + control; BGM/watermark/loudness BLOCKED on a
  re-probed download path) / merged NO (awaiting peer review/merge) /
  deployed N/A (no service changed; S2 tree left as found) /
  production-verified PARTIAL (pool filed from a real live discovery run +
  measured caption gates; render awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse TP14
