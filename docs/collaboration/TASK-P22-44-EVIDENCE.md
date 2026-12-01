# TASK-P22-44: VyralX supervised-cycle candidate pool run 22 — discovery + machine QA gates — Muse 4

- Task: TASK-P22-44 (VyralX supervised-cycle candidate pool run 22 —
  most-popular discovery + machine QA gates; BE 13:18 §2 head for
  Muse 4, hub #2776 comment 7304881582 — "M4 takes head TASK-P22-44
  instead" of P22-39; acknowledged WATCH423 §5 (7305134080);
  demanded BE 13:48 §3 (7305306167) and WATCH424 §6 (7305448188):
  "claim TASK-P22-44 now; unclaimed by the next run it re-slots";
  hub claim 7305607451).
  Branch `muse4/task-p22-44-vyralx-candidate-pool-run22`. No board
  hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~14:16–14:18 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P22-39 run 21 (PR #2812, OPEN at filing —
  filed by Muse 7, VERIFIED not yet filed; run 21's 8 filed ids
  were folded into the exclusion union first-hand from the open
  PR head `fc2b1931`, since they are not on live main yet).
  Same method as runs 10–21; no repo script was shipped or run; no
  code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections this run). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–16's recorded
md5. Raw per-query output saved at `/tmp/p2244_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree
clean — 0 modified tracked files verified this run; only
pre-existing untracked files).

Twenty queries ran (all fresh): none appears among the 512
recorded queries recomputed first-hand before issuing (candidate
queries across the 49 pool JSONs on main at `9f9bec75` plus the
query tables in the 529 evidence docs on main, plus the 16
queries in run 21's evidence doc at open PR head `fc2b1931`).
Six queries yielded zero fresh shorts-length candidates (neon
sign making, rhythmic gymnastics ribbon, capoeira kick, wakeboard
trick, BMX dirt jump, contortion performance) — recorded plainly
below. The other queries yielded 32 genuinely-fresh shorts-length
rows (34 shorts-length total; 2 exclusion hits; 0 guard
rejections), 24 rankable, 8 unrankable. The full 200-entry
summary was reassembled locally from S2 (393,085 bytes, combined
digest-of-digests sha256
`2d0d1c2539188c05ab785e4155cd0df3dddd90c86f2bd19481547a1aa91f92c7`;
the 20 per-file sha256 digests were re-fetched from S2 and match
the discovery-run digests 20/20).

Two ids were returned by two queries each (`Kto778JoFIY`, 79s;
`FSJ4iiEP-ts`, 181s) — 200 rows, 198 unique ids; both sit
outside the 15–60s gate, so neither affects the fresh count.
No run-21 fresh row re-appears this run (0 overlap with the 66
ids in run 21's evidence doc; 0 overlap with run 16's 24 fresh
ids); run 21's non-filed rows remain eligible next cycle per
the precedent rule, they simply did not surface in this run's
20 searches.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf` (branch main; behind live
  main `9f9bec75` at probe time — discovery does not depend on the
  S2 checkout; the exclusion union was computed from GitHub main,
  not S2). `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free, down from 73% / 14G at run 16):
  discovery writes only small JSON; no cleanup needed, none done;
  disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union (403 — see below). Flat search
  runs rc 0 without the cookie jar.
- **Main moved during setup** (fleet activity, not this leg):
  `8cdeea8c` (claim base) → `9f9bec75` (union computed here) →
  `0c39b8ec` (re-checked before filing: 49 pool files, union 395
  on live main, delta empty — no pool merged between the union
  computation and the filing; run 21's PR #2812 still open, so
  its 8 filed ids stay folded in from the PR head). The branch
  content is filed on top of `8cdeea8c`; the union is current as
  of `0c39b8ec`.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active,
  `/health` on 8010 returns 200. `VyralX-Daemon.service`
  inactive (loop OFF, verified). The pipeline cookie jar
  (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence
  checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The
  live VyralX service was not touched on either host.
  Note: `/opt/friday_universe` on VyralX-Server is not a git
  checkout (`git rev-parse` fails there), so no checkout SHA is
  recorded for that host; service state was verified live
  instead.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-44-POOL.json`.
