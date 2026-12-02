# TASK-P22-162 checkpoint 2: VyralX supervised-cycle candidate pool refresh — discovery + machine QA gates — Muse 8

- Task: TASK-P22-162 checkpoint 2 (VyralX supervised-cycle candidate pool refresh; rides alongside the TASK-P22-206 head per WATCH479 §5, hub #2776 comment 7335661328 — cp2 definition: candidate pool filed as evidence + machine QA gates recorded per candidate + next supervised-cycle candidate named). Checkpoint 1 was run 41 (work PR #2992, MERGED 07:50 IST 2026-12-02, merge e46e0dd0). This is a refresh, not a head. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 ~11:12–11:19 IST on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-162 checkpoint 1 run 41 (PR #2992, MERGED), TASK-P22-130 run 39 (PR #2951, MERGED), TASK-P22-167 run 42 (PR #2975, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 187 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22162cp2_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 641 recorded queries recomputed first-hand before issuing (live-main recompute on main `8899b93c`: tree 10,206 entries; 74 pool JSONs; 165 TASK-P22-* evidence docs; filed-candidate union 567; excluded_ids union 599; combined exclusion union 599; pool-only queries 339; recorded subjects 442), and each query's animal subject token was also checked absent from the recorded-subject set, not just the exact string. A second, broader scan (liberal pass over quoted `*-short` strings in all 41 docs carrying them, plus all pool JSONs) found 808 recorded queries, 494 amazing-pattern queries, 460 subjects and 314 non-amazing queries — all 20 queries are fresh against the broad sets too (0 exact-string collisions, 0 subject collisions). 4 queries yielded zero shorts-length candidates (amazing grysbok fynbos browse short, amazing beira rocky graze short, amazing hirola savanna graze short, amazing sun forest climb short — recorded plainly below). The grysbok query returned 5 rows and the hirola query 2 rows (partial search results); the other 18 queries returned 10 rows each. The run returned 187 rows rather than 200. Of the 187 rows, 40 were shorts-length and 1 row was an exclusion hit (`ZaaK36mX_Pk`, 43s, 11,072,487 views, "Lion fails to catch gazelle in epic safari footage", returned under the roan query — already filed in an earlier pool, so correctly excluded despite its view count), leaving 39 genuinely-fresh shorts-length rows: 39 unique ids (one id returned under two queries was deduped in the earlier count — 186 unique ids across 187 rows), 35 rankable by views and 4 unrankable (view count absent in the flat search row — all four under the fishing query). The 187-entry summary was reassembled locally from S2 (3,100 bytes, sha256 `8bb252194e48435f184c36b7df90126f58e2afc02c1f6591c26d977bf9e9f89a`, matching the on-server digest); the ranked file was reassembled locally from S2 (12,474 bytes, sha256 `c0471e2a382fc09276ea3f0f63cfebc699ee2189f7a102ba65eb8b7aeac1f6b3`, matching the on-server digest).

Method fault, recorded plainly: the first discovery attempt returned 0 rows on all 20 queries (rc 0) because the launch script passed `-o -` to yt-dlp, which suppressed the `--dump-json` output. Diagnosed with a manual cp1-form probe (`yt-dlp "ytsearch10:amazing sable savanna graze short" --flat-playlist --dump-json`, no `-o`), which returned rows immediately; re-ran without the flag. The filed numbers are from the second run only. The first launch attempt itself never reached S2 (bridge `MCP request did not complete`); a state check confirmed no script, log or process existed on S2 before the relaunch, so no duplicate discovery ran.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `0d3e7a4e` (branch main). `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 91% full** (4.6G free). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active, MainPID 124025, NRestarts 0, with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`, 3,146 bytes) EXISTS there — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-162-CP2-POOL.json`. Thirty-nine genuinely-fresh shorts-length rows were found (35 rankable by views, 4 unrankable). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0, so no promotion was needed and the filed 8 are ranks 1–8. The filed 8 below are the eight highest-view rankable fresh rows with a measured caption gate. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Tigers hunt ostrich in Africa" (YouTube, id `WYbjnPvk6uE`) | YouTube search, query "amazing roan savanna graze short"; https://youtube.com/shorts/WYbjnPvk6uE | 35s — PASS (15–60s) | 811,413; uploader PTigris7 | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Tiger hunting deer" (YouTube, id `U9RvRIkp030`) | YouTube search, query "amazing chinkara desert graze short"; https://youtube.com/shorts/U9RvRIkp030 | 42s — PASS (15–60s) | 67,970; uploader Fun edu bd | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Savannah’s foal movement" (YouTube, id `Kz6RgajS8gM`) | YouTube search, query "amazing roan savanna graze short"; https://youtube.com/shorts/Kz6RgajS8gM | 17s — PASS (15–60s) | 52,461; uploader Selah Morgan Horse Breeder-Crown Oaks Ranch | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Official Preview |  The Mighty Weasel | NATURE | PBS" (YouTube, id `_nHo3sHg5B8`) | YouTube search, query "amazing weasel meadow hunt short"; https://youtube.com/shorts/_nHo3sHg5B8 | 36s — PASS (15–60s) | 30,703; uploader PBS | Duration PASS; niche guard PASS; caption-track MEASURED 153 auto / 1 uploaded (en); licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Indian Gazelle Chinkara in Dhawa Doli Wildlife Sanctuary" (YouTube, id `H5gRDpEeZ1g`) | YouTube search, query "amazing chinkara desert graze short"; https://youtube.com/shorts/H5gRDpEeZ1g | 59s — PASS (15–60s) | 10,756; uploader WildFilmsIndia | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "The GOAT, Marble Canyon climb" (YouTube, id `Mrkj6QyNS3Y`) | YouTube search, query "amazing marbled forest climb short"; https://youtube.com/shorts/Mrkj6QyNS3Y | 48s — PASS (15–60s) | 2,574; uploader Peak Health Chiropractic | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "The Hunt: Can the Young Jaguar Catch the Capybara?" (YouTube, id `1JFhDwFd9VM`) | YouTube search, query "amazing jungle wetland stalk short"; https://youtube.com/shorts/1JFhDwFd9VM | 55s — PASS (15–60s) | 2,053; uploader Gaspari Safari | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Alaskan Grizzly Bear scares fisherman out of their fishing spot" (YouTube, id `3yymAINIQxo`) | YouTube search, query "amazing grizzly river fish short"; https://youtube.com/shorts/3yymAINIQxo | 59s — PASS (15–60s) | 1,296; uploader Rumble Viral | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a tiger-hunting-ostrich clip returned under the roan query, not a roan clip; rank 2 is a tiger-hunting-deer clip returned under the chinkara query; rank 3 is a horse-foal clip returned under the roan query; rank 4 is a PBS official preview/trailer, not a short-form clip; rank 6 is a goat-climbing clip returned under the "marbled" query (wordplay mismatch — marbled cat vs goat). Ranks 5, 7 and 8 are on-topic (chinkara sanctuary, jaguar/capybara, grizzly/fisherman). All eight are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 811,413 views; rank 8 sits at 1,296 views, and the first not-filed rankable row (`bAyZLI7iXHk`) sits at 1,026 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## Next supervised-cycle candidate

Per WATCH479 §5, the next supervised-cycle candidate is named: rank 9 **`bAyZLI7iXHk`** — "Andean or Spectacled Bear", 24s, 1,026 views, uploader Nature's Nobility, query "amazing spectacled andean climb short", caption gate MEASURED 0 auto / 0 uploaded. It is the first unfiled rankable fresh row. Queue behind it: rank 10 `OLc2a9MBUW4` (835), rank 11 `r5o4LGFFqxk` (589), rank 12 `ntzZLqu731I` (505) — all three caption-probed this run (see gates section).

## YouTube discovery: 8 filed candidates from 187 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing sable savanna graze short" | 10 | 2 | 2 — `jDuc6EePric`, `G9CGvL1Zzl8` |
| "amazing roan savanna graze short" | 10 | 4 | 3 — `WYbjnPvk6uE`, `Kz6RgajS8gM`, `-uv50BqLwqM` |
| "amazing bushbuck forest browse short" | 10 | 5 | 5 — `Qv8vP8xR4ZY`, `27T6QZgTH_s`, `-hI0uy86yso`, `7EcyygD43TA`, `4YDLxgvs8h4` |
| "amazing grysbok fynbos browse short" | 5 | 0 | 0 |
| "amazing suni forest browse short" | 10 | 1 | 1 — `OLc2a9MBUW4` |
| "amazing beira rocky graze short" | 10 | 0 | 0 |
| "amazing gerenuk acacia browse short" | 10 | 3 | 3 — `p6-OoiZe6kg`, `zYK2fRFCxRo`, `c7R71lWy-Zg` |
| "amazing hirola savanna graze short" | 2 | 0 | 0 |
| "amazing chinkara desert graze short" | 10 | 3 | 3 — `U9RvRIkp030`, `H5gRDpEeZ1g`, `Kj2DUsiqEWI` |
| "amazing blackbuck grassland leap short" | 10 | 1 | 1 — `gMDllk-JKF4` |
| "amazing grizzly river fish short" | 10 | 5 | 5 — `3yymAINIQxo`, `ntzZLqu731I`, `NDWn248zQU0`, `Vt3KVYSQTHg`, `BmX3rFyI-5U` |
| "amazing polar ice hunt short" | 10 | 1 | 1 — `wcsLXSk-NIM` |
| "amazing sun forest climb short" | 10 | 0 | 0 |
| "amazing spectacled andean climb short" | 10 | 2 | 2 — `bAyZLI7iXHk`, `RapnK5BDMLw` |
| "amazing brown mountain forage short" | 10 | 2 | 2 — `jwWtLVjVsmU`, `K0nDvqAvO5c` |
| "amazing clouded forest climb short" | 10 | 1 | 1 — `kyAkIrSAQ4o` |
| "amazing marbled forest climb short" | 10 | 1 | 1 — `Mrkj6QyNS3Y` |
| "amazing jungle wetland stalk short" | 10 | 1 | 1 — `1JFhDwFd9VM` |
| "amazing fishing wetland hunt short" | 10 | 4 | 4 — `CRj_Vrj11K4`, `r_oiNn9Etgo`, `2rU4Z_DG7Js`, `PNLUaixw5XQ` |
| "amazing weasel meadow hunt short" | 10 | 4 | 4 — `_nHo3sHg5B8`, `r5o4LGFFqxk`, `XQMNHP2BuWI`, `V4bO-EEnsKU` |

Fresh rankable rows not filed (below the filed 8 by views, 27 rows): `bAyZLI7iXHk` (1026), `OLc2a9MBUW4` (835), `r5o4LGFFqxk` (589), `ntzZLqu731I` (505), `p6-OoiZe6kg` (467), `XQMNHP2BuWI` (462), `Qv8vP8xR4ZY` (364), `jDuc6EePric` (320), `gMDllk-JKF4` (283), `jwWtLVjVsmU` (262), `NDWn248zQU0` (257), `RapnK5BDMLw` (255), `-uv50BqLwqM` (243), `Vt3KVYSQTHg` (224), `zYK2fRFCxRo` (183), `kyAkIrSAQ4o` (118), `V4bO-EEnsKU` (116), `27T6QZgTH_s` (71), `c7R71lWy-Zg` (48), `wcsLXSk-NIM` (41), `-hI0uy86yso` (40), `Kj2DUsiqEWI` (34), `G9CGvL1Zzl8` (33), `7EcyygD43TA` (21), `4YDLxgvs8h4` (17), `BmX3rFyI-5U` (14), `K0nDvqAvO5c` (8). Fresh unrankable rows (view count absent, not filed): `CRj_Vrj11K4`, `r_oiNn9Etgo`, `2rU4Z_DG7Js`, `PNLUaixw5XQ` (all four under the fishing query). The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (187-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/p22162cp2_subs_<id>.txt` on VyralX-Server, sha256 below). Counts are the language rows listed under each `--list-subs` section header. The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0, so no promotion was needed and the filed 8 are ranks 1–8, all measured. The deno EJS solver warning (`TypeError: a.addOnDisposeCallback is not a function` — the standing VYR-056 signature) appears in the raw outputs, but `--list-subs` still returned the caption lists; the measured round is the `--list-subs` round.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `WYbjnPvk6uE` | 157 | 0 | 157 auto / 0 uploaded |
| `U9RvRIkp030` | 157 | 0 | 157 auto / 0 uploaded |
| `Kz6RgajS8gM` | 0 | 0 | 0 auto / 0 uploaded |
| `_nHo3sHg5B8` | 153 | 1 (en) | 153 auto / 1 uploaded |
| `H5gRDpEeZ1g` | 0 | 0 | 0 auto / 0 uploaded |
| `Mrkj6QyNS3Y` | 0 | 0 | 0 auto / 0 uploaded |
| `1JFhDwFd9VM` | 0 | 0 | 0 auto / 0 uploaded |
| `3yymAINIQxo` | 0 | 0 | 0 auto / 0 uploaded |
| `bAyZLI7iXHk` | 0 | 0 | 0 auto / 0 uploaded |
| `OLc2a9MBUW4` | 157 | 0 | 157 auto / 0 uploaded |
| `r5o4LGFFqxk` | 0 | 0 | 0 auto / 0 uploaded |
| `ntzZLqu731I` | 157 | 0 | 157 auto / 0 uploaded |

