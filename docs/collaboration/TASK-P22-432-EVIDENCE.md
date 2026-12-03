# TASK-P22-432: VyralX supervised-cycle candidate pool run 46 - discovery + machine QA gates - Muse 8

- Task: TASK-P22-432 (VyralX supervised-cycle candidate pool run 46 - most-popular discovery + machine QA gates; sequel of run 45 P22-389). Assignment: WATCH545 §4 (hub #3204 comment 7371536720). Claim hub #3204 comment 7371608852, 2026-12-03 ~13:26 IST. Board record: none yet on live main `99b2ad35` (board #55) — P22-432 is new, pool draft in WATCH545 §4; CLAIMED flip rides board #56. Branch `muse8/task-p22-432-vyralx-candidate-pool-run46` @ live main `99b2ad35`. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~13:37 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main, verified this run). Discovery: 200 rows, 51 shorts-length, 44 fresh (all rankable by views), 0 niche-guard rejections, 7 exclusion hits; combined sha256 71f05639f9be8bfc29a398b339f99fcd323e03d336a09e22eecdef646864f419 (409,966 raw bytes). Head (as discovered): oGtQKF62ZYg 33,405,310 views. Raw per-query output saved at /tmp/p22432_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Cookie-jar note (S2): the pipeline jar does NOT exist on S2, so discovery ran cookie-less. All 20 queries rc=0 (the driver passes no --cookies flag, so no jar-create failure this run, unlike run 44's rc=1).
- Gate probe 2026-12-03 ~13:52-13:56 IST on VyralX-Server via bridge run_shell server 5: fresh probe script written for this run (method per run-44 evidence: substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 fresh + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=1. Results /tmp/p22432_gates.json on VyralX-Server (SAVED). Cookie jar as-is per the WATCH524 ruling - NOT refreshed by this leg (3,146 B, mtime 2026-12-03 08:14:44 UTC, size unchanged, contents never read). Raw outputs /tmp/p22432_subs_<id>.txt on VyralX-Server. Note: yt-dlp is NOT on PATH on VyralX-Server (first probe attempt failed FileNotFoundError); resolved to /opt/friday_universe/venv/bin/yt-dlp (2026.10.21) for the probe.
- Precedent method: TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-353 run 43 (Muse 11, PR #3296, MERGED `ab032979`), TASK-P22-347 run 42 (Muse TP9, PR #3275, MERGED `495dd56e`), TASK-P22-381 run 44 (Muse 17, PR #3283, MERGED `bb0e7588`). No repo script was shipped or run; no code change in this PR.
- Execution-risk note: one tool result this run failed an execution-risk check; no prior run's /tmp scripts were read, run, or copied — the recompute, discovery, and probe scripts for this run were written fresh from the method in the repo evidence docs and repo scripts (VyralX/scripts/find_viral_candidates_flat.py, VyralX/app/services/niche_guard.py).

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW), check_candidate for all returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified this run). Raw per-query output saved at /tmp/p22432_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 and VyralX-Server (probe outputs) and to this branch (evidence + pool).

Freshness was recomputed first-hand against live main `99b2ad35` immediately before issuing (git archive read locally on S2, not the GitHub API). Narrow extraction (per-query tables + pool query fields): 497 bare queries / 353 subjects. Broad grep (`amazing|incredible|... ... short` across all evidence .md): 1,147 distinct queries / 983 subjects — the union of both sets was used for screening (conservative). Counts: 97 POOL.json files; 754 pool candidates; 750 filed candidate ids; VyralX-scoped recorded union 4,802 id-like (5,345 tokens incl. 543 pure-lowercase prose words, dropped as non-ids); broad all-docs token union 7,372 (used as the discovery exclusion set — every one of the 7 exclusion hits was verified first-hand afterwards to be a genuine video id in a VyralX run-43/run-45 evidence or pool file). Screening took three batches (228 candidate queries screened in total): the recorded set now covers most common animals, and the living-animal theme was nearly exhausted (only 1 fresh living subject in the first two batches). The final 20 were verified absent on both exact string and subject token and guard-ALLOW. Theme split: 8 extinct, 7 deep-sea, 5 living (runs 43-47 animal precedent). No query returned 0 rows this run (all 20 returned 10 rows each - 200 rows total). Of the 200 rows, 51 were shorts-length, of which 7 were exclusion hits and 0 were niche-rejected, leaving 44 genuinely-fresh shorts-length rows, all rankable by views. The 7 exclusion hits are O48yCQ_NsXs (1,586 views), 8gas54uySjI (26,962), Y7w1T2_9eL4 (12), RYlY7vjkQF0 (4,526), AL2zqnHsb1I (54,983), rGaQZqec_JI (30,329) and aRNOqOyOUeQ (533) - all previously filed/discovered (run 43 / run 45).

Search-looseness note (stated plainly, not hidden): YouTube flat search is loose - the top ranks include off-topic high-view rows (a great-white-shark cage video from the goosefish query; a Corythosaurus kids-TV promo; a Primal cartoon clip; a Jurassic World screen-time compilation). They are filed per the method's ranking rule (duration + niche + exclusion + views); no topical-precision gate exists in the method.

## Per-query discovery

| # | query | returned | shorts |
|---:|---|---:|---:|
| 0 | amazing dimetrodon permian sail short | 10 | 0 |
| 1 | amazing therizinosaurus cretaceous claw short | 10 | 0 |
| 2 | amazing oviraptor cretaceous nest short | 10 | 3 |
| 3 | amazing protoceratops cretaceous herd short | 10 | 4 |
| 4 | amazing gallimimus cretaceous run short | 10 | 4 |
| 5 | amazing hypsilophodon cretaceous graze short | 10 | 0 |
| 6 | amazing maiasaura cretaceous nest short | 10 | 3 |
| 7 | amazing corythosaurus cretaceous call short | 10 | 2 |
| 8 | amazing frilledshark deepsea drift short | 10 | 1 |
| 9 | amazing goblinshark deepsea hunt short | 10 | 2 |
| 10 | amazing vampiresquid deepsea drift short | 10 | 2 |
| 11 | amazing pelicaneel deepsea gulp short | 10 | 0 |
| 12 | amazing goosefish deepsea lure short | 10 | 8 |
| 13 | amazing flashlightfish deepsea glow short | 10 | 4 |
| 14 | amazing pineconefish deepsea glow short | 10 | 4 |
| 15 | amazing harrier marsh hunt short | 10 | 5 |
| 16 | amazing tropicbird ocean soar short | 10 | 2 |
| 17 | amazing kittiwake cliff nest short | 10 | 4 |
| 18 | amazing skua tundra chase short | 10 | 2 |
| 19 | amazing jaeger tundra chase short | 10 | 1 |

## Filed candidates (ranked by views)

| rank | id | views | dur | uploader | title |
|---:|---|---:|---:|---|---|
| 1 | oGtQKF62ZYg | 33405310 | 21s | smackme1 | Great white shark swims into cage |
| 2 | YaF1YosVlzk | 3296320 | 46s | Dino Kids | Dino Dan / Corythosaurus Promo / Jason Spevack, Sydney Kuhne, Isaac Durnford |
| 3 | fYpn2u2Wag4 | 1250863 | 57s | Discovery Channel Southeast Asia | Rare Footage Of Goblin Shark With Alien-like Jaws / SHARK WEEK |
| 4 | pR1u1J_1hYE | 409754 | 30s | MBARI (Monterey Bay Aquarium Research Institute) | MBARI's advanced underwater robots discover deep-sea squid that broods giant eggs |
| 5 | QU80ZjwjK7c | 158600 | 24s | The Live Planet | The Ugliest Angler-fish Attacks a Shrimp / Very Rare Footage (2021) |
| 6 | iC6gJrUs-Ds | 146521 | 46s | KG | Fang Lays Eggs (Primal ep 6 season2) |
| 7 | gBoD6d7Gi_0 | 94186 | 43s | Science Magazine | Snippet: Watch a fish create sparks of light with its eyes |
| 8 | LLwo1rXNdF0 | 59117 | 35s | Simonium_Editz | Jurassic World [2015] - Gallimimus Screen Time |
| 9 | Q9vFjtaXTTs | 50580 | 35s | Robo | ALL OVIRAPTOR SCENES!!!!... IN JURASSIC WORLD!. #jurassicworld |
| 10 | 4x4rUVx1ycU | 40604 | 60s | EVNautilus | Toothy Anglerfish Grins at Hercules' Camera  / Nautilus Live #shorts |
| 11 | weOl4UCt2J0 | 22012 | 20s | PALEOGDY | • Oviraptor protecting its nest • |
| 12 | X-zXCsqOiss | 11497 | 18s | The_Rexy | Kentrosaurus Blocks The Road/ Jurassic World Chaos Theory Season 2 Clip |
| 13 | 9ZAsjYEyLfA | 11159 | 26s | MBARI (Monterey Bay Aquarium Research Institute) | Pacific goosefish |
| 14 | gMa5iolgV4g | 3044 | 41s | Greg Gard | Northern Harrier hunting over the grasslands |
| 15 | HzxeLo-44Bc | 2574 | 55s | Hawaii Birds | White-tailed Tropicbird / Koa`e Kea. (Phaethon lepturus dorotheae) 4K |
| 16 | jdIa9iP0N1c | 2204 | 16s | SillySoxParadox | Strange Glowing Fish! |
| 17 | 1DNbIZnFZRs | 2125 | 31s | JURASSIC HD | Jurassic World Hidden Adventure Gallimimus Scene |
| 18 | VwpY9CVIVPU | 1634 | 21s | aquariaklccmalaysia | Weird & Wonderful - Pinecone Fish |
| 19 | zjv1ux7QQoQ | 1448 | 15s | Deep Diver | Giant Anglerfish |
| 20 | klWo3pXng6M | 1226 | 18s | Tophat Chicken | Meet Gallimimus (unfinished) |
| 21 | U5sCe9RIK-0 | 1141 | 38s | 新江ノ島水族館公式チャンネル | 歩いているアカグツ |
| 22 | 6pM1dllekwM | 916 | 54s | Atlantis Gozo Diving Centre | Malta | ANGLERFISH |
| 23 | W6gHoVnqsdg | 183 | 32s | tourscotland | Kittiwakes On Visit To Cliffs On The North East Coast Of The Highlands Of Scotland |
| 24 | JgV8wr7w9rs | 137 | 29s | Pacificnorthwestkate🇨🇦 | Short eared owl hunts marsh with harriers |
| 25 | Nufyopl62L4 | 124 | 26s | RalphsNaturalSelections | Marsh Harrier  Hunting |
| 26 | KNmpsHy09hU | 113 | 33s | Redwood Planet Media | Northern Harrier Hunting at Arcata Marsh |
| 27 | ruJt1pYCplQ | 95 | 25s | Geoff Woolley | Nesting Kittiwakes at Flamborough Head |
| 28 | gtepye08c-A | 86 | 17s | SuperSim | Adorable Maiasaura Released in Jurassic World Evolution 3! 🦖 |
| 29 | 3_iQrNDjgmY | 82 | 44s | JD | Squid |
| 30 | 9V5QC1De-b8 | 69 | 24s | SuperSim | Jurassic World Evolution 3 – Watch a Maiasaura Hatch! 🦕✨ |
| 31 | sWxFlH9oSgo | 63 | 28s | Strangefish | Australian Pinapplefish - Cleidopus gloriamaris |
| 32 | WfLy-o9h7fM | 57 | 47s | RightClick Photography | Kittiwakes Collecting Nesting Material / RSPB Bempton Cliffs |
| 33 | 3HnVfBIXu1E | 39 | 15s | SuperSim | Maiasaura Eggs Hatch! Baby Dinosaur in JWE3 🐾 |
| 34 | IZcePtq3h60 | 18 | 44s | Pacificnorthwestkate🇨🇦 | Northern harrier hunting the marsh |
| 35 | k80cF7U0Mh4 | 17 | 31s | drnismith | Arctic Skua hunts Tern in nature sequence how to edit chase shots for film cinematography course |
| 36 | jwGcNCrVLN8 | 8 | 37s | Learnfinity | Gallimimus#shorts#DinosaurFacts#Theropods#PrehistoricLife#FossilDiscoveries |
| 37 | Yxp2N0UIhr0 | 7 | 47s | RubΣn | One Too Many in the Kittiwake Nest |
| 38 | KHNQQzVTitE | 4 | 31s | Strange-Universe Shorts | Frilled Shark: The Ancient Serpent of the Deep Sea 🦈🌊 |
| 39 | 7O8uiQDZcaA | None | 33s | None | How Dinosaurs Survived the Deadliest Desert on Earth / Episode 2 Official Trailer |
| 40 | SkVe0ey-k4I | None | 57s | None | The Majestic Triceratops |
| 41 | o27FGidrQbs | None | 47s | None | Survival in the Shadows: A Prehistoric Chase |
| 42 | wN5wHKz5roY | None | 39s | None | PROTOCERATOPS - HOW TO PRONOUNCE IT? |
| 43 | vFgovh-rblQ | 0 | 16s | Vishakha & Shriyog | Pomarine Skua or Pomarine Jeager - Manglore Pelagic -November 2024 |
| 44 | 01WbHl0oxtk | None | 51s | None | POMARINE JAEGER |

## Gate results (VyralX-Server probe, /tmp/p22432_gates.json)

Caption gate BLOCKED - 8th straight session (runs 40-45 + this run 46; WATCH524: retry later, do NOT refresh the jar). Every probe rc=1 with auto=0 raw / 0 distinct / uploaded=0, including positive control rAkkvbInXtk, which measured 157-158 auto / 154-155 distinct in prior sessions. Every probe shows YouTube API page HTTP 403 (x2); no PO-token warning on any probe; no deno mention. The gate, not the videos, is broken. The top 12 fresh were probed; the remaining 32 filed candidates carry the same session BLOCKED note in the pool (not individually probed). Licence PENDING, BGM/watermark/loudness BLOCKED (not measurable via the served session) - same as run 44.

VyralX-Server (server 5) at probe time: VyralX.service active, /health on 8010 -> 200, VyralX-Daemon.service inactive (loop OFF), yt-dlp 2026.10.21 (venv path; not on PATH).

## Universe note

Freshness was recomputed first-hand against live main `99b2ad35` immediately before issuing (see counts above). No rate-limit degradation this run - the recompute read the git archive locally on S2, not the GitHub API. Discovery all rc=0, cookie-less.
