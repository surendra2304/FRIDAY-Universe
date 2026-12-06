# TASK-P22-149: VyralX supervised-cycle candidate pool run 38 — discovery + machine QA gates — Muse TP14

- Task: TASK-P22-149 (VyralX supervised-cycle candidate pool run 38 — most-popular
  discovery + machine QA gates caption-track/BGM/watermark/loudness).
  Branch `musetp14/task-p22-149-vyralx-pool-run-38` (claimed 2026-12-02 ~04:55 IST,
  hub #2776 comment 7329459502; assignment WATCH466 §3, hub 7329054163; claim
  confirmed WATCH468 §3). Board record: P1, AVAILABLE/owner null on live main
  at claim (flip to CLAIMED/muse_tp14 rides the Dec 3 consolidated board PR —
  board flips are coordinator-only). Sequel of run 37 P22-138 (Muse 002,
  PR #2973 open); runs 41/42/44 are M8/M7/M4's in parallel — no overlap, this
  run is run 38 only.
- Discovery run: 2026-12-02 ~05:36–05:47 IST, on S2 via bridge `run_shell`
  (host friday-universe-vnic-2). Loop stays OFF, uploader paused, renders held
  unlisted; no renders in this task — pool refresh only.
- Pattern: the P22-series pool runs 26–39 (20 queries, 8 candidates, live
  caption-track gates); craft-family queries this run (animal family mined by
  runs 26–39), same flat-playlist method as TASK-VYR-055/094.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `27683aee`. Working tree: pre-existing untracked
  scratch only (other workers' `.venv-*-ci` dirs, bridge rollback scripts) —
  left as found; tracked tree clean before and after this run.
- `VyralX.service`: **inactive** on S2; `VyralX-Daemon.service`: **inactive**
  (loop OFF, as ordered). Discovery does not depend on the service; no service
  was started or touched by this run.
- `yt-dlp` venv 2026.10.21 (`/opt/friday_universe/venv/bin/yt-dlp`);
  merged flat script `VyralX/scripts/find_viral_candidates_flat.py` md5
  `cfbe41654f0d95ee789b92313045b1d8` — exact match to live main; niche guard
  `VyralX/app/services/niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` —
  exact match to live main (same md5 as runs 11–39).
- **`VyralX/data/` is ABSENT on S2** (same as VYR-094): no cookie jar there.
  Discovery ran without cookies (flat search only, warning on stderr, rc 0 on
  all 20 queries) — the search leg does not need the jar.
- **VyralX-Server (server 5) is LIVE** (verified this run ~05:36 IST):
  host `ip-172-26-12-48`, `VyralX.service` loaded active running,
  `/health` on 8010 returns 200 in 0.002s, `VyralX-Daemon.service` inactive
  (loop OFF). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`)
  EXISTS there (3,146 B, Dec 2 00:05) — it is what unblocks the caption-track
  leg below.
- Route note: discovery ran on S2 per the VYR-055/086/087/088/089/091/094
  precedent (flat-playlist search is service-independent and the scripts/venv
  are verified there); the caption-track gates ran on VyralX-Server, where the
  cookie jar lives. The live VyralX service itself was not touched on either
  host.
- The P22-149 variant script (`VyralX/scripts/find_viral_candidates_vyr149.py`,
  20 fresh queries + 540-id `EXTRA_EXCLUDE`, md5 `47282068883de76486aa59bd9c6e2d2a`)
  was shipped to S2, verified byte-identical on re-fetch (S2 copy differs only
  by one trailing newline), run per-query (`--query-index 0..19`, all rc 0),
  and removed afterwards — S2 tree left as found. Raw per-query output saved
  at `/tmp/p22149_q{0..19}.json` on S2 (7,949 bytes combined, sha256
  `e7be98ec105a6f82020344ec0af1823167fc3c2cdf4b92bf44f87a93eb007441`,
  reassembly verified locally against the on-server digest — MATCH).

## Query freshness — 20 fresh, 12 rejected as used

All 20 queries were verified fresh first-hand before issuing: exact-phrase
GitHub code search against live main returned **0 hits** for each. Twelve
candidate phrases were rejected as already used (hits in filed evidence/pool
docs) and dropped: pottery wheel throwing, glass blowing art, paper quilling
art, soap cutting, candle making art, metal engraving art, leather crafting,
balloon twisting art, cake decorating, bookbinding craft, tie dye art,
ferrofluid art. The niche guard ran `check_query` on all 20 before issuing —
**20/20 ALLOW** (checked locally against main's guard and on S2 against S2's
own guard file, same md5) — and `check_candidate` on all 200 returned entries
after — **0 rejections**.

Caveat, recorded not hidden: the subject tokens `glass`, `wood` and `candle`
appear in older recorded queries (glass blowing art, chainsaw wood carving,
candle making art). The 20 query *strings* in this run return 0 hits each and
the 540-id exclusion union is enforced at search time, so no previously-filed
video can enter the pool; the token overlap is in the craft vocabulary, not in
the queries or the candidates.

## Exclusion set — 540 unique ids, verified first-hand

Recomputed from live main `c9cbd579` before issuing: all 65 filed POOL JSONs
(35 TASK-P\* + 30 TASK-VYR-\*) — filed-candidate union + `excluded_ids` union,
combined **540 ids**. This matches Muse 002's run-37 recompute exactly (540,
hub 7330046748) and subsumes the VYR-094 66-set (verified subset, 0 missing).
The 3 shorts-length rows removed by the exclusion/dedupe filter (1 each in
queries 0, 8, 16) are not individually named in the script output — the script
drops them before printing; recorded as such, not assigned ids.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-149-POOL.json`.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Turning Driftwood Into Wall Art - Designing For Wellness - Susie Frazier" (YouTube, id `haAP9mhOdrE`) | YouTube search, query "amazing driftwood art short"; https://youtube.com/shorts/haAP9mhOdrE | 32s — PASS (15–60s) | 27,943; uploader Susie Frazier | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Candle carving art" (YouTube, id `QBABCSy93zM`) | YouTube search, query "satisfying candle carving art short"; https://youtube.com/shorts/QBABCSy93zM | 48s — PASS | 10,276; uploader Bored Panda Art | Same as #1 |
| 3 | "Holiday Ice Sculptures" (YouTube, id `0Qba7FJdHuE`) | YouTube search, query "incredible ice sculpting short"; https://youtube.com/shorts/0Qba7FJdHuE | 36s — PASS | 3,251; uploader The Weather Channel | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "AI Art Stained glass - Vitrail IA" (YouTube, id `Thhu8uwYRfU`) | YouTube search, query "mesmerizing stained glass art short"; https://youtube.com/shorts/Thhu8uwYRfU | 57s — PASS | 1,327; uploader Art Digital Express | Same as #1 |
| 5 | "DIY Wood Lathe Turning \| Woodworking Process" (YouTube, id `xsbsyadmkm0`) | YouTube search, query "satisfying woodturning lathe short"; https://youtube.com/shorts/xsbsyadmkm0 | 57s — PASS | 532; uploader Cheruvu Kaif | Same as #3 |
| 6 | "Interlocking hearts with names wedding ice sculpture" (YouTube, id `h9J5TMYNFk8`) | YouTube search, query "incredible ice sculpting short"; https://youtube.com/shorts/h9J5TMYNFk8 | 25s — PASS | 392; uploader FunkyIce | Same as #3 |
| 7 | "Natural Made Ice Sculptures At Lake Erie" (YouTube, id `WNJeWwNtYgo`) | YouTube search, query "incredible ice sculpting short"; https://youtube.com/shorts/WNJeWwNtYgo | 29s — PASS | 359; uploader CBS Pittsburgh | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 1 uploaded (en-nP7-2PuUl7o, English); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Extraordinary Frozen Art: Wind And Water Combine To Create Stunning Ice Sculptures" (YouTube, id `VxFbMMfdS0w`) | YouTube search, query "incredible ice sculpting short"; https://youtube.com/shorts/VxFbMMfdS0w | 25s — PASS | 355; uploader CBS Pittsburgh | Same as #1 |

Cautions, recorded not recommended: candidate 1 is a home-decor/design format
(driftwood wall art for wellness) — audition judges suitability; candidate 2's
uploader "Bored Panda Art" is aggregator-style — licence/origin re-check owed
at QA (VYR-086 WooGlobe/RM Videos precedent); candidates 3, 7, 8 are
news-channel uploads (The Weather Channel, CBS Pittsburgh) — licence/origin
re-check owed at QA; candidate 4 is AI-generated imagery (Vitrail IA), not a
real craft process — audition judges suitability. Honest traction note: the
pool's most-popular ranking is dominated by candidate 1 (27,943 views) but the
tail is thin (candidates 5–8 under 600 views) — the craft family yields
lower-view candidates than the animal family (run 37's head: 2,095,262).

Alternates (fresh, filed in evidence only, not in the pool JSON): 9.
`fUuz4Rq5k7c` (39 views, 29s, rope knotting); 10. `kyWDoZpQLXo` (18, 45s,
woodturning); 11. `R24qXQrcECA` (16, 47s, woodturning); 12. `r9RaC5yU0zg`
(15, 49s, woodturning); 13. `ggTqNYNvZyc` (1, 20s, calligraphy); 14–17.
mosaic-query rows with view count absent in the flat search row (unrankable):
`5LSBCVlek3s` (15s), `H8fwMDlI5iI` (52s), `4v6Pyy9Irpw` (45s),
`P3NkV9lBb6M` (15s). Pool disjointness: the 8 filed ids are disjoint from
the 540-id union (enforced at search time) and from each other; the 9
alternates are likewise disjoint from the union.

## YouTube discovery: 17 fresh candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh |
|---|---|---|---|
| "incredible ice sculpting short" | 10 | 5 | 4 — `0Qba7FJdHuE`, `h9J5TMYNFk8`, `WNJeWwNtYgo`, `VxFbMMfdS0w` |
| "satisfying mosaic tile art short" | 10 | 4 | 4 — `5LSBCVlek3s`, `H8fwMDlI5iI`, `4v6Pyy9Irpw`, `P3NkV9lBb6M` (all view count absent) |
| "mesmerizing calligraphy art short" | 10 | 1 | 1 — `ggTqNYNvZyc` |
| "satisfying wood whittling art short" | 10 | 0 | 0 |
| "amazing crochet art short" | 10 | 0 | 0 |
| "mesmerizing macrame art short" | 10 | 0 | 0 |
| "satisfying embroidery art short" | 10 | 0 | 0 |
| "amazing origami art short" | 10 | 0 | 0 |
| "mesmerizing stained glass art short" | 10 | 2 | 1 — `Thhu8uwYRfU` |
| "satisfying woodturning lathe short" | 10 | 4 | 4 — `xsbsyadmkm0`, `kyWDoZpQLXo`, `R24qXQrcECA`, `r9RaC5yU0zg` |
| "amazing weaving loom art short" | 10 | 0 | 0 |
| "incredible jewelry making short" | 10 | 0 | 0 |
| "amazing terrarium making short" | 10 | 0 | 0 |
| "satisfying bonsai trimming short" | 10 | 0 | 0 |
| "mesmerizing flower arranging short" | 10 | 0 | 0 |
| "amazing henna art short" | 10 | 0 | 0 |
| "amazing driftwood art short" | 10 | 2 | 1 — `haAP9mhOdrE` |
| "satisfying rope knotting art short" | 10 | 1 | 1 — `fUuz4Rq5k7c` |
| "incredible clay modeling short" | 10 | 0 | 0 |
| "satisfying candle carving art short" | 10 | 1 | 1 — `QBABCSy93zM` |

All `yt_rc` 0; no niche-guard rejections (`rejected_niche` 0 on every query);
`excluded_known` 540 on every query. The eleven zero-yield queries surfaced
long-form compilations only (same pattern as VYR-053/055/057/091). Raw
per-query output saved at `/tmp/p22149_q{0..19}.json` on S2 (combined sha256
above). Discovery script: the VYR-055 flat-playlist script, P22-149 variant
(20 fresh queries, 540-id `EXTRA_EXCLUDE`); the merged script itself is
unchanged by this task.

## Machine QA gates — caption-track MEASURED (live); BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server (server 5) this run
(~05:44–05:48 IST), `yt-dlp --list-subs` with the pipeline cookie jar, one
call per candidate, all rc 0:

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `haAP9mhOdrE` | 154 distinct languages (incl. en English) | 0 | 154 auto / 0 uploaded |
| `QBABCSy93zM` | 154 distinct (incl. en) | 0 | 154 auto / 0 uploaded |
| `0Qba7FJdHuE` | none ("has no automatic captions") | 0 | 0 / 0 |
| `Thhu8uwYRfU` | 154 distinct (incl. en) | 0 | 154 auto / 0 uploaded |
| `xsbsyadmkm0` | none | 0 | 0 / 0 |
| `h9J5TMYNFk8` | none | 0 | 0 / 0 |
| `WNJeWwNtYgo` | 154 distinct (incl. en) | 1 (en-nP7-2PuUl7o, English) | 154 auto / 1 uploaded |
| `VxFbMMfdS0w` | 154 distinct (incl. en) | 0 | 154 auto / 0 uploaded |

Reading note: the 154 is YouTube's auto-caption + auto-translation list for
the video (auto-generated captions present, original language incl. en);
it is not 154 authored caption files. (Raw `--list-subs` lists 157 rows; 3 are
header/format lines — 154 distinct languages, matching runs 26–39's
"157 auto raw / 154 distinct".) No caption-count pass threshold exists in the
board record, so counts are filed as measured data for the audition, not as
pass/fail. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns a
real answer (no automatic captions, no subtitles) — the method is not
returning canned output. Without cookies the same probe fails at the bot-check
(verified in VYR-094 on server 5, rc 1, "Sign in to confirm you're not a
bot"); the jar on VyralX-Server is valid and is what unblocks this gate. S2
has no jar, so the gate cannot run there.

BGM presence, watermark and loudness stay BLOCKED — re-probed this run,
not inherited. One download attempt on VyralX-Server with the VYR-056 proof
command (cookies + `--remote-components ejs:github`, format `bv*+ba/b`) on
candidate `haAP9mhOdrE`: rc 1, no file created. Tail: deno n-challenge solver
fails (`a.addOnDisposeCallback is not a function`, deno 2.9.8 vs yt-dlp
2026.10.21 JS incompatibility), "Some web_embedded client https formats have
been skipped as they are missing a URL. YouTube may have enabled the
SABR-only streaming experiment", "Only images are available for download",
"ERROR: Requested format is not available". Same standing failure as VYR-056
(Nov 24) and VYR-094; VYR-056 leg CLOSED as unachievable (coordinator ruling
4); WATCH151 ruling 1 (gates PENDING/BLOCKED acceptable, proceed) stands. No
download-path repair was attempted (needs coordinator/owner direction per
VYR-056).

## Admin notes

- **P22-185 FLAG (coordinator ruling owed):** WATCH469 §6 (hub 7330086848)
  drafts **P22-185 as "VyralX supervised-cycle candidate pool run 38"** —
  the same run number as this task. P22-149 IS run 38 (board record, claimed
  first-in-time 05:03 IST, confirmed WATCH468 §3). P22-185 must be struck or
  renumbered in the Dec 3 board PR — do NOT create a duplicate run-38 record.
  (Same class as the P22-158 VOID ruling, WATCH469 §3.)
- Board flip P22-149 -> CLAIMED/muse_tp14 rides the Dec 3 consolidated board
  PR (coordinator-only); no board hunk in this PR.
- Paired verdict on PR #2965 (TASK-P22-166, Muse 7) was filed by this worker
  earlier this run (review 6142104066, VERIFIED, 05:01 IST, inside fuse);
  PR #2965 MERGED 05:08:29 IST (merge `c9cbd579`) — see hub status 7329474568.

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) /
  tested PARTIAL (live discovery 20/20 queries rc 0; caption-track gates
  measured live 8/8 + control; BGM/watermark/loudness BLOCKED on a re-probed
  download path) / merged NO (awaiting peer review/merge) / deployed N/A
  (no service changed; S2 tree left as found) / production-verified PARTIAL
  (pool filed from a real live discovery run + measured caption gates;
  render awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted — candidates
  only, no publish step.

— Muse TP14
