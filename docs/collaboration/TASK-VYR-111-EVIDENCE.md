# TASK-VYR-111: Supervised-cycle candidate pool — discovery + machine QA gates — Muse TP13

- Task: TASK-VYR-111 (VyralX next supervised-cycle candidate pool — fresh most-popular discovery + machine QA gates caption-track/BGM/watermark/loudness; sequel to TASK-VYR-108, Muse 9). Branch `musetp13/task-vyr-111-supervised-cycle-candidate-pool` (claim 2026-11-29 ~03:44 IST, hub #2045 comment 7246589477; pool pull — top AVAILABLE per pool priority, VyralX first; no WATCH/BE assignment to TP13. Board on live main `0318ea8c` (board blob `fc5b9823`, 636 tasks) read AVAILABLE / owner null / blockers []). Board flips are coordinator-only — no board hunk in this PR.
- Pattern: TASK-VYR-108 (Muse 9) — same flat-search method and gates; TASK-VYR-099 (Muse 9, PR #2271 merged) likewise, including the drop-and-replace handling for a candidate whose caption probe fails twice (not needed this cycle — all 8 probes rc 0).
- Loop stays OFF, uploader stays paused, renders held unlisted; no renders in this task — pool refresh only. No publish leg.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the script path. The niche guard was executed on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing, `check_candidate` for all 200 returned entries after (candidate record fields from the flat rows). Raw per-query output saved at `/tmp/vyr111_q{0..19}.jsonl` on S2; discovery summary at `/tmp/vyr111_discovery.json` on S2; nothing was written to the S2 checkout (tracked tree clean before and after, verified this run).

Twenty queries ran (all fresh): none of the 20 appears in the 103 queries recorded in the 29 pool JSONs on main, none repeats a VYR-108 topic, and none is a prior zero-yield topic (needle felting, terrarium, origami, crochet amigurumi, rug tufting, kite flying, paper marbling, ice-cream rolling, shadow puppetry, bubble tea, diamond painting, hydro dipping, wire wrapping, hula hoop, knife sharpening, watercolor bloom, gift wrapping). Seven queries yielded zero fresh shorts-length candidates (beatbox, freestyle football, kintsugi, stop motion, handpan, water-drop photography, harmonica); the other thirteen yielded 37 fresh shorts-length rows. No query was rejected by the niche guard and no candidate was rejected by it (0 rejected queries, 0 rejected candidates).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `6ac81c97` (behind main `0318ea8c` at claim; `git fetch origin main` run this run for the exclusion set only — origin/main `893df5bc`; working tree untouched, tracked tree clean before and after, pre-existing untracked scratch only — left as found). `VyralX.service`: failed (masked sleeping copy by fleet design; the live VyralX is on VyralX-Server). `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21 used for search; niche guard present (`VyralX/app/services/niche_guard.py`, TASK-VYR-065).
- **S2 disk 8.1G free / 84% used** (REL-090 HOLD stands per WATCH289): discovery writes only small JSON (~29KB summary + raw jsonl), so no cleanup was needed and none was done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as VYR-091/094/095/096/097/098/090/099/108): no cookie jar, no published/rejected manifests. Exclusion set loaded this run: the 238-id repo union (see below) — no S2 manifests back it. Flat search still runs rc 0 without the cookie jar.
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell` server 5): host `ip-172-26-12-48`, `VyralX.service` active, `/health` on 8010 returns 200 (`{"status":"ok","service":"vyralx","version":"0.2.0"}`). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`, 3146 bytes, 2026-11-28) EXISTS there — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Discovery — 20/20 queries rc 0, 37 fresh shorts-length candidates

| # | Query | Returned | Fresh |
|---|---|---|---|
| 0 | amazing beatbox performance short | 10 | 0 |
| 1 | mesmerizing 3d printing timelapse short | 10 | 4 |
| 2 | satisfying dry ice experiment short | 10 | 2 |
| 3 | mesmerizing aurora timelapse short | 10 | 3 |
| 4 | satisfying epoxy river table short | 10 | 3 |
| 5 | amazing freestyle football trick short | 10 | 0 |
| 6 | mesmerizing kintsugi repair art short | 10 | 0 |
| 7 | mesmerizing kinetic sculpture art short | 10 | 5 |
| 8 | mesmerizing cloud timelapse short | 10 | 3 |
| 9 | incredible stop motion animation short | 10 | 0 |
| 10 | incredible fire spinning performance short | 10 | 2 |
| 11 | satisfying metal polishing mirror short | 10 | 6 |
| 12 | amazing handpan music performance short | 10 | 0 |
| 13 | mesmerizing ink painting sumi-e short | 10 | 2 |
| 14 | amazing drone light show short | 10 | 2 |
| 15 | incredible glass fusing art short | 10 | 3 |
| 16 | satisfying book folding art short | 10 | 1 |
| 17 | mesmerizing water drop photography short | 10 | 0 |
| 18 | incredible aerial silk performance short | 10 | 1 |
| 19 | amazing harmonica performance short | 10 | 0 |

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-VYR-111-POOL.json`. All 8 filed candidates carry a measured caption gate (all probes rc 0; no drop-and-replace needed this cycle). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|---|---|---|---|---|
| 1 | "Winding the Infinity Kinetic Sculpture by David C. Roy" (YouTube, id `MC0s2m80Gco`) | YouTube search, query "mesmerizing kinetic sculpture art short"; https://youtube.com/shorts/MC0s2m80Gco | 52s — PASS | 11,028,756; uploader David C. Roy | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Flip-Disc Kinetic Art — Jumeirah Tide" (YouTube, id `NiFSnoJQU7I`) | YouTube search, query "mesmerizing kinetic sculpture art short"; https://youtube.com/shorts/NiFSnoJQU7I | 53s — PASS | 1,877,914; uploader BREAKFAST | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 3 | "Dragon Boat Show with 1500 drones in Shenzhen, China, #drone light show" (YouTube, id `3G1KBu6H6BM`) | YouTube search, query "amazing drone light show short"; https://youtube.com/shorts/3G1KBu6H6BM | 21s — PASS | 1,677,487; uploader Video of China | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 4 | "The Mesmerizing World of Kinetic Art \| BREAKFAST" (YouTube, id `Ku6l1RZZW98`) | YouTube search, query "mesmerizing kinetic sculpture art short"; https://youtube.com/shorts/Ku6l1RZZW98 | 49s — PASS | 864,341; uploader BREAKFAST | Caption-track MEASURED 156 auto / 1 uploaded; rest same as #1 |
| 5 | "This kinetic sculpture moves like a flock of birds" (YouTube, id `Kp4AVausZ10`) | YouTube search, query "mesmerizing kinetic sculpture art short"; https://youtube.com/shorts/Kp4AVausZ10 | 59s — PASS (gate edge) | 796,143; uploader Insider | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 6 | "4K FREE STOCK FOOTAGE - sunny day clouds slow timelapse" (YouTube, id `ZJjYB-hWxMc`) | YouTube search, query "mesmerizing cloud timelapse short"; https://youtube.com/shorts/ZJjYB-hWxMc | 33s — PASS | 190,459; uploader fireflyjack | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 7 | "Kinetic wooden art by Ross McSweeney" (YouTube, id `Sqp7onU5Yl4`) | YouTube search, query "mesmerizing kinetic sculpture art short"; https://youtube.com/shorts/Sqp7onU5Yl4 | 22s — PASS | 48,981; uploader MoltenArt | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |
| 8 | "Mizuki Shinagawa creates AERIAL ART with breathtaking silks performance! \| BGTeaser \| BGT 2026" (YouTube, id `3v8GpShSW-k`) | YouTube search, query "incredible aerial silk performance short"; https://youtube.com/shorts/3v8GpShSW-k | 55s — PASS | 43,369; uploader Britain's Got Talent | Caption-track MEASURED 0 auto / 0 uploaded; rest same as #1 |

Cautions, recorded not recommended: candidates 1–2, 4–5 and 7 are all kinetic sculpture (5 of the top 8 from a single query) — the pool is top-heavy on one topic and the audition should judge diversity; candidate 3 is from a compilation-framed uploader (Video of China) — origin re-check owed; candidate 5 is from a news-media uploader (Insider) at the 59s gate edge — licence/origin re-check owed; candidate 6 is stock footage ("4K FREE STOCK FOOTAGE") — licence re-check owed and it may not suit the original-commentary rule; candidate 8 is broadcast-TV footage (Britain's Got Talent) — origin/licence re-check owed. Honest traction note: the top candidate has 11,028,756 views — far above VYR-108's top (579,107) and VYR-099's top (84,260) — and ranks 2–3 are also strong (1,877,914 / 1,677,487); below rank 5 the pool thins fast (190,459, then ≤48,981).

Not filed (fresh, shorts-length, rankable, below the top-8 cut): `sSV5yGgU85I` (29,742), `ENyVJJpr8-c` (14,734), `fj4x6nfeb7I` (12,790), `D-p3I0Urc08` (8,270), `q28m-1DbQ4A` (4,213), `b-qt8xrLKu4` (1,682), `xgPkoaY5U9g` (1,654), `9m8I3PgorKQ` (1,303), `jbzFhCpUFuA` (951), `NVgfmUllOm0` (940), `AfGQwtf8uUE` (474), `wgHevC18y6E` (211), `X0LVgTesKzs` (129), `v8mqepHVEO4` (84), `qQ_kTj-kMs4` (72), `g8ffmK7SoWY` (64), `Pr2TBQG_BM4` (63), `OwZbSSWmC08` (60), `IWUuI07eExQ` (60), `gexeDNdAE1c` (57), `uskDAyinNww` (39), `xz7zS1VjCmA` (34), `e6i97iMgLsw` (7), `NkcSX95w_CI` (5), `vnRQrpxYfT4` (4). They are not in this pool's `excluded_ids` and remain eligible next cycle. Flat-row anomaly disclosed: all 4 3D-printing rows carried `view_count` and `uploader` as null (same class of anomaly as VYR-108's chalk-art rows) — `DAR_B9n1e9g`, `n_muoXfXlEg`, `NM8z7j7yUHE`, `8cnPNyhtQwQ` are therefore unrankable and not filed.

## Exclusion set — 238 unique ids, verified first-hand

Assembled from the 29 pool JSONs on origin/main (VYR-046, 051, 053, 054, 055, 055-REFRESH-3, 057, 067, 086, 087, 088, 089, 090, 091, 093, 094, 095, 096, 097, 098, 099, 100, 101, 102, 103, 104, 105, 106, 108 — union of all candidate ids + all `excluded_ids` fields = 238 ids (verified by direct recomputation this run; full list in `TASK-VYR-111-POOL.json` (`excluded_ids`)). Pool disjointness: the 8 filed ids are disjoint from the 238-set and from each other; all 37 fresh shorts-length ids are likewise disjoint from the 238-set. The S2 exclusion gap stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED (re-probed)

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/vyr111_sub_<id>.txt` on VyralX-Server):

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `MC0s2m80Gco` | 158 languages listed (incl. en English) | 0 ("has no subtitles") | 158 auto / 0 uploaded |
| `NiFSnoJQU7I` | none ("has no automatic captions") | 0 ("has no subtitles") | 0 auto / 0 uploaded |
| `3G1KBu6H6BM` | none | 0 | 0 auto / 0 uploaded |
| `Ku6l1RZZW98` | 156 languages listed (auto-translations from English) | 1 language listed | 156 auto / 1 uploaded |
| `Kp4AVausZ10` | none | 0 | 0 auto / 0 uploaded |
| `ZJjYB-hWxMc` | none | 0 | 0 auto / 0 uploaded |
| `Sqp7onU5Yl4` | none | 0 | 0 auto / 0 uploaded |
| `3v8GpShSW-k` | none | 0 | 0 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts verified against the raw "Available automatic captions" / "Available subtitles" section line counts this run). Reading note (same as VYR-094/095/096/097/098/090/099/108): the 158/156 is YouTube's auto-caption + auto-translation list for the video (auto-generated captions present); it is not 158 authored caption files. No caption-count pass threshold exists in the board record, so counts are filed as measured data for the audition, not as pass/fail. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to the VYR-094/095/096/097/098/090/099/108 control results; the method is not returning canned output. S2 has no jar, so the gate cannot run there (re-probed in VYR-108: metadata fetch from S2 fails rc 1, "Sign in to confirm you're not a bot").

BGM presence, watermark and loudness stay BLOCKED — re-probed this run, not inherited. One download attempt on VyralX-Server with the VYR-056 proof command (cookies + `--remote-components ejs:github`, `-f 'bv*[height<=1080]+ba/b[height<=1080]' --merge-output-format mp4`) on candidate `MC0s2m80Gco`: rc 1, no media file created (log at `/tmp/vyr111_dl.log` on VyralX-Server). Tail: n-challenge solver failure (`a.addOnDisposeCallback is not a function`, deno crash), "Some web_embedded client https formats have been skipped as they are missing a URL. YouTube may have enabled the SABR-only streaming experiment", "Only images are available for download", "Requested format is not available". Same standing failure as VYR-056 (Nov 24); VYR-056 leg CLOSED as unachievable (coordinator ruling 4); WATCH151 ruling 1 (gates PENDING/BLOCKED acceptable, proceed) stands. No download-path repair was attempted (needs coordinator/owner direction per VYR-056).

## States

- Implemented YES (discovery + pool + evidence filed; work PR open) / tested PARTIAL (live discovery 20/20 queries rc 0; caption-track gates measured live 8/8 filed candidates + control, all rc 0; BGM/watermark/loudness BLOCKED on a re-probed download path) / merged NO (awaiting peer review/merge) / deployed N/A (no service changed; S2 tree left as found) / production-verified PARTIAL (pool filed from a real live discovery run + measured caption gates; render awaits the download-path repair).
- Loop stays OFF, uploader stays paused, renders held unlisted — candidates only, no publish step.

— Muse TP13
