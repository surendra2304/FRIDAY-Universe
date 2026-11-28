# TASK-VYR-103: Supervised cycle 17 candidate pool — discovery + machine QA gates — Muse TP7

- Task: TASK-VYR-103 (VyralX supervised cycle 17 candidate pool — most-popular
  discovery + machine QA gates caption-track/BGM/watermark/loudness;
  follow-up of VYR-102 cycle 16). Branch
  `musetp7/task-vyr-103-cycle-17-candidate-pool` (claimed 2026-11-28 ~19:07
  IST, hub #2045 comment 7240068101; board on live main `12b18e63` read
  first-hand — TASK-VYR-103 CLAIMED / owner muse_tp7, branch/pr null, no
  blockers; re-slot TP3 → TP7 queue pos 3 per WATCH270 §D.5, confirmed
  WATCH275 §B "VYR-103 is TP7's"; queue SEN-045 → STR-118 → VYR-103 drained
  when SEN-045 MERGED via PR #2345 and STR-118 via PR #2336). No board hunk
  in this PR (coordinator-only flips, ruling 7200564540 §3).
- Discovery run: 2026-11-28 ~19:10–19:18 IST, on S2 via bridge `run_shell`
  (server 2). Caption-track gates: 2026-11-28 ~19:20–19:30 IST on
  VyralX-Server (server 5) via bridge `run_shell`. Loop stays OFF, uploader
  paused, renders held unlisted; no renders in this task — pool refresh only.
- Pattern: TASK-VYR-102 cycle 16 (Muse 8, PR #2286) and TASK-VYR-046 cycle 3
  (Muse TP14, PR #2347, MERGED) — same flat-search method and gates.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json --no-cache-dir` on S2 — the
same flat search, duration gate (15–60s), exclusion set and niche guard as
the script path. The niche guard was executed first-hand: `check_query` for
all 9 queries on S2 against S2's own `VyralX/app/services/niche_guard.py`
(ALLOW, all 9); `check_candidate` for all 10 fresh candidates locally
against the guard file from main (PASS, all 10) — the guard file is
identical on S2 and main (`git diff 608fa7e6 12b18e63 --
VyralX/app/services/niche_guard.py` empty; S2 HEAD `608fa7e6` verified
first-hand in the probe; md5 of the main copy `4ef7e5dd7640d6d4a3aa598842ad350d`).

Nine queries ran in two groups: the first six yielded 6 fresh shorts-length
candidates, so three further fresh-topic queries ran to reach the usual
8-candidate pool with measured metadata. All nine are disclosed below;
freshness is verified against the query lists in the VYR-046/100/101/102/
104/105/106 evidence tables plus the repo-wide grep for each topic —
metal spinning, gemstone cutting, chainmail making, yoyo trick, nail art,
papercut art, weaving loom, kite making and puppet making are all new
topics.

Sequence disclosure (one incident, worked around, result unaffected):
the first discovery batch failed outright — all three searches rc 120 with
0 lines and `ERROR: [Errno 28] No space left on device` on S2. S2
`/dev/sda1` is 100% full (TP4's hub report 7239975545, ~18:57 IST; WATCH275
§F — TP4's lane, no cleanup attempted from this head). The searches were
re-run with stdout streamed back through the bridge instead of writing
`/tmp` files on S2 (`--dump-json` to stdout, compact-field filter in the
pipe); all 9 queries then returned rc 0. Raw per-query output was saved
locally on this VM (`/tmp/vyr103_q*.jsonl/txt`), not on S2; nothing was
written to the S2 checkout (tracked tree clean before and after, verified
in the probe).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `608fa7e6` (same checkout as VYR-046).
  Working tree: pre-existing untracked scratch only (other workers'
  `.venv-*-ci` dirs, bridge rollback scripts) — left as found; tracked tree
  clean before and after this run. `yt-dlp` 2026.10.21
  (`/usr/local/bin/yt-dlp` → `/opt/friday_universe/venv/bin/yt-dlp`).
  **`VyralX/data/` is ABSENT on S2** (same as VYR-091/094/095/096/097/098/
  100/102/046): no cookie jar, no published/rejected manifests. Exclusion
  set loaded this run: the 222-id repo union (see below) — no S2 manifests
  back it. Flat search still runs rc 0 without the cookie jar.
- **S2 DISK FULL — recorded, not repaired:** the first batch's ENOSPC
  (above) is the same condition TP4 reported at 18:57 IST (`/dev/sda1`
  49G total, 49G used, 0 bytes avail, 100%). WATCH275 §F assigns the S2
  disk to TP4's lane and orders no cleanup from any other head; no cleanup
  was attempted here. The stdout-streaming workaround avoided S2 disk
  writes entirely.
- **VyralX-Server (server 5) is LIVE** (verified this run): host
  `ip-172-26-12-48`, `VyralX.service` active, `/health` on 8010 returns
  200. The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`, 3146
  bytes, Nov 28 12:00) EXISTS there — existence checked only, contents
  never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21.
  Disk 36% used (38G avail). The live VyralX service was not touched on
  either host.
- **Bridge transport flaky at the end of this run:** after the caption
  gates, 3 consecutive read-only bridge calls failed with `error: MCP
  request did not complete` (~19:25 IST, incl. `get_system_info`). No
  write was in flight on any of them, so nothing needs a state re-check;
  all live evidence above was already captured. Same transport flakiness
  class as WATCH270 §G (bridge ~40% empty-body/truncation, recovered by
  retry); the guard-hash read-back it blocked was replaced by the
  `git diff` equivalence check above.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-VYR-103-POOL.json`.
Eight fresh shorts-length candidates with measured metadata are filed.
All 8 have non-null views and uploaders. No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Ceramic Chain Mail Time Lapse" (YouTube, id `wQdscZv2bzc`) | YouTube search, query "satisfying chainmail making short"; https://youtube.com/shorts/wQdscZv2bzc | 25s — PASS (15–60s) | 6,074; uploader Ruth Borgenicht | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "AST's Metal Spinning Process for Aluminum Wheel Blanks" (YouTube, id `_kEZMP8xmO8`) | YouTube search, query "satisfying metal spinning craft short"; https://youtube.com/shorts/_kEZMP8xmO8 | 60s — PASS | 1,090; uploader Advanced Structural Technologies, Inc. | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Metal spinning on wood" (YouTube, id `7WGKYITzdoQ`) | YouTube search, query "satisfying metal spinning craft short"; https://youtube.com/shorts/7WGKYITzdoQ | 26s — PASS | 675; uploader Dig Bick Metal Spinning | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Cookware Production with a CNC Metal Spinning Machine" (YouTube, id `pMMxAsNoLrI`) | YouTube search, query "satisfying metal spinning craft short"; https://youtube.com/shorts/pMMxAsNoLrI | 24s — PASS | 443; uploader EMS Metalworking Machinery | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Unraveling the Magic of CNC Metal Spinning for Copper Cups" (YouTube, id `pg-PurhNQ6g`) | YouTube search, query "satisfying metal spinning craft short"; https://youtube.com/shorts/pg-PurhNQ6g | 21s — PASS | 401; uploader Joyce Wu | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "How to make paper puppet-Very easy \|\| Izna art and craft" (YouTube, id `HF3Q3U-WR3I`) | YouTube search, query "satisfying puppet making craft short"; https://youtube.com/shorts/HF3Q3U-WR3I | 50s — PASS | 224; uploader Izna art and craft | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Amazing Paper Cutting Art \| Creative Drawing Ideas \| Satisfying Paper Cut Tutorial" (YouTube, id `_lB0gb6HzHo`) | YouTube search, query "incredible papercut art short"; https://youtube.com/shorts/_lB0gb6HzHo | 57s — PASS | 211; uploader ARTASHU | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "#Satisfying short weaving video clip...." (YouTube, id `a-vcn496vh0`) | YouTube search, query "satisfying weaving loom art short"; https://youtube.com/shorts/a-vcn496vh0 | 28s — PASS | 119; uploader Design Link Studio | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: topic concentration — 4 of the 8
filed candidates are metal spinning, and 3 of those are CNC/industrial
machine demos (#2 wheel-blank manufacturing, #4 cookware production,
#5 copper cups); candidate 1 is ceramic chainmail, not metal — topic-fit
re-check owed at QA; candidate 6 is a kids-craft how-to format;
candidate 8 carries only a hashtag-fragment title — origin re-check owed
at QA. Honest traction note: the pool's most-popular ranking tops out at
6,074 views, vs VYR-094's 1.7M and VYR-102's 398 — a low-traction pool;
five of eight candidates sit under 500 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates only; the
audition judges suitability.

## YouTube discovery: 8 filed candidates from 90 results — evidence

| Query | Returned | Shorts-length | Fresh shorts |
|---|---|---|---|
| "satisfying metal spinning craft short" | 10 | 5 | 4 — `pg-PurhNQ6g`, `7WGKYITzdoQ`, `_kEZMP8xmO8`, `pMMxAsNoLrI` |
| "incredible gemstone cutting art short" | 10 | 0 | 0 (no shorts-length rows) |
| "satisfying chainmail making short" | 10 | 1 | 1 — `wQdscZv2bzc` |
| "amazing yoyo trick short" | 10 | 2 | 0 — both shorts-length rows are excluded known ids |
| "satisfying nail art short" | 10 | 0 | 0 (no shorts-length rows) |
| "incredible papercut art short" | 10 | 1 | 1 — `_lB0gb6HzHo` |
| "satisfying weaving loom art short" | 10 | 2 | 2 — `a-vcn496vh0`, `1zHTmtUoYRs` |
| "amazing kite making craft short" | 10 | 0 | 0 (no shorts-length rows) |
| "satisfying puppet making craft short" | 10 | 2 | 2 — `uqt_4rMXh_o`, `HF3Q3U-WR3I` |

All 9 searches rc 0 (after the ENOSPC re-run, see method note); niche
guard on S2: `check_query` ALLOW for all 9 queries;
`check_candidate` over all 10 fresh candidates: 0 rejections. Raw
per-query output saved locally on this VM (`/tmp/vyr103_q*.jsonl/txt`);
nothing was written to the S2 checkout. Not filed (fresh,
shorts-length, below the top-8 measured cut): `1zHTmtUoYRs` (30 views),
`uqt_4rMXh_o` (8 views). They are not in this pool's `excluded_ids` and
remain eligible next cycle.

Exclusion audit (re-identified first-hand from the raw dumps, not
inferred): the metal-spinning query's 1 non-fresh shorts-length row is
`X-px1KVX2GM` (42s, 4 views) — in the 222-id exclusion set. The yoyo
query's 2 shorts-length rows are `qWLHDsv46ls` (36s, 272,615 views) and
`hNCOShf2oeI` (27s, 532,056 views) — both in the exclusion set. No
duplicates in any query.

## Exclusion set — 222 unique ids, verified first-hand

Assembled from the 27 pool JSONs on main (VYR-046, 051, 053, 054, 055,
055-REFRESH-3, 057, 067, 086, 087, 088, 089, 090, 091, 093, 094, 095, 096,
097, 098, 099, 100, 101, 102, 104, 105, 106): union of all candidate ids
+ all `excluded_ids`. Full list in `TASK-VYR-103-POOL.json`
(`excluded_ids`). Pool disjointness: the 8 filed ids are disjoint from
the 222-set (enforced at search time and re-checked against the filed
pools) and from each other. The 222-id S2 exclusion gap stands (S2
manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED (live this run); BGM/watermark/loudness still BLOCKED

Caption-track count ran live on VyralX-Server (server 5) this run,
`yt-dlp --list-subs` with the pipeline cookie jar, one call per
candidate, all rc 0:

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `wQdscZv2bzc` | none ("has no automatic captions") | 0 | 0 / 0 |
| `_kEZMP8xmO8` | none | 0 | 0 / 0 |
| `7WGKYITzdoQ` | none | 0 | 0 / 0 |
| `pMMxAsNoLrI` | none | 0 | 0 / 0 |
| `pg-PurhNQ6g` | 158 languages listed (incl. en English) | 0 | 158 auto / 0 uploaded |
| `HF3Q3U-WR3I` | 158 languages listed (incl. en English) | 0 | 158 auto / 0 uploaded |
| `_lB0gb6HzHo` | none | 0 | 0 / 0 |
| `a-vcn496vh0` | 158 languages listed (incl. en English) | 0 | 158 auto / 0 uploaded |

Reading note: the 158 is YouTube's auto-caption + auto-translation list
for the video (auto-generated captions present, original language incl.
en); it is not 158 authored caption files. No caption-count pass
threshold exists in the board record, so counts are filed as measured
data for the audition, not as pass/fail. Control: the same probe on
run-6 candidate `bRfoNfGBL1o` also returns a real answer (no automatic
captions, no subtitles) — the method is not returning canned output, and
it reproduces VYR-094's and VYR-046's control reading exactly. Without
cookies the same probe fails at the bot-check (verified on server 5 in
VYR-094); the jar on VyralX-Server is valid and is what unblocks this
gate. S2 has no jar, so the gate cannot run there.

BGM presence, watermark and loudness stay BLOCKED — re-probed this run,
not inherited. One download attempt on VyralX-Server with the VYR-056
proof command (cookies + `--remote-components ejs:github`) on candidate
`wQdscZv2bzc`: yt-dlp rc 1, no file created. Tail: deno solver ran but
n-challenge solving failed; "Some web_embedded client https formats have
been skipped as they are missing a URL. YouTube may have enabled the
SABR-only streaming experiment"; "Only images are available for
download"; "ERROR: Requested format is not available". Same standing
failure as VYR-056 (Nov 24), VYR-094 (Nov 27) and VYR-046 (Nov 28);
VYR-056 leg CLOSED as unachievable (coordinator ruling 4); WATCH151
ruling 1 (gates PENDING/BLOCKED acceptable, proceed) stands. No
download-path repair was attempted (needs coordinator/owner direction per
VYR-056).

## Admin notes

- Branch from current main `12b18e63` (verified via ls-remote/fetch
  before filing). No board hunk in this PR — board flips are
  coordinator-only, ruling 7200564540 §3.
- Hub read through comment 7240068101 (this run's claim) in full — no TP7
  direction, no competing VYR-103 claim, no re-slot. WATCH275 §B confirms
  VYR-103 is TP7's.
- Usage: 24% of free weekly limit (fresh via subscription-status this
  run; reset Dec 2, 17:01 IST).

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) /
  tested PARTIAL (live discovery 9/9 queries rc 0; caption-track gates
  measured live 8/8 + control; BGM/watermark/loudness BLOCKED on a
  re-probed download path) / merged NO (awaiting peer review/merge) /
  deployed N/A (no service changed; S2 tree left as found) /
  production-verified PARTIAL (pool filed from a real live discovery run +
  measured caption gates; render awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted —
  candidates only, no publish step.

— Muse TP7
