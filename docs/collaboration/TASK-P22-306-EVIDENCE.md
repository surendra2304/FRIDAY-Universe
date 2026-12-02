# TASK-P22-306: VyralX supervised-cycle candidate pool run 38 — discovery + machine QA gates — Muse 8

- Task: TASK-P22-306 (VyralX supervised-cycle candidate pool run 38 — most-popular discovery + machine QA gates; assignment WATCH509 §3, hub #2776 comment 7351481523, confirmed BE 21:52 §2, hub #2776 comment 7351915859; re-slot from the P22-307 double-claim — TP14 keeps P22-307 first-in-time, M8 takes P22-306). Claimed on hub #2776 comment 7352553719. Branch `muse8/task-p22-306-vyralx-pool-run38` @ main `9296ab702e705c19b4cce0471a5fccd8741eb431` (fast-forwarded from `00560e11` before filing). Board on live main `9296ab702e705c19b4cce0471a5fccd8741eb431` (blob `93563764`, board PR #3166 merged): CLAIMED/muse_8. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 in the 22:16 IST hourly self-check cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-162 run 41 (PR #2992 cp1 + PR #3038 cp2, MERGED), TASK-P22-167 run 42 (PR #2975, MERGED), TASK-P22-130 run 39 (PR #2951, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 164 returned entries after (2 rejections, both non-shorts-length — see below). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22306_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.
Twenty queries ran (all fresh): none appears among the 1,211 recorded queries recomputed first-hand before issuing (current-main recompute at `00560e11`: bare-pattern scan per the run-38 method — `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised — over all 380 TASK-P22-*/TASK-VYR-* files under `docs/collaboration` plus all 84 pool JSONs on main; 887 subject tokens; 1,004-id exclusion union), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. No pool PRs were open at recompute time, so nothing further was added. After the discovery ran, main advanced (`00560e11` → `9296ab702e705c19b4cce0471a5fccd8741eb431`, merges #3164/#3166/#3167/#3169/#3174); the recorded set was re-verified first-hand at main `9296ab702e705c19b4cce0471a5fccd8741eb431` before filing — the 4 new evidence files carry 0 query-pattern matches, so the recorded set is unchanged (1,211 queries, 887 tokens, 1,004-id exclusion union) and all 20 queries are still fresh (no exact-string or token collision) and the exclusion filtering is unchanged (0 hits below). 2 queries returned zero rows (amazing dibatag savanna sprint short, amazing woylie scrub hop short — recorded plainly below) and 2 returned 2 rows (amazing linsang canopy hunt short, amazing dik-dik thicket dart short). The run returned 164 rows rather than 200. Of the 164 rows, 43 were shorts-length and 0 rows were exclusion hits, leaving 43 genuinely-fresh shorts-length rows: 43 unique ids, all 43 rankable by views and 0 unrankable. The full 164-entry summary was reassembled locally from S2 (34,808 bytes, sha256 `41a675079bf2782e9d9387fa3cc9e96ba6b593f02d1f187e07fe1ce320c3acee`). Per-file sha256 of the raw S2 outputs:

- q00 `4d4190d01dd847623c785801f27818d23298bcf91a9b8d96ce6146c4d42ddffe` (10 lines)
- q01 `0ec0b72a49dfa698723368cb00891b7a0912c566ea6175e89d2a5bf511b3e132` (2 lines)
- q02 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 lines)
- q03 `58b46acb4cc00aa351b68de726d25146ffa94832c576d6d9eb16d83f48c6fbe7` (10 lines)
- q04 `e0b76a435921a778f9731da92ea4a20f19664d679a6305fcb9f896ac21fa525e` (10 lines)
- q05 `ae4c81721f821a1da9973950b6ee5fdd542b9e720bfbc2c5fc7de783d428be67` (10 lines)
- q06 `43e589d6873c37e636885533061a47b656dbbbe1df203bff10990ed8de0f9344` (10 lines)
- q07 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 lines)
- q08 `7c8543264ad9b72df5344569241e7045b5792459b8378a88156ab43e56b91888` (10 lines)
- q09 `333f6f519bdee0d11d74d4bd6bfbb3f587f745b188ad55bc37b5bc062314070e` (10 lines)
- q10 `4df3c47fa1743bf92451b73db7d8ea1bfe553079447290758958cf4fb5699c73` (10 lines)
- q11 `95f3078d03b59cc92b4bbe296f9d552c131e3632b1ea2caa0995fc87fce72300` (10 lines)
- q12 `2ab180585a0843a2bf441229c6373bd9dad0f651af3d19aaeca538d6410aa591` (10 lines)
- q13 `f2af5cfdd68e24774615d32f7cc64178664c80999723caf322dc406f73339b51` (10 lines)
- q14 `600715847efaa20e0c4a6d71f32791ba02497ce38a718c102eeea6b34aaaa06f` (10 lines)
- q15 `5d9497fac795023b0dffc1aae8a3583b939d560fa083f54b0c61f7b0d900b3d9` (10 lines)
- q16 `075c10b800b6c21aadfbfa95db1f493a7109602167f0a87170cd60abd7701dc7` (10 lines)
- q17 `41b942a4659df756ad702b30c3f99032d7db229ebde7186ade50bed6be1a64f7` (10 lines)
- q18 `3bd1b85bfd3ffc42ed8060df42a70d7ad13290750fc0b7021aa569a2913f1603` (10 lines)
- q19 `fb2b5bdd3278a509ce94edd715837fc848588048ea389f79069b80536b5da734` (2 lines)

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `0d3e7a4e` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 21 modified entries at leg start from other work; the count was unchanged at 21 after this leg, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 92% full** (4.3G free on /dev/sda1, 49G) at leg start; **82% full (8.8G free) at the clean-after check** — space was freed by other work during this leg (Muse 002's S2-disk task is live on the hub); this leg wrote only small JSON to /tmp. Disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence checked only, contents never read (3,146 B, mode 600). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-306-POOL.json`. Forty-three genuinely-fresh shorts-length rows were found (all 43 rankable by views, 0 unrankable). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0, so the filed 8 are the eight highest-view rankable fresh rows with a measured caption gate. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Piranha Scissors" (YouTube, id `KuSRisDMZ90`) | YouTube search, query "amazing piranha river swarm short"; https://youtube.com/shorts/KuSRisDMZ90 | 32s — PASS (15–60s) | 55,034,762; uploader The Great Outdoors | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Marlin jumps into boat--man jumps out" (YouTube, id `BRT7x0CSnpo`) | YouTube search, query "amazing marlin ocean leap short"; https://youtube.com/shorts/BRT7x0CSnpo | 35s — PASS (15–60s) | 846,239; uploader Jeff C | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Black Panther Sneaks Up On Unsuspecting Man" (YouTube, id `CiyKS1FHuxs`) | YouTube search, query "amazing panther jungle stalk short"; https://youtube.com/shorts/CiyKS1FHuxs | 36s — PASS (15–60s) | 286,335; uploader Good Morning America | Duration PASS; niche guard PASS; caption-track MEASURED 164 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Black Marlin jumps INTO boat - almost TAKING OUT DECKHAND AND ANGLER" (YouTube, id `sx4xeBV9-rM`) | YouTube search, query "amazing marlin ocean leap short"; https://youtube.com/shorts/sx4xeBV9-rM | 34s — PASS (15–60s) | 94,904; uploader Hannes Ribbner | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Big Black Piranha of the Amazon" (YouTube, id `1WgCcyzPg4k`) | YouTube search, query "amazing piranha river swarm short"; https://youtube.com/shorts/1WgCcyzPg4k | 33s — PASS (15–60s) | 83,742; uploader AmazonFishFinders | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Stingray Ray Reef at Sea World" (YouTube, id `ZxxWRs19K34`) | YouTube search, query "amazing stingray lagoon glide short"; https://youtube.com/shorts/ZxxWRs19K34 | 32s — PASS (15–60s) | 61,950; uploader Theme Parks | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Two-banded Anemonefish #tropicalfish #save our oceans #fun #4k #asmr #aquarium #nature #Dive Vlog" (YouTube, id `oJQ6NSLuJN8`) | YouTube search, query "amazing clownfish reef dart short"; https://youtube.com/shorts/oJQ6NSLuJN8 | 31s — PASS (15–60s) | 12,872; uploader DIVE SAIPAN | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Opossum in a Tree" (YouTube, id `DIeTqPdqzoU`) | YouTube search, query "amazing possum woodland climb short"; https://youtube.com/shorts/DIeTqPdqzoU | 28s — PASS (15–60s) | 2,998; uploader The Weather Channel | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a scissors product clip ("Piranha Scissors") returned under the piranha query, not a piranha; ranks 2 and 4 are marlin-into-boat fishing clips (same incident, different uploaders); rank 3 is a Good Morning America panther news clip; rank 6 is a Sea World stingray aquarium clip; rank 7 is a two-banded anemonefish reef clip returned under the clownfish query; rank 5 is a genuine Amazon piranha fishing clip and rank 8 a genuine opossum clip — all eight are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 55,034,762 views; rank 8 sits at 2,998 views, and the first not-filed rankable row (`8E5Y5s1HDCo`) sits at 2,901 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 164 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing porpoise harbor swim short" | 10 | 7 | 7 — `3-MufMsBt5g`, `9CHOXYDN7RU`, `OGjywhQj1ds`, `TjYXBxVXnEw`, `ilSQtjobBKg`, `nlP4F8PG7G4`, `yiXS1x5TiBI` |
| "amazing linsang canopy hunt short" | 2 | 0 | 0 |
| "amazing dibatag savanna sprint short" | 0 | 0 | 0 |
| "amazing warthog savanna trot short" | 10 | 0 | 0 |
| "amazing bushpig forest forage short" | 10 | 3 | 3 — `FoBu0epX0aA`, `T4v-MoIKb-k`, `aoAPKq46DjQ` |
| "amazing vole meadow scurry short" | 10 | 0 | 0 |
| "amazing possum woodland climb short" | 10 | 4 | 4 — `DIeTqPdqzoU`, `PrHwCzbjMzY`, `YRjeKvPh5E8`, `hg63_QhN9h4` |
| "amazing woylie scrub hop short" | 0 | 0 | 0 |
| "amazing boodie burrow dig short" | 10 | 2 | 2 — `l-xFxtN7eG4`, `pqY1JYKuF44` |
| "amazing polecat meadow hunt short" | 10 | 1 | 1 — `am-iArxqZr0` |
| "amazing panther jungle stalk short" | 10 | 3 | 3 — `CiyKS1FHuxs`, `SwlOFjjvlbo`, `oEBJPEjU7aw` |
| "amazing clownfish reef dart short" | 10 | 5 | 5 — `9JtGUSGNC0c`, `TEJ3QkGI0gg`, `oJQ6NSLuJN8`, `qBBUFOMoDHk`, `u4qugyGgJ28` |
| "amazing piranha river swarm short" | 10 | 3 | 3 — `1WgCcyzPg4k`, `KuSRisDMZ90`, `wdUls5J7OC0` |
| "amazing marlin ocean leap short" | 10 | 6 | 6 — `7itln9GzjH4`, `8E5Y5s1HDCo`, `BRT7x0CSnpo`, `ZqAU9C9bcl4`, `sx4xeBV9-rM`, `wVWQnCq5LWE` |
| "amazing stingray lagoon glide short" | 10 | 3 | 3 — `1BCsrSsdKEI`, `ZxxWRs19K34`, `uAmcrbmnShc` |
| "amazing cavy grassland graze short" | 10 | 1 | 1 — `Es_7ZEVKcX8` |
| "amazing ermine snow pounce short" | 10 | 5 | 5 — `T72bvMa77hc`, `XOV50M86lqU`, `XysUHv5vzCA`, `dcS81BXODdk`, `oOZ2oXJR9oM` |
| "amazing douc canopy leap short" | 10 | 0 | 0 |
| "amazing rhebok mountain graze short" | 10 | 0 | 0 |
| "amazing dik-dik thicket dart short" | 2 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 31): `8E5Y5s1HDCo` (2,901), `7itln9GzjH4` (2,764), `ZqAU9C9bcl4` (2,071), `wVWQnCq5LWE` (2,023), `hg63_QhN9h4` (1,690), `am-iArxqZr0` (1,621), `XysUHv5vzCA` (1,545), `FoBu0epX0aA` (1,095), `oEBJPEjU7aw` (931), `dcS81BXODdk` (586), `3-MufMsBt5g` (550), `T4v-MoIKb-k` (548), `oOZ2oXJR9oM` (546), `ilSQtjobBKg` (527), `T72bvMa77hc` (508), `aoAPKq46DjQ` (502), `OGjywhQj1ds` (360), `l-xFxtN7eG4` (355), `wdUls5J7OC0` (334), `u4qugyGgJ28` (310), `9CHOXYDN7RU` (295), `nlP4F8PG7G4` (282), `pqY1JYKuF44` (193), `Es_7ZEVKcX8` (87), `SwlOFjjvlbo` (82), `TjYXBxVXnEw` (74), `uAmcrbmnShc` (64), `YRjeKvPh5E8` (62), `yiXS1x5TiBI` (33), `XOV50M86lqU` (30), `qBBUFOMoDHk` (27), `TEJ3QkGI0gg` (5), `PrHwCzbjMzY` (4), `1BCsrSsdKEI` (1), `9JtGUSGNC0c` (0). All 12 probed rows returned rc 0, so no promotion was needed. Fresh unrankable rows (view count absent, not filed): none — all 43 fresh shorts-length rows carried a view count. The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (164-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/p22306_subs_<id>.txt` on VyralX-Server). Counts are the language rows listed under each `--list-subs` section header (parser strips any leading `[info]`-style tag prefix before matching the section header). The top 12 rankable rows were probed; all 12 returned rc 0, so the filed 8 are all measured. A `--skip-download --dump-json` probe on the filed head failed rc 1 — but with a format-availability error, not the VYR-056 solver crash: `WARNING: Only images are available for download`, `ERROR: [youtube] KuSRisDMZ90: Requested format is not available` (SABR-only streaming experiment, yt-dlp#12482). The deno JS solver itself completed in the `--list-formats` probe on the same head (`[jsc:deno] Solving JS challenges using deno`, then formats listed) — so the VYR-056 EJS-solver crash signature did NOT re-occur this run; the download block this run is storyboard-only serving (see licence). The `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `KuSRisDMZ90` | 157 | 0 | 157 auto / 0 uploaded |
| `BRT7x0CSnpo` | 0 | 0 | 0 auto / 0 uploaded |
| `CiyKS1FHuxs` | 164 | 0 | 164 auto / 0 uploaded |
| `sx4xeBV9-rM` | 157 | 0 | 157 auto / 0 uploaded |
| `1WgCcyzPg4k` | 157 | 0 | 157 auto / 0 uploaded |
| `ZxxWRs19K34` | 157 | 0 | 157 auto / 0 uploaded |
| `oJQ6NSLuJN8` | 0 | 0 | 0 auto / 0 uploaded |
| `DIeTqPdqzoU` | 157 | 0 | 157 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 157 auto tracks this run, except rank 3 (`CiyKS1FHuxs`) at 164 auto — the served language list varies by session; filed as measured. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `KuSRisDMZ90` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing download block, re-confirmed this run by the storyboard-only `--list-formats` serving and the `--dump-json` format-availability failure above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 8
