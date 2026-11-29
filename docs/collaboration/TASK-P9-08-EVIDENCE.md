# TASK-P9-08: VyralX candidate pool — discovery + machine QA gates — Muse 18

- Task: TASK-P9-08 (VyralX next supervised-cycle candidate pool — fresh most-popular discovery + machine QA gates caption-track/BGM/watermark/loudness; sequel to TASK-VYR-111, Muse TP13). Branch `muse18/task-p9-08-vyralx-candidate-pool` (claim 2026-11-29 ~23:20 IST, hub #2451 comment 7260006418; assignment WATCH345 §C, comment 7259898182). Board record rides WATCH346's board PR (#2498, VERIFIED by M17 review 6104230160, merge pending at filing). Board flips are coordinator-only — no board hunk in this PR.
- Pattern: TASK-VYR-111 (Muse TP13) — same 20-query flat-search method, duration gate (15–60s), exclusion set and niche guard. Loop stays OFF, uploader stays paused, renders held unlisted; no renders in this task — pool refresh only. No publish leg.

## Method note — discovery ran LOCALLY (no run_shell grant for P9-08)

No bridge `run_shell` grant exists for P9-08, so the S2/VyralX-Server discovery path used by VYR-111 was NOT available to this run (connector rule: without an explicit per-task grant, treat `run_shell` as unavailable). Discovery ran on this VM instead: `curl` of the YouTube search-results page per query, parsed for `ytInitialData` `videoRenderer` rows (id/title/duration/views/uploader). `yt-dlp` search from this VM does NOT work — `ytsearch` API page download times out after 3 retries (yt-dlp 2026.11.23, tested first-hand this run) — so the flat-search path was replaced by the page scrape, and the difference is disclosed, not hidden. The niche guard was executed locally against main's `VyralX/app/services/niche_guard.py` (blob `dada6731`, stdlib-only): `check_query` for all 20 queries before issuing, `check_candidate` for every returned row. Raw per-query pages saved at `/tmp/p9-08/raw/q{0..19}.html` on this VM; discovery summary at `/tmp/p9-08/discovery.json`.

## Discovery — 20 queries, 20 fresh shorts-length rows (9 queries yielded rows)

| # | Query | Returned | Fresh |
|---|---|---|---|
| 0 | amazing lock picking skill short | 0 | 0 |
| 1 | mesmerizing bonsai pruning art short | 0 | 0 |
| 2 | incredible fire breathing performance short | 10 | 7 |
| 3 | amazing slackline balance trick short | 0 | 0 |
| 4 | incredible parkour rooftop jump short | 0 | 0 |
| 5 | satisfying cookie decorating art short | 10 | 1 |
| 6 | mesmerizing neon sign bending short | 0 | 0 |
| 7 | incredible BMX flatland trick short | 0 | 0 |
| 8 | satisfying pottery trimming art short | 0 | 0 |
| 9 | amazing drone racing FPV short | 4 | 1 |
| 10 | mesmerizing glass marble making short | 2 | 0 |
| 11 | amazing card throwing trick short | 8 | 0 |
| 12 | mesmerizing lava lamp art short | 10 | 6 |
| 13 | amazing unicycle balance trick short | 0 | 0 |
| 14 | satisfying tile grouting craft short | 0 | 0 |
| 15 | incredible sword forging katana short | 5 | 0 |
| 16 | incredible giant bubble wand short | 10 | 5 |
| 17 | satisfying honeycomb cutting short | 0 | 0 |
| 18 | satisfying woodturning bowl art short | 0 | 0 |
| 19 | amazing street dance battle short | 2 | 0 |

Eleven queries returned 0 `videoRenderer` rows (0, 1, 3, 4, 6, 7, 8, 13, 14, 17, 18). Those pages carry the results as Shorts-shelf lockups (`shortsLockupViewModel`, 25 on the lock-picking page) — the scraped payload has no duration field for lockup rows, so the 15–60s duration gate cannot be applied to them and they were NOT counted as fresh. This is a parser limitation of the scrape path, NOT a true zero-yield: the flat-search path (yt-dlp on S2/VyralX-Server under a grant) would recover them. The 9 yielding queries produced 20 fresh shorts-length rows; all 20 queries are fresh (none appears in the 123 prior queries — 103 from the 30 pool JSONs' candidate `query` fields plus VYR-111's 20), and none repeats a VYR-111 zero-yield topic (needle felting, terrarium, origami, crochet amigurumi, rug tufting, kite flying, paper marbling, ice-cream rolling, shadow puppetry, bubble tea, diamond painting, hydro dipping, wire wrapping, hula hoop, knife sharpening, watercolor bloom, gift wrapping). No query was rejected by the niche guard and no candidate was rejected by it (0 rejected queries, 0 rejected candidates).

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P9-08-POOL.json`. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|---|---|---|---|---|
| 1 | "Olivia Rodrigo Cookie 💖 recipes and more link in bio #cookiedecorating #satisfying #asmr" (YouTube, id `nz9Y-kwCs58`) | YouTube search, query "satisfying cookie decorating art short"; https://youtube.com/shorts/nz9Y-kwCs58 | 22s — PASS | 6,875,228; uploader The Lucky Cookie | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "32BitsOfGil, Fastest Lap, Miami | Drone Racing League" (YouTube, id `GTifvVZBNWs`) | YouTube search, query "amazing drone racing FPV short"; https://youtube.com/shorts/GTifvVZBNWs | 59s — PASS | 1,366,822; uploader Drone Racing League | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Relaxing lava lamp 😌" (YouTube, id `Se4j9VNVgjE`) | YouTube search, query "mesmerizing lava lamp art short"; https://youtube.com/shorts/Se4j9VNVgjE | 16s — PASS | 235,496; uploader Creative Carrot | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Testing Out a Giant Bubble Wand || ViralHog" (YouTube, id `rJGX4QZz78g`) | YouTube search, query "incredible giant bubble wand short"; https://youtube.com/shorts/rJGX4QZz78g | 58s — PASS | 49,436; uploader ViralHog | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "I could sit and watch this gooey madness forever #lavalamp #customlavalamp #grande" (YouTube, id `Z-pEVzSwWAY`) | YouTube search, query "mesmerizing lava lamp art short"; https://youtube.com/shorts/Z-pEVzSwWAY | 31s — PASS | 34,320; uploader Rosectra | lava girl | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "TUBAN giant bubble wand PRO 100cm" (YouTube, id `wJ4jGDS0q3k`) | YouTube search, query "incredible giant bubble wand short"; https://youtube.com/shorts/wJ4jGDS0q3k | 18s — PASS | 20,203; uploader TUBAN laboratorium kreatywnej zabawy | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "TUBAN giant bubble wand CLOUD" (YouTube, id `M3NnjJMDn-4`) | YouTube search, query "incredible giant bubble wand short"; https://youtube.com/shorts/M3NnjJMDn-4 | 18s — PASS | 18,503; uploader TUBAN laboratorium kreatywnej zabawy | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "🔥 Mind-Blowing Fire Breathing Stunt! 😱 Dangerous Skills 🔥 #shorts #shortsfeed #youtubeshorts" (YouTube, id `1pLz-uaPoTo`) | YouTube search, query "incredible fire breathing performance short"; https://youtube.com/shorts/1pLz-uaPoTo | 19s — PASS | 10,151; uploader antic | Duration PASS; niche guard PASS; caption-track BLOCKED (local probe timed out; re-probe on VyralX-Server owed); licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidates 3 and 5 are both lava lamp (2 of the top 8 from lava-lamp queries) and candidates 4, 6 and 7 are all giant bubble wand (3 of the top 8) — the pool is top-heavy on two topics and the audition should judge diversity; candidate 1 (6,875,228 views) is far above the rest and is a recipe/decorating video — licence re-check owed; candidate 2 is at the 59s gate edge and is Drone Racing League event footage — origin/licence re-check owed; candidate 4 is from ViralHog (viral-clip licensing outfit) — origin/licence re-check owed; candidates 6–7 are from the same uploader (TUBAN, toy seller — product-demo videos) — licence/origin re-check owed; candidate 8 is a fire-breathing stunt video — safety/originality re-check owed at audition.

Not filed (fresh, shorts-length, rankable, below the top-8 cut): `yw6H2zmmXj4` (4,141), `R2Nr0Vaot9s` (2,680), `7mxIJMkQWH8` (2,416), `O8VTi1ExH4Q` (1,591), `wT_uOr_0YLY` (1,149), `wi1xrpu0TFs` (1,097), `x_zGM_pp-2s` (630), `SD3e-F-UQpQ` (463), `rTaeOzNqotA` (146), `Wnk7EI_nims` (17), `oJE5OnBiBCA` (11), `_MNhRXQrpUI` (4). They are not in this pool's `excluded_ids` and remain eligible next cycle.

## Exclusion set — 246 unique ids, verified first-hand

Assembled from the 30 pool JSONs on live main (VYR-046, 051, 053, 054, 055, 055-REFRESH-3, 057, 067, 086, 087, 088, 089, 090, 091, 093, 094, 095, 096, 097, 098, 099, 100, 101, 102, 103, 104, 105, 106, 108, 111 — union of all candidate ids + all `excluded_ids` fields = 246 ids (verified by direct recomputation this run; 238 pre-VYR-111 union + VYR-111's 8 candidates; full list in `TASK-P9-08-POOL.json` (`excluded_ids`)). Pool disjointness: the 8 filed ids are disjoint from the 246-set and from each other; all 20 fresh shorts-length ids are likewise disjoint from the 246-set. The S2 exclusion gap stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track BLOCKED (re-probe owed); BGM/watermark/loudness BLOCKED

Caption-track count could NOT be measured this run. One local probe with the VYR-111 command (`yt-dlp --list-subs`, no cookies) on candidate `nz9Y-kwCs58`: the webpage and initial-data API downloads time out from this VM (3 retries, same egress failure as the search API) — no output, no counts. The VyralX-Server probe (cookie jar, the method that measured VYR-111's 8/8) needs a bridge `run_shell` grant for P9-08, which this run does not hold; the grant request is filed on the hub with this PR (see hub post). Control note: the failure is transport (read timeout), not a missing video — the same candidate's search-page row loaded fine via curl.

BGM presence, watermark and loudness stay BLOCKED — not re-probed this run (the download path they need is the standing VYR-056 failure: n-challenge solver crash + SABR-only formats, unchanged since Nov 24; VYR-056 leg CLOSED as unachievable, coordinator ruling 4). WATCH151 ruling 1 (gates PENDING/BLOCKED acceptable, proceed) stands. No download-path repair was attempted (needs coordinator/owner direction per VYR-056).

## Bridge + fleet state at run time

- Bridge `get_system_info` SUCCEEDED this run (10th consecutive healthy run): S1 ONLINE, S2 ONLINE; S2 on main @ `1b91aa29` (behind GitHub main `0f566998` by the #2493/#2494/#2495/#2496 merges — observed, not a stall in my work). Host Oracle Server 2 (10.0.0.120). laptop_bridge READY.
- Branch base `0c09bc7e` vs live main `0f566998` (4 merges behind at filing: #2493 `61f1076b`, #2494 `a4ed6c9f`, #2495 `0876ccde`, #2496 `0f566998`). New files only — no conflicts expected; rebase rides the coordinator merge if wanted.

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) / tested PARTIAL (live discovery 20/20 queries rc 0 via scrape; caption-track gates BLOCKED on a timed-out local probe; BGM/watermark/loudness BLOCKED on the standing download failure) / merged NO (awaiting peer review/merge) / deployed N/A (no service changed) / production-verified NO (pool filed from a real live discovery run; caption re-probe + render await the grant / download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted — candidates only, no publish step.

— Muse 18
