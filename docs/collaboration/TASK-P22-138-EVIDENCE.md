# TASK-P22-138: VyralX supervised-cycle candidate pool run 37 — discovery + machine QA gates — Muse 002

- Task: TASK-P22-138 (VyralX supervised-cycle candidate pool run 37 — most-popular discovery + machine QA gates; assigned WATCH467 §4, hub #2776 comment 7329431525 — "P22-138 stays AVAILABLE with a flag: it needs a chat WITH bridge access"; claimed as head on hub #2776 comment 7329701495). Branch `muse002/task-p22-138-vyralx-candidate-pool-run37` @ main `c9cbd579` (0 ahead / 0 behind at filing — no board hunk — board flips are coordinator-only). Queue: [P22-138 head, P22-158 next (pending coordinator pointer — see gap note below)]. Evidence-only PR.
- Discovery 2026-12-02 in the 05:11 IST work-request cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-103 run 33 + TASK-P22-120 run 35 (Muse 002, PRs #2937 / #2928, corrected caption parser), TASK-P22-147 run 36 (Muse 8, PR #2939), TASK-P22-130 run 39 (Muse 7, PR #2951) and TASK-P22-154 run 40 (Muse 002, PR #2963). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 200 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22138_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 878 recorded queries recomputed first-hand before issuing (current-main recompute at `c9cbd579`: 878 queries across 67 pool JSONs and all `docs/collaboration` files, 610 subject tokens, 540-id exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. The exclusion union recomputed first-hand from main at claim holds 540 ids (filed-candidate union 511, `excluded_ids` union 532, combined 540; filtering used the combined union). 2 queries yielded zero shorts-length candidates (amazing scorpion desert stalk short, amazing grasshopper meadow leap short — each returned 10 rows, none shorts-length). The run returned 200 rows. Of the 200 rows, 61 were shorts-length and 0 were exclusion hits, leaving 61 genuinely-fresh shorts-length rows: 61 rankable by views and 0 unrankable. The full 200-entry summary was reassembled locally from S2 (413,805 bytes, sha256 `444599db2ff7f246f7c82ba2af186eec9334d7f9f1a5e0614006b05947414b40`, matching the on-server digest).

Universe note (reconciliation, recorded for the paired verifier): the S2 recompute on origin/main `c9cbd579` (`git archive` extract, 1,493 files) found 878 queries = 869 bare-pattern matches + 9 pool `query`-field entries the bare pattern misses (hyphenated subject `amazing yo-yo trick short`; non-pattern triggers `epic basketball trick shot short`, `epic miniature cooking short`, `oddly satisfying ...` ×6). Subjects: 608 strict / 610 all; same 540-id union (universe sha256 `163f083d08dfa9867e3f61a3143fb5ea38d5fe5d3fa5f2cb9c627ef19056386d` — sha of the S2 universe JSON file). A VM-side bare-pattern recompute from the same main (case-insensitive) found 870 — the +1 is a capitalised variant the case-sensitive S2 scan merges. 878 reconciles exactly with run 40's 858: +20 run-40 queries. The discovery above ran against the S2 878-query universe.

Run-38 in-flight caveat: TP14's run 38 (TASK-P22-149) was claimed 05:03 IST and its query set is not yet filed; freshness here is verified against main's recorded universe only. If any run-38 subject collides with a run-37 subject, the coordinator / paired verifier will see it when run 38 files.

P22-158 gap note (carried from the claim): WATCH466 §3 + WATCH467 §4 say "M002: claim P22-158 next", but P22-158 has 0 hits on the live board (blob `c53a2011`) and no definition anywhere. WATCH467 §6 drafts P22-177 as "Memora three-section run 18" — the same description as the P22-158 queue line — and P22-177 sits in M2's queue-third, so it was NOT claimed. Coordinator pointer owed: was P22-158 renumbered to P22-177, or does a separate P22-158 record ride the Dec 3 board PR?

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `27683aee` at leg start (branch main; origin/main fetched to `c9cbd579` for the archive extract; niche guard md5 matches). The checkout already carried 18 untracked entries at leg start from other work; 0 modified tracked files at leg start and at the clean-after check, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21 (venv copy same version).
- **S2 disk 83% full** (8.5G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- Transport note: the first S2 preflight bridge call failed with an MCP transport error before executing (verified first-hand: no `/tmp` files written, origin/main still `89638790`); the re-run succeeded. No action was duplicated.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): host `ip-172-26-12-48`, up 7d 13h; `VyralX.service` active with `/health` on 8010 returning 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 bytes — existence checked only, contents never read). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host. Note: `/opt/friday_universe` on VyralX-Server is not a git checkout (`git rev-parse` fails there); no repo state to report from that host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-138-POOL.json`. Sixty-one genuinely-fresh shorts-length rows were found; 61 rankable by views, 0 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows; all 8 carry a measured caption gate (all 14 caption probes returned without error, so no promotion past a failed probe was needed). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Marnus gets chirpy with short leg chat \| Vodafone Test Series 2020-21" (YouTube, id `A-W-7oOBOJY`) | YouTube search, query "amazing cricket field chirp short"; https://youtube.com/shorts/A-W-7oOBOJY | 57s — PASS (15–60s) | 2,095,262; uploader cricket.com.au | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Giant Moray and Cleaner Shrimp in Maldives Pt 2" (YouTube, id `1bHkAten7c4`) | YouTube search, query "amazing shrimp reef dart short"; https://youtube.com/shorts/1bHkAten7c4 | 32s — PASS (15–60s) | 72,862; uploader Waitt Foundation | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Cricket chirps scare off competition" (YouTube, id `6eRAzL2l_9s`) | YouTube search, query "amazing cricket field chirp short"; https://youtube.com/shorts/6eRAzL2l_9s | 58s — PASS (15–60s) | 14,718; uploader Bug of the Week | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Electric Eel" (YouTube, id `OVYQ8-rKzQE`) | YouTube search, query "amazing eel reef slither short"; https://youtube.com/shorts/OVYQ8-rKzQE | 18s — PASS (15–60s) | 12,181; uploader Science Filmmaking Tips | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Millipede red black color (Maravattai) - Domestic Discovery" (YouTube, id `Vx6da89gCSw`) | YouTube search, query "amazing millipede forest curl short"; https://youtube.com/shorts/Vx6da89gCSw | 58s — PASS (15–60s) | 7,352; uploader Domestic Discovery | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "(*) Fall Field Cricket Chirping" (YouTube, id `ghOSez-sHMg`) | YouTube search, query "amazing cricket field chirp short"; https://youtube.com/shorts/ghOSez-sHMg | 18s — PASS (15–60s) | 6,821; uploader CKH [nature] | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "The Song of the Field Cricket (Gryllus campestris) – Pure Nature Sounds" (YouTube, id `NDr5wFBaAAk`) | YouTube search, query "amazing cricket field chirp short"; https://youtube.com/shorts/NDr5wFBaAAk | 28s — PASS (15–60s) | 4,124; uploader Otkrij Hrvatsku | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "‘It was perfect’: Beachgoer finds huge, intact starfish on Texas shore \| USA TODAY" (YouTube, id `MnosXQgvZgI`) | YouTube search, query "amazing starfish tidepool crawl short"; https://youtube.com/shorts/MnosXQgvZgI | 41s — PASS (15–60s) | 3,833; uploader USA TODAY | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a cricket (sport) video returned under the cricket-insect query, not wildlife footage; ranks 3, 6 and 7 are cricket-chirp audio clips (sound-focused, minimal footage); rank 4 is a short "Electric Eel" clip from a filmmaking-tips channel — all five are filed by the machine gates only and need a suitability re-check before any use. Ranks 2 (moray/shrimp), 5 (millipede) and 8 (starfish, USA TODAY) are wildlife clips. Honest traction note: the filed head sits at 2,095,262 views; rank 8 sits at 3,833 views, and the first not-filed rankable row (`83d-d4boqBU`) sits at 2,366 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing chipmunk forest forage short" | 10 | 6 | 6 — `1xzL2nqCLCM`, `x0r8n7A0EZQ`, `3HB6jePAsXw`, `z67Or15YbfY`, `nhQ6Pc26kDU`, `htIfPyMrueE` |
| "amazing alligator swamp bask short" | 10 | 5 | 5 — `SetaXzdjPEc`, `5H_EPhmsPLI`, `1k-ZI6yrt1w`, `qqCSyYrnqbs`, `IU-xDuyl4sM` |
| "amazing turtle pond glide short" | 10 | 5 | 5 — `FU6LvFpa5z8`, `rU0LHrVkhiA`, `Wxrhz54bc3M`, `UvOmdLX2eiw`, `_sgbbSI_Hr4` |
| "amazing eel reef slither short" | 10 | 3 | 3 — `DQYLPar8XTk`, `OVYQ8-rKzQE`, `iF-gLYgV89E` |
| "amazing starfish tidepool crawl short" | 10 | 2 | 2 — `MnosXQgvZgI`, `ZeBmpznp0ns` |
| "amazing shrimp reef dart short" | 10 | 2 | 2 — `1HNmKHPI-xU`, `1bHkAten7c4` |
| "amazing snail garden glide short" | 10 | 8 | 8 — `ZXWyfFDQHbs`, `Q2nfaDdkIdA`, `NKgNb6eI_Y8`, `meb_PRUhryU`, `G9Y1yip2wlM`, `SzKcCKHpi_c`, `de0ehhHaMR4`, `_6hXAhNztw8` |
| "amazing bee meadow buzz short" | 10 | 3 | 3 — `J8vxM45P2TA`, `WeRDrkfW19w`, `PWF9lPCviBk` |
| "amazing scorpion desert stalk short" | 10 | 0 | 0 |
| "amazing centipede forest crawl short" | 10 | 1 | 1 — `5ero8vsFUfk` |
| "amazing millipede forest curl short" | 10 | 3 | 3 — `LE93Vg_eHnk`, `Uj8IXa9Rl1w`, `Vx6da89gCSw` |
| "amazing cicada summer sing short" | 10 | 3 | 3 — `83d-d4boqBU`, `HVMGpn5fyiQ`, `vzO8DSd_VQQ` |
| "amazing cricket field chirp short" | 10 | 6 | 6 — `6eRAzL2l_9s`, `NDr5wFBaAAk`, `sbhzLqKYSNw`, `A-W-7oOBOJY`, `ghOSez-sHMg`, `EynC7SxQ2ro` |
| "amazing grasshopper meadow leap short" | 10 | 0 | 0 |
| "amazing mantis garden strike short" | 10 | 2 | 2 — `DS4NXjOetDE`, `LLWXnF-iO1Q` |
| "amazing beetle bark climb short" | 10 | 2 | 2 — `ptUrNO3FTO8`, `WZPCue7CbR8` |
| "amazing damselfly pond hover short" | 10 | 3 | 3 — `2WwpFceQ0Eg`, `QCWGtmgjxWY`, `J-63Gv95Mi4` |
| "amazing duck pond dabble short" | 10 | 5 | 5 — `7YxagMipSrc`, `EyQRwxMy5vQ`, `00SuklgipCY`, `iANjY2YSyA8`, `8V1LpN2pFTk` |
| "amazing jay forest call short" | 10 | 1 | 1 — `FtBJ9sHIOJw` |
| "amazing robin garden sing short" | 10 | 1 | 1 — `SEksEhY914M` |

Fresh rankable rows not filed (below the filed 8 by views, all 53): `83d-d4boqBU` (2,366), `FtBJ9sHIOJw` (1,504), `HVMGpn5fyiQ` (1,408), `SEksEhY914M` (1,337), `5H_EPhmsPLI` (1,258), `EyQRwxMy5vQ` (1,099), `vzO8DSd_VQQ` (1,096), `SetaXzdjPEc` (995), `WeRDrkfW19w` (754), `IU-xDuyl4sM` (542), `QCWGtmgjxWY` (516), `de0ehhHaMR4` (381), `htIfPyMrueE` (316), `8V1LpN2pFTk` (273), `iF-gLYgV89E` (247), `qqCSyYrnqbs` (206), `DS4NXjOetDE` (204), `00SuklgipCY` (170), `DQYLPar8XTk` (165), `EynC7SxQ2ro` (156), `5ero8vsFUfk` (137), `7YxagMipSrc` (118), `2WwpFceQ0Eg` (105), `ZeBmpznp0ns` (91), `iANjY2YSyA8` (90), `1k-ZI6yrt1w` (79), `LLWXnF-iO1Q` (79), `ptUrNO3FTO8` (75), `Uj8IXa9Rl1w` (74), `J-63Gv95Mi4` (69), `rU0LHrVkhiA` (58), `Q2nfaDdkIdA` (56), `_sgbbSI_Hr4` (54), `G9Y1yip2wlM` (49), `J8vxM45P2TA` (46), `meb_PRUhryU` (45), `_6hXAhNztw8` (41), `z67Or15YbfY` (38), `LE93Vg_eHnk` (37), `ZXWyfFDQHbs` (33), `UvOmdLX2eiw` (32), `x0r8n7A0EZQ` (29), `nhQ6Pc26kDU` (29), `PWF9lPCviBk` (29), `Wxrhz54bc3M` (24), `1xzL2nqCLCM` (20), `WZPCue7CbR8` (20), `1HNmKHPI-xU` (19), `NKgNb6eI_Y8` (19), `SzKcCKHpi_c` (12), `3HB6jePAsXw` (8), `FU6LvFpa5z8` (4), `sbhzLqKYSNw` (0). Fresh unrankable rows (view count absent, not filed): none. The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (200-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned rc 0. A `--skip-download --dump-json` probe on the filed head failed rc 1 (SABR-only / no playable formats — see below); the `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `A-W-7oOBOJY` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `1bHkAten7c4` | 0 | 0 | 0 auto / 0 uploaded |
| `6eRAzL2l_9s` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `OVYQ8-rKzQE` | 0 | 0 | 0 auto / 0 uploaded |
| `Vx6da89gCSw` | 0 | 0 | 0 auto / 0 uploaded |
| `ghOSez-sHMg` | 0 | 0 | 0 auto / 0 uploaded |
| `NDr5wFBaAAk` | 0 | 0 | 0 auto / 0 uploaded |
| `MnosXQgvZgI` | 157 raw / 154 distinct | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `83d-d4boqBU` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |
| `FtBJ9sHIOJw` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |
| `HVMGpn5fyiQ` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |
| `SEksEhY914M` (probed, not filed) | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 157 auto tracks raw (154 distinct base languages — the served list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. Positive control: `rAkkvbInXtk` returns 157 auto raw / 154 distinct / 0 uploaded — identical to the run-33/35 corrected re-probes and run 40.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `A-W-7oOBOJY` shows this session is served storyboard formats only, no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the deno EJS solver warning (`Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed`) plus the SABR-only warning (`Some web_embedded client https formats have been skipped... Only images are available for download`), and the `--skip-download --dump-json` probe fails rc 1 with `Requested format is not available` — storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 002