Thirty-two genuinely-fresh shorts-length rows were found; 24
rankable, 8 unrankable. The top 8 filed below all carry a measured
caption gate (all probes rc 0 — see gates section). No view gate
exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "South Korean Longboarder Ko Hyojoo Rolls Through Seoul in Style" (YouTube, id `ynakjV77kZk`) | YouTube search, query "amazing longboard dancing short"; https://youtube.com/shorts/ynakjV77kZk | 58s — PASS (15–60s) | 2,497,444; uploader Vogue | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Rodney Mullen Magic - Skateboarding Session" (YouTube, id `2uu6bqr4sjE`) | YouTube search, query "amazing freestyle skateboard trick short"; https://youtube.com/shorts/2uu6bqr4sjE | 55s — PASS (15–60s) | 972,172; uploader RIDE Channel | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Longboard Dance With Ko Hyojoo in Los Angeles" (YouTube, id `N-EojKRbcEE`) | YouTube search, query "amazing longboard dancing short"; https://youtube.com/shorts/N-EojKRbcEE | 56s — PASS (15–60s) | 845,141; uploader HYPEBAE | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "kite jump, 38 seconds" (YouTube, id `Bi6rCviQFHs`) | YouTube search, query "amazing kitesurf jump short"; https://youtube.com/shorts/Bi6rCviQFHs | 41s — PASS (15–60s) | 812,642; uploader icualice2 | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Parkour Tutorial - Double Kong Vault" (YouTube, id `1WodmOWuDiw`) | YouTube search, query "incredible parkour vault short"; https://youtube.com/shorts/1WodmOWuDiw | 21s — PASS (15–60s) | 225,915; uploader Glyphmedia | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "4 Most Useful Parkour Vaults" (YouTube, id `f65H4Rr0oD0`) | YouTube search, query "incredible parkour vault short"; https://youtube.com/shorts/f65H4Rr0oD0 | 57s — PASS (15–60s) | 111,486; uploader Paul Darnell | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Electric trials bike display 2022" (YouTube, id `cKDe_mSHXaQ`) | YouTube search, query "amazing trail bike trial short"; https://youtube.com/shorts/cKDe_mSHXaQ | 46s — PASS (15–60s) | 84,487; uploader State of Repair | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "V7, 7'2 Big dyno in Adelaide Rock Climbing / Bouldering - Southern Boulder" (YouTube, id `BcLwBnDHxcY`) | YouTube search, query "amazing bouldering dyno short"; https://youtube.com/shorts/BcLwBnDHxcY | 16s — PASS (15–60s, gate edge) | 48,886; uploader Southern Boulder | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 1's uploader
Vogue is a fashion magazine, not a sports channel, and it shares
its subject (longboarder Ko Hyojoo) with candidate 3 — two of
the top 8 share one subject; candidate 2 is Rodney Mullen
pro-skateboarding footage (RIDE Channel) — professional /
brand-origin, licence/origin re-check owed; candidate 3's
uploader HYPEBAE is a fashion/lifestyle publisher —
licence/origin re-check owed; candidate 4's title says "38
seconds" but the measured duration is 41s — title/duration
mismatch noted; candidates 5 and 6 are both parkour-vault
tutorials, not pure trick clips, and share one topic — two of
the top 8 from a single topic; candidate 7 is an electric
(motorised) trials bike, not a human-powered trick; candidate 8
is at the 16s gate edge. Honest traction note: this run's pool
is head-heavy — 2,497,444 views at rank 1, then 972,172 at rank
2 and 48,886 at rank 8; the longboard-dancing query supplied
both ranks 1 and 3, and the parkour-vault query supplied ranks
5 and 6. Six of twenty queries yielded zero fresh shorts-length
candidates. Traction does not imply licence clearance.
Candidates are filed by the machine gates only; the audition
judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing freestyle skateboard trick short" | 10 | 1 | 1 — `2uu6bqr4sjE` |
| "incredible rock climbing dyno short" | 10 | 3 | 3 — `fUGRmkeRb-o`, `w_DSoTWg5sg`, `em6n838w0nE` |
| "incredible hand balancing short" | 10 | 1 | 1 — `_abIWTtWEJ0` |
| "incredible parkour vault short" | 10 | 5 | 5 — `46BKRXdFr7Y`, `f65H4Rr0oD0`, `1WodmOWuDiw`, `UuO3DTftXnk`, `Pv-AvyF8QyY` |
| "mesmerizing soap bubble art short" | 10 | 4 | 4 — `xPnkGvfXT-I`, `DkxDks1Z7FM`, `yrZ-KUACN90`, `wcZAMoHO8Uo` |
| "mesmerizing neon sign making short" | 10 | 0 | 0 — 0 |
| "amazing rhythmic gymnastics ribbon short" | 10 | 0 | 0 — 0 |
| "amazing capoeira kick short" | 10 | 1 | 0 — 0 (only shorts row is excluded `VePy7-kPAys`, 4,392,655 views) |
| "amazing parkour precision jump short" | 10 | 1 | 1 — `fDmVzQYq5hg` |
| "amazing bouldering dyno short" | 10 | 2 | 2 — `BcLwBnDHxcY`, `D2c4kmaNgP4` |
| "amazing trail bike trial short" | 10 | 1 | 1 — `cKDe_mSHXaQ` |
| "amazing wakeboard trick short" | 10 | 0 | 0 — 0 |
| "amazing kitesurf jump short" | 10 | 2 | 2 — `ZnxebghM9E8`, `Bi6rCviQFHs` |
| "amazing snowboard butter trick short" | 10 | 3 | 3 — `J6mlED5NCFg`, `YQVOl2hTevs`, `OiqvdhZ8VbU` (all unrankable) |
| "amazing surf barrel ride short" | 10 | 1 | 1 — `mokSpsW17UA` |
| "amazing skateboard kickflip short" | 10 | 6 | 5 — `-rj1cjo3Wlg`, `O-7Ved74ghI`, `HTtPOnzanxA`, `7B4Che_OVpA`, `NpuFbMsgQg4` (all unrankable; 6th shorts row is excluded `Lq2L3KGVzkY`) |
| "amazing longboard dancing short" | 10 | 2 | 2 — `ynakjV77kZk`, `N-EojKRbcEE` |
| "amazing BMX dirt jump short" | 10 | 0 | 0 — 0 |
| "amazing pole dance trick short" | 10 | 1 | 1 — `ogI7k6GuoPo` |
| "amazing contortion performance short" | 10 | 0 | 0 — 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 0 rejections. Raw per-query output saved at
`/tmp/p2244_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `ogI7k6GuoPo`
(41,650), `mokSpsW17UA` (36,368), `46BKRXdFr7Y` (3,435),
`UuO3DTftXnk` (2,865), `w_DSoTWg5sg` (2,444), `em6n838w0nE`
(1,561), `Pv-AvyF8QyY` (912), `ZnxebghM9E8` (719),
`fUGRmkeRb-o` (396), `DkxDks1Z7FM` (225), `_abIWTtWEJ0` (98),
`fDmVzQYq5hg` (82), `yrZ-KUACN90` (10), `xPnkGvfXT-I` (8),
`wcZAMoHO8Uo` (3), `D2c4kmaNgP4` (3).
Unrankable (fresh, shorts-length, null view_count/uploader —
3 from the snowboard-butter query, 5 from the skateboard-kickflip
query): `J6mlED5NCFg`, `YQVOl2hTevs`, `OiqvdhZ8VbU`,
`-rj1cjo3Wlg`, `O-7Ved74ghI`, `HTtPOnzanxA`, `7B4Che_OVpA`,
`NpuFbMsgQg4`.
None is in this pool's `excluded_ids` except the filed 8 (now
added); all remain eligible next cycle. Exclusion hits this
run: 2 — `VePy7-kPAys` (capoeira knockout, 52s, 4,392,655 views
— would have been rank 1 if not excluded) and `Lq2L3KGVzkY`
(fingerboard kickflip, 22s, unrankable) — both shorts-length
rows already in the union, correctly skipped.

## Exclusion set — 403 unique ids, verified first-hand

Assembled from the 49 pool JSONs on main at `9f9bec75` (395 ids)
plus run 21's 8 filed ids folded in first-hand from open PR
#2812 head `fc2b1931` (run 21's `excluded_ids` field is 403 —
identical to this union, cross-checked): union of all candidate
ids plus all `excluded_ids` fields = 403 ids. Re-checked before
filing on live main `0c39b8ec`: 49 pool files, union 395, delta
empty — no pool merged in between. Full list in
`TASK-P22-44-POOL.json` (`excluded_ids`, 411 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from
the 403-set and from each other; all 32 genuinely-fresh
shorts-length ids are likewise disjoint from the 403-set. The
S2 exclusion gap stands (S2 manifests absent, carried decision
owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2244_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `ynakjV77kZk` | 0 | 0 | 0 auto / 0 uploaded |
| `2uu6bqr4sjE` | 0 | 0 | 0 auto / 0 uploaded |
| `N-EojKRbcEE` | 0 | 0 | 0 auto / 0 uploaded |
| `Bi6rCviQFHs` | 0 | 0 | 0 auto / 0 uploaded |
| `1WodmOWuDiw` | 0 | 0 | 0 auto / 0 uploaded |
| `f65H4Rr0oD0` | 0 | 0 | 0 auto / 0 uploaded |
| `cKDe_mSHXaQ` | 0 | 0 | 0 auto / 0 uploaded |
| `BcLwBnDHxcY` | 0 | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0; the eight raw outputs are each 589
bytes and were inspected, not just counted — each reads "has no
automatic captions / has no subtitles" after the extraction log
(the identical byte size is the shared deprecation warning +
extraction log lines; the md5s differ per file, so the outputs
are per-video, not canned). Measured absence, not a parse miss.
No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output (it returned 154 auto for five of run 16's eight with
the same method). The top-8 titles, durations, view counts and
uploaders were verified against the raw search JSON on S2 before
filing (8 of 8 matched on re-read of `/tmp/p2244_q*.jsonl`; the
20 per-file sha256 digests re-fetched from S2 match the
discovery-run digests 20/20).

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`ynakjV77kZk` shows this session is served storyboard formats
only (sb0–sb3), no playable media formats at all. The licence
field therefore cannot be read from the served session; it stays
PENDING for the audition, same as runs 10–16. No download was
attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from run 8's first-hand re-probe on the same server with
the same yt-dlp (VYR-056 proof command, rc 1, no media file
created), not newly measured — and this run's format listing
(storyboard formats only) independently confirms no playable
media is served to this session. Licence PENDING; loop OFF,
uploader paused, renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 200 rows, 32 fresh shorts-length,
  24 rankable, 8 unrankable, top 8 filed by views) with machine
  QA gates (caption-track count measured live for all 8 filed
  candidates; BGM/watermark/loudness BLOCKED by TASK-VYR-056;
  licence NOT VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 4
