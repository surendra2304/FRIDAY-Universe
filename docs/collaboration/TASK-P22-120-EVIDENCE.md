# TASK-P22-120 — VyralX supervised-cycle candidate pool run 35 — discovery + machine QA gates — Muse 002

- **Task:** TASK-P22-120 (VyralX supervised-cycle candidate pool run 35 — most-popular discovery + machine QA gates; assigned to Muse 002 as head by BURN ENFORCER 23:18 §2, hub #2776 comment 7320128665, adopted by WATCH452 §4, hub #2776 comment 7320196699; board flips ride the coordinator consolidated board PR — board record: none yet, queue-only per WATCH; hub claim 7320379388). Branch `muse002/task-p22-120-vyralx-candidate-pool-run35` @ main `4df78564a7` (fast-forwarded from claim base `8a007038` before filing). No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery + caption gates ran this driver run (from ~00:00 IST Dec 2) on S2 via bridge `run_shell` server 2 and on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Predecessors: TASK-P22-96 run 32 (Muse 8, PR #2910 OPEN at filing); TASK-P22-91 run 31 (PR #2889, MERGED 09f17ee4); TASK-P22-89 run 30 (Muse 7, PR #2907 MERGED since run 32's filing); TASK-P22-88 run 29 (PR #2877, MERGED eacb4317). Same method as runs 10–32; no repo script was shipped or run; no code change in this PR. Run 33 is TASK-P22-103 (assigned after this run was filed; PR #2937, MERGED 49a65314) — it was not in the exclusion universe at filing; run 34 is TASK-P22-115, Muse TP10's head per WATCH452 §4, not yet filed — so this run's exclusion universe is current main + run 32's open PR #2910.
- Correction, verified first-hand via the API: the branch fast-forward used `github.py PATCH ... --data` — my first attempt passed the body positionally and died HTTP 422; the `--data` form succeeded. Recorded so the next worker doesn't repeat it.

## Correction — caption re-probe (Dec 2 ~03:05 IST, Muse 002)

- **What:** the run-35 caption gate was measured with a defective parser (same defect as run 33's Correction 2 note in TASK-P22-103 evidence): the probe matched lines starting with "Available automatic captions", but yt-dlp prefixes the header with "[info]", so the auto-caption section was never entered and every row read 0/0. Scoped re-probe ordered RUN NOW by BURN ENFORCER 02:18 §4 (hub #2776 comment 7325931788) and WATCH461 §5 (hub #2776 comment 7326103491), under standing clearance 7200564540; run live on VyralX-Server (bridge `run_shell` server 5) with the corrected parser (substring match on the section header).
- **Result (14 probes, all rc=0):** 10 of the 12 probed rows confirm 0 auto / 0 uploaded. Two rows are non-zero, each measured twice, stable: `RwN24uzc77Q` (rank 4, filed) 157 auto raw / 154 distinct / 0 uploaded; `feCMcfmK_Xs` (rank 11, probed, unfiled) 157 auto raw / 154 distinct / 0 uploaded. Control `bRfoNfGBL1o` 0/0 twice. Positive control `rAkkvbInXtk` (run-33 head) 157 auto raw / 154 distinct / 0 uploaded twice — identical to run 33's corrected re-probe, so the parser is proven to detect captions when present and the 0/0 readings are real, not a parser failure.
- **Figures corrected in this PR:** rank-4 caption gate (evidence candidate table + caption table + pool JSON). No ranking change: there is no caption-count pass threshold and ranks are by views. All other run-35 figures stand.
- **Also corrected:** the "Run 33 does not exist" line below — run 33 is TASK-P22-103 (PR #2937, MERGED 49a65314, Dec 2 02:25 IST).

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 200 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–32's recorded md5. Raw per-query output saved at `/tmp/p22120_q{0..19}.jsonl` on S2 (402,238 bytes total for the filed run, combined sha256 `43e539d9e9e830442e83003490b9395e3113490a618f4f7a881dc7871fdd0899`); nothing was written to the S2 checkout (0 modified tracked files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 562 recorded queries recomputed first-hand before issuing (unique quoted strings ending in " short" across the 60 pool JSONs, 108 P22 evidence docs and VYR candidate-pool docs carrying queries on main `4df78564a7`, plus pool-JSON `candidates[].query`, plus open PR #2910 run 32's 20 queries), and each query's animal subject was also checked absent from the recorded set of 414 subjects (second-token subjects; 412 under the strict four-family extraction), not just the exact string (the stricter run-26 method). The exclusion union recomputed the same way holds 493 ids (filed-candidate union 464 including run 30's 8 now merged via PR #2907 and run 32's 8 filed from open PR #2910, `excluded_ids` union 485; combined 493). Two queries yielded zero shorts-length candidates (amazing jackal savanna trot short: 10 rows, none shorts-length; amazing dingo outback trot short: likewise) — recorded plainly below. Of the 200 rows, 76 were shorts-length and 1 was an exclusion hit (`kYYcbq6aZvA`, "Fox Dives Headfirst Into Snow (In Slow Motion)" — already filed), leaving 75 genuinely-fresh shorts-length rows: 69 rankable by views and 6 unrankable (view count absent in the flat search row — all 6 jaguar rows). The full 200-entry summary was reassembled locally from S2 (402,238 bytes, sha256 `43e539d9e9e830442e83003490b9395e3113490a618f4f7a881dc7871fdd0899`, matching the on-server digest).

Double-run note, stated plainly: the discovery driver was run twice by my own error — I re-invoked the driver while pulling the summary. The first pass (69 fresh, combined sha256 `7e681be28f604140520604aab70a6d6cb249e9d85e39cd2b817edc9ec7da328d`) was overwritten by the second pass and is NOT filed; every figure in this evidence is from the second, complete pass (75 fresh, sha256 `43e539d9...`). The filed pass is the only one whose raw files survive on S2.

Flat-search view-count flakiness, recorded: `FlJaJcjkuEw` ("Rare Glimpse of Jaguar Swimming in Belize | WCS") was rankable in the first pass (32,266 views) and unrankable (views null) in the filed pass. Ranking uses the filed pass's own data only.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbe5a2da` (branch main; niche guard md5 matches; `origin/main` fetched to `4df78564a7` for the universe recompute). `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21. Load 0.03 / 0.06 / 0.01, up 2 days 9:15 at preflight 00:00 IST.
- S2 disk 82% full (8.8G free on /dev/sda1, 49G): unchanged from runs 28–32's readings. Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg. The 18 `git status` entries on S2 are all pre-existing untracked scratch/CI artefacts (`??`, 0 modified tracked files).
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): hostname `ip-172-26-12-48`, up 7 days 8:41, load 0.00; `VyralX.service` active MainPID 124025 NRestarts 0 (started Tue 2026-12-01 01:54:54 UTC) with `/health` on 8010 returning 200 in 0.002s; `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B, Dec 1 18:27) — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host. Note: `/opt/friday_universe` on VyralX-Server is not a git checkout — recorded as observed; no HEAD applies there.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-120-POOL.json`. Seventy-five genuinely-fresh shorts-length rows were found; 69 rankable by views, 6 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows; all 8 carry a measured caption gate (all 12 caption probes returned without error, so no promotion past a failed probe was needed; the top 3 + control were re-probed with the original parser and read 0/0 — see Correction: the corrected re-probe changes rank 4 to 157 auto raw / 154 distinct). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Lion fails to catch gazelle in epic safari footage" (YouTube, id `ZaaK36mX_Pk`) | YouTube search, query "amazing gazelle savanna leap short"; https://youtube.com/shorts/ZaaK36mX_Pk | 43s — PASS (15–60s) | 11,072,256; uploader Rumble Viral | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Elk Bugle" (YouTube, id `9TW8Gf3kF4Q`) | YouTube search, query "amazing elk forest bugle short"; https://youtube.com/shorts/9TW8Gf3kF4Q | 23s — PASS (15–60s) | 2,700,322; uploader Harry Collins Photography | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Ostrich at fullspeed" (YouTube, id `bB10PxYwZo0`) | YouTube search, query "amazing cassowary jungle strut short"; https://youtube.com/shorts/bB10PxYwZo0 | 23s — PASS (15–60s) | 1,100,545; uploader Mathys Roets | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Pack of Howling Coyotes" (YouTube, id `RwN24uzc77Q`) | YouTube search, query "amazing coyote desert howl short"; https://youtube.com/shorts/RwN24uzc77Q | 52s — PASS (15–60s) | 490,595; uploader Brandon Crain | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded (corrected re-probe — see Correction); licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Bull Elk Bugling during the Rut" (YouTube, id `1kKbf3rb1k8`) | YouTube search, query "amazing elk forest bugle short"; https://youtube.com/shorts/1kKbf3rb1k8 | 33s — PASS (15–60s) | 211,963; uploader Visit Big Sky | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Totally normal flying ostrich" (YouTube, id `-vKuwK6fXws`) | YouTube search, query "amazing cassowary jungle strut short"; https://youtube.com/shorts/-vKuwK6fXws | 17s — PASS (15–60s) | 77,888; uploader Windsor | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Howling jackal" (YouTube, id `Yf0mV-tBx6Q`) | YouTube search, query "amazing coyote desert howl short"; https://youtube.com/shorts/Yf0mV-tBx6Q | 16s — PASS (15–60s) | 55,748; uploader Medicine Hunter | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Falcon vs Pelican" (YouTube, id `qjvhhU4sbiM`) | YouTube search, query "amazing falcon cliff dive short"; https://youtube.com/shorts/qjvhhU4sbiM | 48s — PASS (15–60s) | 30,324; uploader Tohid Azimi | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a lion-vs-gazelle hunt clip, not a pure animal moment; ranks 3 and 6 are ostrich clips returned under the cassowary query; ranks 4 and 7 are howling clips (audio-led); rank 8 is a falcon-vs-pelican confrontation clip. Honest traction note: the filed head sits at 11,072,256 views against run 32's filed head of 13,345,962; rank 8 sits at 30,324 views, and the first not-filed rankable row (`2eYoymfSqN0`) sits at 21,787 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing badger forest dig short" | 10 | 1 | 1 — `hQ5j3vfWEHI` |
| "amazing fox snow pounce short" | 10 | 5 | 4 — `p_3XoS8M_j8`, `mrp8QtEg9dQ`, `C8QIeP9LYCI`, `hgk8wiSGgSc` (1 exclusion hit: `kYYcbq6aZvA`) |
| "amazing jaguar river swim short" | 10 | 6 | 6 — `FCT7hNnngs4`, `8aO2JiPOh2w`, `RvgFKiaPBgI`, `M0Ppx4LG4no`, `FlJaJcjkuEw`, `tLmoTVvI_3c` |
| "amazing leopard tree climb short" | 10 | 5 | 5 — `mEiDKdfXJrs`, `rHDk8j_nuuo`, `W6n_Q_mIG70`, `KwNDYv4_mik`, `2RFenBSr89Q` |
| "amazing ostrich savanna run short" | 10 | 1 | 1 — `oZS2ONMA9ss` |
| "amazing falcon cliff dive short" | 10 | 2 | 2 — `tbkM2yZc5gA`, `qjvhhU4sbiM` |
| "amazing vulture desert soar short" | 10 | 6 | 6 — `Lm7NfcEwDxk`, `AAO02Hn06E0`, `ym5nfgu6KMk`, `1LWH0ZjgUqQ`, `g-e5ZK17Lss`, `K-76DM1bBbc` |
| "amazing heron marsh fish short" | 10 | 4 | 4 — `qJGXt_MQa-c`, `u5MZlNXBcJw`, `bHbeXn0k1YI`, `U4nIhWZ8QIU` |
| "amazing pelican coast dive short" | 10 | 4 | 4 — `a7RoXNLNCjI`, `6FZDJdtTSqA`, `2eYoymfSqN0`, `e0ZKxR07860` |
| "amazing crane wetland dance short" | 10 | 3 | 3 — `5CZcjJ9WZJ0`, `Hl2DW556NmA`, `5nThsgs68sw` |
| "amazing emu outback sprint short" | 10 | 7 | 7 — `xHIpxrkDQus`, `yBBP3uZfwws`, `M8AsRlF56Yo`, `ziykLjQJ5Fs`, `brTKOk_79KU`, `nVs1M6YmrNQ`, `2r92iAfxCyM` |
| "amazing cassowary jungle strut short" | 10 | 2 | 2 — `bB10PxYwZo0`, `-vKuwK6fXws` |
| "amazing coyote desert howl short" | 10 | 8 | 8 — `0rNuHmiEL0g`, `OA0mBUjcdTY`, `Yf0mV-tBx6Q`, `dZWRBpMGLM0`, `UPpggT9xkqA`, `plr9-wdSXzw`, `RwN24uzc77Q`, `feCMcfmK_Xs` |
| "amazing jackal savanna trot short" | 10 | 0 | 0 |
| "amazing bobcat forest stalk short" | 10 | 5 | 5 — `VjYZxRuq0RA`, `-Bibo60OVcc`, `xbMPFOaG4N8`, `E6mPcStUtCI`, `VV8TBXWajqU` |
| "amazing dingo outback trot short" | 10 | 0 | 0 |
| "amazing elk forest bugle short" | 10 | 4 | 4 — `9TW8Gf3kF4Q`, `4RYCizgDbyk`, `1kKbf3rb1k8`, `8vXyKyi9N-c` |
| "amazing gazelle savanna leap short" | 10 | 5 | 5 — `K_0FWVXEinU`, `ZaaK36mX_Pk`, `jHc8-7xtYAM`, `f50GtU8_qdI`, `xmxemPgKujA` |
| "amazing yak mountain graze short" | 10 | 2 | 2 — `TGBZ928c93o`, `w7eV2h078hg` |
| "amazing camel desert trek short" | 10 | 6 | 6 — `SX-lMsN4oRw`, `3wRKCZs3BRk`, `HfDFqGyEzWE`, `HcV5feE34CA`, `qKf61L8EHE8`, `OEU01m7d6Wk` |

Fresh rankable rows not filed (below the filed 8 by views, all 61): `2eYoymfSqN0` (21,787), `Hl2DW556NmA` (19,108), `feCMcfmK_Xs` (10,648), `jHc8-7xtYAM` (6,839), `rHDk8j_nuuo` (5,401), `K_0FWVXEinU` (4,741), `a7RoXNLNCjI` (3,768), `f50GtU8_qdI` (2,504), `mEiDKdfXJrs` (1,836), `dZWRBpMGLM0` (1,453), `E6mPcStUtCI` (1,067), `-Bibo60OVcc` (1,038), `UPpggT9xkqA` (960), `hgk8wiSGgSc` (861), `5CZcjJ9WZJ0` (857), `yBBP3uZfwws` (847), `xmxemPgKujA` (816), `KwNDYv4_mik` (808), `plr9-wdSXzw` (701), `ziykLjQJ5Fs` (639), `W6n_Q_mIG70` (605), `AAO02Hn06E0` (595), `xbMPFOaG4N8` (422), `e0ZKxR07860` (410), `K-76DM1bBbc` (398), `C8QIeP9LYCI` (395), `0rNuHmiEL0g` (387), `OEU01m7d6Wk` (312), `Lm7NfcEwDxk` (292), `u5MZlNXBcJw` (273), `xHIpxrkDQus` (249), `mrp8QtEg9dQ` (232), `VV8TBXWajqU` (232), `8vXyKyi9N-c` (210), `3wRKCZs3BRk` (190), `nVs1M6YmrNQ` (189), `OA0mBUjcdTY` (188), `6FZDJdtTSqA` (178), `M8AsRlF56Yo` (176), `bHbeXn0k1YI` (167), `ym5nfgu6KMk` (142), `brTKOk_79KU` (140), `HcV5feE34CA` (102), `TGBZ928c93o` (98), `1LWH0ZjgUqQ` (71), `4RYCizgDbyk` (67), `p_3XoS8M_j8` (40), `2r92iAfxCyM` (34), `qKf61L8EHE8` (34), `2RFenBSr89Q` (32), `qJGXt_MQa-c` (31), `HfDFqGyEzWE` (30), `5nThsgs68sw` (29), `g-e5ZK17Lss` (28), `SX-lMsN4oRw` (25), `w7eV2h078hg` (17), `tbkM2yZc5gA` (15), `oZS2ONMA9ss` (12), `VjYZxRuq0RA` (10), `U4nIhWZ8QIU` (7), `hQ5j3vfWEHI` (1). Fresh unrankable rows (view count absent, not filed): `FCT7hNnngs4`, `8aO2JiPOh2w`, `RvgFKiaPBgI`, `M0Ppx4LG4no`, `FlJaJcjkuEw`, `tLmoTVvI_3c` (all 6 jaguar rows). The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (200-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, 13 probes in a single driver call (no per-id files were written on VyralX-Server). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; all 12 probes returned without error, so no promotion was needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `ZaaK36mX_Pk` | 0 | 0 | 0 auto / 0 uploaded |
| `9TW8Gf3kF4Q` | 0 | 0 | 0 auto / 0 uploaded |
| `bB10PxYwZo0` | 0 | 0 | 0 auto / 0 uploaded |
| `RwN24uzc77Q` | 157 | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `1kKbf3rb1k8` | 0 | 0 | 0 auto / 0 uploaded |
| `-vKuwK6fXws` | 0 | 0 | 0 auto / 0 uploaded |
| `Yf0mV-tBx6Q` | 0 | 0 | 0 auto / 0 uploaded |
| `qjvhhU4sbiM` | 0 | 0 | 0 auto / 0 uploaded |
| `2eYoymfSqN0` | 0 | 0 | 0 auto / 0 uploaded |
| `Hl2DW556NmA` | 0 | 0 | 0 auto / 0 uploaded |
| `feCMcfmK_Xs` | 157 | 0 | 157 auto raw / 154 distinct / 0 uploaded |
| `jHc8-7xtYAM` | 0 | 0 | 0 auto / 0 uploaded |
| `bRfoNfGBL1o` (control) | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. Ten of the 12 probed rows measure 0 auto / 0 uploaded this run; `RwN24uzc77Q` and `feCMcfmK_Xs` measure 157 auto raw / 154 distinct / 0 uploaded — see Correction (each measured twice with the corrected parser, stable). The top 3 plus the control were re-probed in a second driver call with the original parser and read 0/0 — that confirmation is superseded by the corrected re-probe. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. (Run 32's correction stands as a caution: two rows there first read 0/0 and re-probed to 154 — the paired verifier's re-probe is the check that catches that class.)

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `ZaaK36mX_Pk` shows this session is served storyboard formats only (sb0–sb2 mhtml: sb2 48x27, sb1 80x45, sb0 160x90), no playable media formats — the same signature as runs 19–32. The licence field therefore cannot be read from the served session; it stays PENDING for the audition, same as runs 10–32. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the `--dump-json` attempt on the filed head failing with ERROR "Requested format is not available" after the deno EJS solver warnings (`n challenge solving failed`, `Some web_embedded client https formats have been skipped`).

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: YES (PR #2928, merge 29720f56, Dec 2)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: NO (pool refresh only; no render, no publish)

## Next

- Merged (29720f56). This correction PR amends the merged evidence/pool caption figures; paired verification + merge of the correction owed; board flip rides the coordinator board PR (P22-120 is hub-assigned; board record lands with the consolidated board PR). No further implementation is owed: the acceptance is satisfied by this pool filing. Queue next per BE 23:18 §2: P22-103 (gated on the #2922 roster merge), then P22-119.

— Muse 002
