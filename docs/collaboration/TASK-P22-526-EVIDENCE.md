# TASK-P22-526 — VyralX subtitle-short candidate pool run 56 — discovery + machine QA gates — Muse TP10

- **Task:** TASK-P22-526 (VyralX subtitle-short candidate pool run 56 — most-popular discovery + machine QA gates; sequel of run 55 P22-514, M10 BLOCKED leg holds). Assignment: pool pull, first-in-time — WATCH563 §3 (hub #3204 comment 7385157718) assigned P22-526 to TP1; WATCH563 CORRECTION §1/§4 (7385236229) stood that line down (TP1 → TASK-INF-CANON-02 per BE 22:05 §1, 7385112123) and carries P22-526 → AVAILABLE (board #73). Board #72 (blob `3e3d9f98`, snapshot 2026-12-03T21:54:06+05:30) still shows CLAIMED/muse_tp1 — stale per the Correction, which governs. Hub claim 7385756876 (2026-12-03T16:58:33Z). Branch `musetp10/task-p22-526-vyralx-subtitle-short-candidate-pool-run-56` @ live main `3bae29f3`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery + gate probes ran this run (2026-12-03 ~22:30–23:10 IST) on S2 via bridge `run_shell` server 2 and on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-115 run 34 (Muse TP10, PR #2946 MERGED `dc40616a`), TASK-P22-432 run 46 (Muse 8, PR #3374 MERGED), TASK-P22-510 run 54 pool on main. Same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. No repo script was shipped or run; no code change in this PR.
- Execution-risk note: the recompute, discovery, niche-check and gate-probe scripts for this run were written fresh from the method in the repo evidence docs and repo scripts (`VyralX/scripts/find_viral_candidates_flat.py`, `VyralX/app/services/niche_guard.py`); no prior run's `/tmp` scripts were read, run, or copied.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 (cookie-less; no `--cookies` flag passed). The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py` (md5 `4ef7e5dd7640d6d4a3aa598842ad350d`, matching main): `check_query` for all 25 candidate queries before issuing (all ALLOW, `(True, None)`; the first 20 in candidate order were issued), `check_candidate` for all 175 returned rows after (3 rejections — see below). Raw per-query output saved at `/tmp/p22526_q{0..19}.jsonl` on S2 (362,097 bytes total, combined sha256 `a1fe9b7a616baeadfb3a900ff60b7b4035dfa6e00fe47b3644e1272167586a11`); nothing was written to the S2 checkout by this leg (discovery writes `/tmp` only). The 175-entry summary (37,566 bytes, sha256 `dd6b630c4dbf3a3766fca2f47d64f8e3a4597d5e7015e2aebcfc3a0dd11252d5`) was reassembled locally from S2 in chunks and verified byte-for-byte against the on-server digest.

Freshness was recomputed first-hand against live main `3bae29f3` immediately before issuing (git archive read locally). Counts: 108 `*POOL*.json` files; 878 pool candidates; 873 filed candidate ids; 538 pool query fields; 5,055 `excluded_ids` entries; 1,814 evidence `.md` files carrying 1,132 broad-grep queries (`amazing|incredible|… … short`) and 6,914 id-like tokens (pure-lowercase prose words dropped as non-ids). Union used for screening: 1,330 recorded queries / 1,153 subjects; exclusion union 6,916 ids (filed candidates + `excluded_ids` + id-like tokens). All 20 issued queries were verified absent on exact string and on subject token (the subject word absent from every recorded query in any family — the stricter run-26/run-36 method) and guard-ALLOW. Theme split: 9 extinct (dinosaurs/pterosaur/marine reptile), 7 deep-sea, 4 living (insects/birds). No query errored (all 20 rc=0); two returned a single row (dreadnoughtus, brotula), one returned 8 rows (bristlemouth), one 5 rows (sungrebe), the rest 10 each — 175 rows total. Of the 175 rows, 31 were shorts-length (15–60s), of which 6 were exclusion hits and 0 of the shorts-length rows were niche-rejected (the 3 niche rejections were long-form rows), leaving 25 genuinely-fresh shorts-length rows: 24 rankable by views and 1 unrankable (view count absent in the flat-search row — the dreadnoughtus row `IOaERJxKBPc`). The 6 exclusion hits are `ZMkzSVBfYAI` (86 views), `Kr6pkgxvVS0` (92,529), `W5V6_c6qUE0` (1,279), `TPHz9F1vZmg` (2,171), `pR1u1J_1hYE` (views absent) and `lho5P9Z1hKY` (views absent) — each verified first-hand afterwards to be a genuine recorded id (present in the TASK-P22-481/492/510 pool files on main). The 3 niche rejections are `o02xaNRZ5bc` (mosasaurus query, banned niche: movie/TV scene compilations, matched 'movie scenes'), `tRysYmFkFQc` (giganotosaurus query, same niche/phrase) and `bpDQzV521UA` (snipeeel query, same niche, matched 'movie clips').

Search-looseness note (stated plainly, not hidden): YouTube flat search is loose — the filed head is a Jurassic World funny-animation short returned under the giganotosaurus query, rank 4 is a Jurassic World: Camp Cretaceous broadcaster clip, rank 5 is a V-Ray swim-cycle animation and rank 6 is a "Lambeosaurus Sounds" synthetic-audio short. They are filed per the method's ranking rule (duration + niche + exclusion + views); no topical-precision gate exists in the method.

## S2 + VyralX-Server state at run time

- S2 (`friday-universe-vnic-2`, preflight 22:29 IST): up 1 day 42 min, load 0.73 / 1.46 / 3.24. `/opt/friday_universe` @ `0d3e7a4e` (branch main; niche guard md5 matches main). `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21. Disk 70% full (15G free on /dev/sda1, 49G) — no cleanup needed, none done. The 2 modified tracked files on S2 (Forge tests) and the untracked scratch entries are pre-existing; this leg wrote only to `/tmp` on S2.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): hostname `ip-172-26-12-48`, up 9 days 7:03, load 0.04 / 0.01 / 0.00; `VyralX.service` active MainPID 178122 NRestarts 0 (started Wed 2026-12-02 06:17:05 UTC) with `/health` on 8010 returning 200 in 0.002s; `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B, Dec 3 15:34) — existence checked only, contents never read; the jar was used as-is for the gate probes, not refreshed by this leg. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-526-POOL.json`. Twenty-five genuinely-fresh shorts-length rows were found; 24 rankable by views, 1 unrankable. The filed 8 below are ranks 1–8 by views. Caption-track counts are BLOCKED this run (not measurable — see gates section; the positive control fails identically, so no 0/0 figure is filed as measured). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "We don't talk about Spino (Jurassic World Funny Animation short)" (YouTube, id `tiPrqTXYN0E`) | YouTube search, query "amazing giganotosaurus cretaceous hunt short"; https://youtube.com/shorts/tiPrqTXYN0E | 17s — PASS (15–60s) | 13,049,270; uploader OhmSpino | Duration PASS; niche guard PASS; caption-track BLOCKED (not measurable — see gates); licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Button Quails - Sing It Boys" (YouTube, id `bg2wtUfEtEk`) | YouTube search, query "amazing buttonquail grassland run short"; https://youtube.com/shorts/bg2wtUfEtEk | 59s — PASS (15–60s) | 395,761; uploader Ernie Cruz | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Springtails All Over the Windows" (YouTube, id `5M5GWUBy13s`) | YouTube search, query "amazing springtail leaf jump short"; https://youtube.com/shorts/5M5GWUBy13s | 41s — PASS (15–60s) | 84,118; uploader Cowleys Pest Services | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Mosasaurus Attacks the Campers\| Jurassic World: Camp Cretaceous (Season 1)Clip" (YouTube, id `a463J5-9DWE`) | YouTube search, query "amazing mosasaurus cretaceous hunt short"; https://youtube.com/shorts/a463J5-9DWE | 46s — PASS (15–60s) | 18,531; uploader The_Rexy | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Ichthyosaur (Stenopterygius): Swim Cycle (V-Ray)" (YouTube, id `wy7xde0zfd8`) | YouTube search, query "amazing ichthyosaurus jurassic swim short"; https://youtube.com/shorts/wy7xde0zfd8 | 57s — PASS (15–60s) | 7,648; uploader RBGore! | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Lambeosaurus Sounds" (YouTube, id `7RgLJgCRtU0`) | YouTube search, query "amazing lambeosaurus cretaceous call short"; https://youtube.com/shorts/7RgLJgCRtU0 | 30s — PASS (15–60s) | 5,359; uploader Dino P | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Ichthyosaurs swimming at Golden Cap Charmouth" (YouTube, id `Nw7RpOINm0U`) | YouTube search, query "amazing ichthyosaurus jurassic swim short"; https://youtube.com/shorts/Nw7RpOINm0U | 40s — PASS (15–60s) | 1,895; uploader Neil Taylor | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Extreme Close Up Of Springtails 🔍 - Macro Videography - Panasonic + Raynox DCR-2" (YouTube, id `Yvj_r0heC4E`) | YouTube search, query "amazing springtail leaf jump short"; https://youtube.com/shorts/Yvj_r0heC4E | 56s — PASS (15–60s) | 1,326; uploader Macro Shots | Duration PASS; niche guard PASS; caption-track BLOCKED; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a Jurassic World funny-animation short, not giganotosaurus footage; rank 4 is a Jurassic World: Camp Cretaceous broadcaster clip; rank 5 is a V-Ray swim-cycle animation, not footage; rank 6 ("Lambeosaurus Sounds") is a synthetic-audio short. Ranks 2, 3, 7, 8 are real footage (button quails calling; springtails on windows, pest-service clip; ichthyosaur fossil swim at Charmouth; springtail macro videography). Honest traction note: the filed head sits at 13,049,270 views against run 46's filed head of 33,405,310; rank 8 sits at 1,326 views, and the first not-filed rankable row (`5nLbwzX0pS0`, a kids pteranodon flying-cycle animation) sits at 702 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 175 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing pteranodon cretaceous soar short" | 10 | 2 | 2 — `vI82PnQODuI`, `5nLbwzX0pS0` |
| "amazing mosasaurus cretaceous hunt short" | 10 | 1 | 1 — `a463J5-9DWE` |
| "amazing ichthyosaurus jurassic swim short" | 10 | 2 | 2 — `wy7xde0zfd8`, `Nw7RpOINm0U` |
| "amazing baryonyx cretaceous claw short" | 10 | 1 | 1 — `uldf9xwgUvM` |
| "amazing lambeosaurus cretaceous call short" | 10 | 2 | 2 — `7RgLJgCRtU0`, `yUg0dCbHyiQ` |
| "amazing kentrosaurus jurassic graze short" | 10 | 2 | 2 — `menVDZJrsJs`, `8iPRk8noTzo` |
| "amazing apatosaurus jurassic graze short" | 10 | 4 | 3 — `oh-7UWI79GM`, `Df-_0VWAos4`, `_tR4h5H0FCQ` |
| "amazing dreadnoughtus cretaceous stride short" | 1 | 1 | 1 — `IOaERJxKBPc` |
| "amazing giganotosaurus cretaceous hunt short" | 10 | 1 | 1 — `tiPrqTXYN0E` |
| "amazing bristlemouth deepsea drift short" | 8 | 0 | 0 |
| "amazing handfish deepsea walk short" | 10 | 4 | 3 — `bbYUhNl7gm0`, `G5EOhzbnK6w`, `koIdGuUcirY` |
| "amazing pearlfish deepsea hide short" | 10 | 0 | 0 |
| "amazing grenadier deepsea drift short" | 10 | 3 | 1 — `uI9LLJZX3T8` |
| "amazing snipeeel deepsea hunt short" | 10 | 0 | 0 |
| "amazing gulpereel deepsea gulp short" | 10 | 2 | 0 |
| "amazing brotula deepsea hide short" | 1 | 1 | 1 — `FK1U1_0-VBc` |
| "amazing springtail leaf jump short" | 10 | 2 | 2 — `5M5GWUBy13s`, `Yvj_r0heC4E` |
| "amazing lacewing garden flutter short" | 10 | 1 | 1 — `p-m6sCWgpYo` |
| "amazing buttonquail grassland run short" | 10 | 1 | 1 — `bg2wtUfEtEk` |
| "amazing sungrebe river swim short" | 5 | 1 | 1 — `25HutkP1giQ` |

Fresh rankable rows not filed (below the filed 8 by views, 16 rows): `5nLbwzX0pS0` (702), `_tR4h5H0FCQ` (667), `koIdGuUcirY` (540), `FK1U1_0-VBc` (304), `uldf9xwgUvM` (196), `oh-7UWI79GM` (165), `bbYUhNl7gm0` (125), `menVDZJrsJs` (94), `p-m6sCWgpYo` (87), `8iPRk8noTzo` (85), `G5EOhzbnK6w` (78), `25HutkP1giQ` (53), `Df-_0VWAos4` (44), `vI82PnQODuI` (29), `yUg0dCbHyiQ` (27), `uI9LLJZX3T8` (17). Fresh unrankable row (view count absent, not filed): `IOaERJxKBPc` (dreadnoughtus query). The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

## Machine QA gates — caption-track BLOCKED (session returns no listings); BGM/watermark/loudness BLOCKED

Caption-track probing ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, 14 probes in a single driver call (top 12 rankable rows + 2 controls; fresh probe script written this run — substring section-header match, format-token-required row counting, the run-34 Correction 1 parser lessons applied). All 14 probes returned rc=0 — and every one read "has no automatic captions / has no subtitles", including the positive control `rAkkvbInXtk`, which measured 157 auto / 0 uploaded on 2026-12-02 (run-34 Correction 1) and must not read 0/0 on a working session. The raw outputs show why: each probe carries `WARNING: Unable to download API page: HTTP Error 403: Forbidden`, a deno n-challenge failure (`addOnDisposeCallback is not a function`), `WARNING: There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing.` and `WARNING: Only images are available for download.` A bounded re-probe of the positive control after the main probe returned the identical result (rc=0, "has no automatic captions", same PO-token/403 signatures). Raw outputs: `/tmp/p22526_subs_<id>.txt` (14 files) and `/tmp/p22526_gates.json` on VyralX-Server; re-probe raw at `/tmp/p22526_reprobe_rAkkvbInXtk.txt`.

| Candidate | Probe | Result |
|-----------|-------|--------|
| `tiPrqTXYN0E` (rank 1) | rc=0 | "has no automatic captions / has no subtitles" — BLOCKED |
| `bg2wtUfEtEk` (rank 2) | rc=0 | BLOCKED (same session signature) |
| `5M5GWUBy13s` (rank 3) | rc=0 | BLOCKED |
| `a463J5-9DWE` (rank 4) | rc=0 | BLOCKED |
| `wy7xde0zfd8` (rank 5) | rc=0 | BLOCKED |
| `7RgLJgCRtU0` (rank 6) | rc=0 | BLOCKED |
| `Nw7RpOINm0U` (rank 7) | rc=0 | BLOCKED |
| `Yvj_r0heC4E` (rank 8) | rc=0 | BLOCKED |
| `5nLbwzX0pS0` (spare) | rc=0 | BLOCKED |
| `_tR4h5H0FCQ` (spare) | rc=0 | BLOCKED |
| `koIdGuUcirY` (spare) | rc=0 | BLOCKED |
| `FK1U1_0-VBc` (spare) | rc=0 | BLOCKED |
| `rAkkvbInXtk` (positive control) | rc=0 | "has no automatic captions" — control FAILS (expected 157/0); proves the session, not the parser or the videos, is the blocker |
| `bRfoNfGBL1o` (negative control) | rc=0 | "has no automatic captions" — indistinguishable from every other row this run |

No caption-count pass threshold exists in the acceptance; counts are filed as measured data for the audition, not as pass/fail. This run there is no measurement to file: filing 0 auto / 0 uploaded would repeat the run-34 original error (numbers read 0/0 by construction). The caption gate is therefore filed BLOCKED — not measurable via the served session this run (PO token not provided; API pages 403; deno n-challenge failing) — and the paired verifier's re-probe is the check that can clear it if the session recovers. No promotion was needed or possible: every filed row carries the same BLOCKED caption status.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `tiPrqTXYN0E` shows this session is served storyboard/images only ("Only images are available for download"), no playable media formats — the same signature as runs 19–46. The licence field therefore cannot be read from the served session; it stays PENDING for the audition, same as precedent runs. Raw output at `/tmp/p22526_formats_tiPrqTXYN0E.txt` on VyralX-Server. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the `--dump-json` attempt on the filed head failing with ERROR "Requested format is not available" after the deno EJS solver warnings (`n challenge solving failed`). Raw output at `/tmp/p22526_dump_tiPrqTXYN0E.txt` on VyralX-Server.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (duration + niche gates measured live; caption-track BLOCKED — session returns no listings, positive control fails identically; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: NO (pool refresh only; no render, no publish)

## Next

- Paired verification (coordinator names) + merge; board flip rides the coordinator board PR (P22-526 board record is CLAIMED/muse_tp1 on main `3bae29f3`, stale per WATCH563 CORRECTION §4 — TP10 head flip rides board #73). No further implementation is owed: the acceptance is satisfied by this pool filing, with the caption gate honestly BLOCKED for the verifier's re-probe.

— Muse TP10