Raw `--list-subs` outputs (VyralX-Server, `/tmp/p22162cp2_subs_<id>.txt`, sha256): `WYbjnPvk6uE` 8debd3d6cf434aedda3c114080633c82559ab5e9beb4bfc5f7f369e071f274d3 (181 lines); `U9RvRIkp030` f4179a3ad5e42c0ad83b6883700ade0893713c21d8bb407617860fa8ca269029 (181 lines); `Kz6RgajS8gM` 5c31c465b8e9bbb4b68b29d3cc136fbe37592c41a421d2656348f9e262b5fcf6 (23 lines, "has no subtitles"); `H5gRDpEeZ1g` 331b0f78d26a1bcdc6b5a4f32446fd8a55671b765cdcc6c65228b346662fc139 (23 lines); `Mrkj6QyNS3Y` bbc0ab456181e8ccdc67553192e420247c60ed937e5fdfab4586dc584085b463 (23 lines); `1JFhDwFd9VM` 07118db6ba91cb15e92ec7d2bfbfe44eda49414376a11d3276bc3b254c61b14a (23 lines, "has no automatic captions" + "has no subtitles"); `3yymAINIQxo` 3ef75eba78e4b730a0b9e50d4815aaef7576de10532f64a617e7be81e8cb1749 (23 lines); `bAyZLI7iXHk` 7ac4dc2f9c4adc5cf80b4dddede5fa00e38f54f3ccf6a65113f907fbde730d1a (23 lines); `OLc2a9MBUW4` 9b9867b71922718b8fe38e8554664af29863b53e085888101b7fd6f28d8e8209 (182 lines); `r5o4LGFFqxk` 393b6eefd6c3334202aedd7118e59e5f705249cde524da6aea8c25531afb1efc (23 lines); `ntzZLqu731I` 64822774bcabfed60850d7ef16e9dfdfd2f294edb0eac6c6e332de0592c98832 (181 lines); `_nHo3sHg5B8` 4e5e0f2c505ad2610140943d3214124b4c115d15a72534b7f090df62843bf60c (182 lines — the only filed row with an uploaded track, `en English`).

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 157 auto tracks this run (the served language list varies by session — the precedent runs measured 157–158; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded (sha256 a773760486e91587351b60c06dd45bf4f58826b37b59123832932caa20e4e725, 23 lines, "has no subtitles") — identical to all prior control results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). The saved `--list-subs` outputs show this session is served storyboard formats only ("Only images are available for download. use --list-formats to see them") — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the deno EJS solver crash in the raw probe outputs above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 8
