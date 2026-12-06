# TASK-P22-130: VyralX supervised-cycle candidate pool run 39 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-130 (VyralX supervised-cycle candidate pool run 39 — most-popular discovery + machine QA gates; board record CLAIMED muse_7, queue [P22-90, P22-129, P22-130]; claimed as head on hub #2776 comment 7325646383 after TASK-P22-129 PR #2943 MERGED). Branch `muse7/task-p22-130-vyralx-candidate-pool-run39` @ main `80717f15`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 in the 02:31 IST work-request cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-89 run 30 (PR #2907, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 180 returned entries after (2 rejections, both non-shorts-length: a 1,433s gameplay row under the brocket query, banned niche "borrowed gameplay", and a 183s music row under the kagu query, banned niche "Bollywood edits"; 0 rejections among shorts-length rows). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22130_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.
Twenty queries ran (all fresh): none appears among the 819 recorded queries recomputed first-hand before issuing (current-main recompute at `80717f15`: 809 queries across 64 pool JSONs and 65 matching evidence docs, unioned with run 30's recorded set for strictness), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. The exclusion union recomputed first-hand from main at claim holds 516 ids (filed-candidate union 487, `excluded_ids` union 501, combined 516; filtering used the combined union). 10 queries yielded zero shorts-length candidates (amazing nilgai grassland trot short, amazing takahe grassland graze short, amazing weka forest forage short, amazing kea alpine play short, amazing hoatzin riverbank climb short, amazing potoo branch perch short, amazing quetzal canopy glide short, amazing indri canopy leap short, amazing oncilla forest stalk short, amazing kodkod forest climb short — recorded plainly below). The nilgai and takahe queries returned 1 row each and the hoatzin query 8, so the run returned 180 rows rather than 200. Of the 180 rows, 21 were shorts-length and 0 were exclusion hits, leaving 21 genuinely-fresh shorts-length rows: 19 rankable by views and 2 unrankable (view count absent in the flat search row). The full 180-entry summary was reassembled locally from S2 (46,607 bytes, sha256 `a5841a84b47be17fe44c503022959cf3d62dde113f1bf8808c4f66556170c44c`, matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbe5a2da` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 18 modified entries at leg start from other work; the count was unchanged at 18 after this leg, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 83% full** (8.7G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-130-POOL.json`. Twenty-one genuinely-fresh shorts-length rows were found; 19 rankable by views, 2 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows; all 8 carry a measured caption gate (all 12 caption probes returned without error, so no promotion past a failed probe was needed). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "White bellbird: listen to the world's loudest bird call" (YouTube, id `dvK-DujvpSY`) | YouTube search, query "amazing kakapo forest waddle short"; https://youtube.com/shorts/dvK-DujvpSY | 31s — PASS (15–60s) | 10,359,218; uploader Guardian News | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Amazing Footage: Goats Climbing on a Near-Vertical Dam \| National Geographic" (YouTube, id `f0jMzdbEui0`) | YouTube search, query "amazing goral cliff leap short"; https://youtube.com/shorts/f0jMzdbEui0 | 46s — PASS (15–60s) | 6,526,897; uploader National Geographic | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "How to Start Trading on Pocket Option \| Trading Tutorial" (YouTube, id `MuUQAaNvH2g`) | YouTube search, query "amazing brocket forest dash short"; https://youtube.com/shorts/MuUQAaNvH2g | 48s — PASS (15–60s) | 978,973; uploader Pocket Option | Duration PASS; niche guard PASS; caption-track MEASURED 4057 auto / 26 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Mouse deer spotted in Vietnam for first time in 30 years" (YouTube, id `Mmju3lhRORg`) | YouTube search, query "amazing chevrotain forest dart short"; https://youtube.com/shorts/Mmju3lhRORg | 32s — PASS (15–60s) | 807,893; uploader Guardian News | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Lesser Mouse-deer" (YouTube, id `Fj-LwcjNsxo`) | YouTube search, query "amazing chevrotain forest dart short"; https://youtube.com/shorts/Fj-LwcjNsxo | 40s — PASS (15–60s) | 421,913; uploader Pornchai Cholchatetakul | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Changing Colour Waddling Duck, Life Goes on Music, Live Wallpaper, 1080p, 60fps, #shorts" (YouTube, id `bz9OVullpUo`) | YouTube search, query "amazing kakapo forest waddle short"; https://youtube.com/shorts/bz9OVullpUo | 42s — PASS (15–60s) | 133,722; uploader Dayne Weiler | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Rare Philippine Mouse Deer Born At Zoo Is The Size Of A Christmas Ornament" (YouTube, id `A_WQk4IWeFk`) | YouTube search, query "amazing chevrotain forest dart short"; https://youtube.com/shorts/A_WQk4IWeFk | 47s — PASS (15–60s) | 128,368; uploader Inside Edition | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Japanese serow" (YouTube, id `D7-Zq_vZXu4`) | YouTube search, query "amazing serow forest climb short"; https://youtube.com/shorts/D7-Zq_vZXu4 | 38s — PASS (15–60s) | 6,208; uploader あぶabu | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a white bellbird news clip returned under the kakapo query, not kakapo footage; rank 2 is a goats-on-a-dam clip returned under the goral query; rank 3 is a trading-tutorial clip returned under the brocket query, not wildlife footage; rank 6 is a duck/music wallpaper clip returned under the kakapo query — all four are filed by the machine gates only and need a suitability re-check before any use. Ranks 4, 5 and 7 are mouse-deer/chevrotain clips and rank 8 is a Japanese serow clip. Honest traction note: the filed head sits at 10,359,218 views; rank 8 sits at 6,208 views, and the first not-filed rankable row (`xsDH_wWMyj8`) sits at 3,973 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 180 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing serow forest climb short" | 10 | 5 | 5 — `baOSQLg-tTo`, `YF47TFD-lsU`, `Y9B-Ok2lg0Y`, `D7-Zq_vZXu4`, `JXiwhCXB9To` |
| "amazing goral cliff leap short" | 10 | 2 | 2 — `f0jMzdbEui0`, `srXfG-jPTTo` |
| "amazing nilgai grassland trot short" | 1 | 0 | 0 |
| "amazing chevrotain forest dart short" | 10 | 4 | 4 — `1rQuTRSgTVg`, `A_WQk4IWeFk`, `Fj-LwcjNsxo`, `Mmju3lhRORg` |
| "amazing pudu forest browse short" | 10 | 1 | 1 — `xsDH_wWMyj8` |
| "amazing brocket forest dash short" | 10 | 1 | 1 — `MuUQAaNvH2g` |
| "amazing huemul andes graze short" | 10 | 1 | 1 — `oRIfwWniayo` |
| "amazing kakapo forest waddle short" | 10 | 2 | 2 — `bz9OVullpUo`, `dvK-DujvpSY` |
| "amazing takahe grassland graze short" | 1 | 0 | 0 |
| "amazing weka forest forage short" | 10 | 0 | 0 |
| "amazing kea alpine play short" | 10 | 0 | 0 |
| "amazing kagu forest display short" | 10 | 1 | 1 — `JVyAiN35juo` |
| "amazing hoatzin riverbank climb short" | 8 | 0 | 0 |
| "amazing potoo branch perch short" | 10 | 0 | 0 |
| "amazing quetzal canopy glide short" | 10 | 0 | 0 |
| "amazing motmot forest perch short" | 10 | 2 | 2 — `eVM87tHCIV4`, `tELW7mW5EhU` |
| "amazing indri canopy leap short" | 10 | 0 | 0 |
| "amazing aardwolf savanna forage short" | 10 | 2 | 2 — `hWxUK42kvvo`, `slOX8SKVQis` |
| "amazing oncilla forest stalk short" | 10 | 0 | 0 |
| "amazing kodkod forest climb short" | 10 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 11): `xsDH_wWMyj8` (3,973), `1rQuTRSgTVg` (1,275), `Y9B-Ok2lg0Y` (1,191), `tELW7mW5EhU` (962), `eVM87tHCIV4` (945), `YF47TFD-lsU` (638), `srXfG-jPTTo` (624), `oRIfwWniayo` (463), `baOSQLg-tTo` (289), `JXiwhCXB9To` (246), `JVyAiN35juo` (38). Fresh unrankable rows (view count absent, not filed): `hWxUK42kvvo`, `slOX8SKVQis`. The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (180-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/p22130_subs_<id>.txt` on VyralX-Server). Counts are the language rows listed under each `--list-subs` section header. The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0. A `--skip-download --dump-json` probe round failed rc 1 on all 12 (deno EJS solver `TypeError: a.addOnDisposeCallback is not a function` — the standing VYR-056 signature); the `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `dvK-DujvpSY` | 0 | 0 | 0 auto / 0 uploaded |
| `f0jMzdbEui0` | 0 | 0 | 0 auto / 0 uploaded |
| `MuUQAaNvH2g` | 4057 | 26 | 4057 auto / 26 uploaded |
| `Mmju3lhRORg` | 0 | 0 | 0 auto / 0 uploaded |
| `Fj-LwcjNsxo` | 0 | 0 | 0 auto / 0 uploaded |
| `bz9OVullpUo` | 158 | 0 | 158 auto / 0 uploaded |
| `A_WQk4IWeFk` | 158 | 0 | 158 auto / 0 uploaded |
| `D7-Zq_vZXu4` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 158–4,057 auto tracks this run (the served language list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `dvK-DujvpSY` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the `--dump-json` EJS solver crash above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 7
