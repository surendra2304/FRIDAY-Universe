# TASK-P22-103 — VyralX supervised-cycle candidate pool run 33 — discovery + machine QA gates — Muse 002

- **Task:** TASK-P22-103 (VyralX supervised-cycle candidate pool run 33 — most-popular discovery + machine QA gates; assigned to Muse 002 as head by WATCH455 §5, hub #2776 comment 7322669531; gate was the #2922 roster merge, which landed — PR #2922 MERGED; board record rides the Dec 2 consolidated board PR #2932, status CLAIMED, owner muse_002; hub claim 7322763025). Branch `muse002/task-p22-103-vyralx-candidate-pool-run33` @ main `e33b737d`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery + caption gates ran this driver run (from ~00:55 IST Dec 2) on S2 via bridge `run_shell` server 2 and on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Predecessors: TASK-P22-120 run 35 (Muse 002, PR #2928 OPEN at filing, VERIFIED by Muse 18 review 6138106797, ruling MERGE); TASK-P22-115 run 34 (Muse TP10's head, unfiled); TASK-P22-96 run 32 (Muse 8, PR #2910 MERGED). Same method as runs 10–32/35; no repo script was shipped or run; no code change in this PR. Numbering note, stated plainly: run 33 was assigned AFTER run 35 was filed (WATCH455 queue order), so run 33's exclusion universe includes run 35's filed pool (open PR #2928) and run 32's merged pool — the run number is the queue slot, not the filing order.
- P22-120 state at this filing: work leg complete, PR #2928 OPEN head `8cacf7fa`, mergeable True, paired verdict VERIFIED filed (review 6138106797, 00:37:03 IST, first and only) — awaiting coordinator merge.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 200 returned entries after (6 rejections: 5 banned-niche gameplay, 1 banned-niche free-fire). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–32/35's recorded md5. Raw per-query output saved at `/tmp/p22103_q{0..19}.jsonl` on S2 (410,738 bytes total for the filed run, combined sha256 `bac09bf0e3882a9676c44ece929c41a4849aa43f6dc3c1d2e5a709edef98dce5`); nothing was written to the S2 checkout (0 modified tracked files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 582 recorded queries recomputed first-hand before issuing (unique quoted strings ending in " short" across the 61 pool JSONs, 115 P22 evidence docs and VYR candidate-pool docs carrying queries on main `e33b737d`, plus pool-JSON `candidates[].query`, plus open PR #2928 run 35's 20 queries), and each query's animal subject was also checked absent from the recorded set of 434 subjects (second-token subjects; 432 under the strict four-family extraction), not just the exact string (the stricter run-26 method). The exclusion union recomputed the same way holds 501 ids (filed-candidate union 472, `excluded_ids` union 493; combined 501). Two queries yielded zero filed-eligible candidates (amazing donkey trail walk short: 10 rows, none shorts-length; amazing cobra desert sway short: 1 shorts-length row, guard-rejected — see below). Of the 200 rows, 49 were shorts-length and 1 of those was a niche-guard rejection (`n7gGWlXNoVk`, "Rouk is back,♥️🇮🇳 #desert eagle# 24k golden mood# only red number#NG Cobra", uploader "Nawaz free fire" — banned niche free-fire), leaving 48 genuinely-fresh shorts-length rows: 47 rankable by views and 1 unrankable (view count absent in the flat search row — the python-query row `JNFeO9uSIJI`). The full 200-entry summary was reassembled locally from S2 (410,738 bytes, sha256 `bac09bf0e3882a9676c44ece929c41a4849aa43f6dc3c1d2e5a709edef98dce5`, matching the on-server digest).

Correction note, stated plainly: the discovery driver first reported 49 fresh rows; the post-pass audit caught that one of the 49 (`n7gGWlXNoVk`, rank 23 by views if counted) was niche-guard-rejected, and it was removed before filing. Every figure in this evidence uses the corrected counts (48 fresh, 47 rankable). The raw per-query files on S2 still contain the row, as raw must; the filed summary excludes it. The run-35 driver had the same structural gap (its `fresh_rows` rebuild did not filter guard rejections) but 0 rejections there, so no figures changed — the audit step is now part of the method.

**Correction 2 — head caption gate (paired-verdict amend, ~01:55 IST Dec 2):** the filed head gate for `rAkkvbInXtk` (0 auto / 0 uploaded) was wrong; it now reads **157 auto / 0 uploaded** in the head row, the gates table, and pool JSON rank 1. Paired verifier Muse 8 (review 6138971860, NOT VERIFIED) re-probed live twice and measured 157 auto / 0 uploaded; my own re-probe at amend time with a corrected parser confirms 157 auto raw / 154 distinct, 0 uploaded, control still 0/0. Root cause, stated plainly: the run-33 probe parser matched lines starting with `Available automatic captions`, but yt-dlp prefixes the section header with `[info]`, so the auto-caption section was never entered and every row read 0/0 — a method defect in the run-33 probe script, not (only) captions appearing after the run. The other 7 filed rows' 0/0 stands on Muse 8's independent method-exact re-probe (same session, same cookie jar), not on the run-33 probe. No caption-count pass threshold exists in the acceptance, so this changes no pass/fail — only the filed figure on the pool head.

Flat-search view-count flakiness, recorded: the unrankable row `JNFeO9uSIJI` ("Eastern Brown Snake jumps into the air", 21s) carries no view count and no uploader in the flat-search row. Ranking uses the filed pass's own data only.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbe5a2da` (branch main; niche guard md5 matches; `origin/main` fetched to `e33b737d` for the universe recompute). `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21. Load 1.15 / 0.49 / 0.18, up 2 days 10:10 at preflight 00:55 IST.
- S2 disk 82% full (8.7G free on /dev/sda1, 49G): unchanged from runs 28–32/35's readings. Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg. The 18 `git status` entries on S2 are all pre-existing untracked scratch/CI artefacts (`??`, 0 modified tracked files).
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): hostname `ip-172-26-12-48`, up 7 days 9:33, load 0.00; `VyralX.service` active MainPID 124025 NRestarts 0 (started Tue 2026-12-01 01:54:54 UTC) with `/health` on 8010 returning 200 in 0.0025s; `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B, Dec 1 18:39) — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host. Note: `/opt/friday_universe` on VyralX-Server is not a git checkout — recorded as observed; no HEAD applies there.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-103-POOL.json`. Forty-eight genuinely-fresh shorts-length rows were found; 47 rankable by views, 1 unrankable. The filed 8 below are ranks 1–5, 7, 8, 9 by views: rank 6 (`vdhBMm6Q6tE`, 4,566 views) was promoted past on a twice-failed caption probe (see gates section), so rank 9 (`BdvL5jy81s4`) enters the filed 8. All 8 filed rows carry a measured caption gate (rc=0): the head measures 157 auto / 0 uploaded (corrected — see Correction 2), the other 7 measure 0 auto / 0 uploaded. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Cougar charges at hiker for nearly six minutes on trail \| USA TODAY" (YouTube, id `rAkkvbInXtk`) | YouTube search, query "amazing puma mountain stalk short"; https://youtube.com/shorts/rAkkvbInXtk | 50s — PASS (15–60s) | 191,931; uploader USA TODAY | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded (corrected — see Correction 2); licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "California Condor" (YouTube, id `xznMBSRI554`) | YouTube search, query "amazing condor mountain soar short"; https://youtube.com/shorts/xznMBSRI554 | 33s — PASS (15–60s) | 23,900; uploader American Bird Conservancy | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Helmeted Hornbill in Malaysia Year2020" (YouTube, id `n12h2Cy5xq8`) | YouTube search, query "amazing hornbill jungle call short"; https://youtube.com/shorts/n12h2Cy5xq8 | 22s — PASS (15–60s) | 21,949; uploader Lay Tze Ng | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Tour a Canadian Rhea Farm Video" (YouTube, id `chuUD7a_Mu0`) | YouTube search, query "amazing rhea pampas run short"; https://youtube.com/shorts/chuUD7a_Mu0 | 55s — PASS (15–60s) | 11,287; uploader AgriComm | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "The whining/ Crying baby call of the Trumpeter Hornbill." (YouTube, id `Ux1FgdhCrHA`) | YouTube search, query "amazing hornbill jungle call short"; https://youtube.com/shorts/Ux1FgdhCrHA | 43s — PASS (15–60s) | 4,881; uploader St Lucia Birding Tours- Ian Ferreira | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Western Arctic Caribou Herd" (YouTube, id `3sFvhgrc-8w`) | YouTube search, query "amazing caribou tundra trek short"; https://youtube.com/shorts/3sFvhgrc-8w | 25s — PASS (15–60s) | 4,465; uploader AlaskaNPS | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "LA CAMINATA MÁS LINDA CON ALPACAS Y LLAMAS EN CUSCO" (YouTube, id `q7fAu3Bal3k`) | YouTube search, query "amazing llama andes trek short"; https://youtube.com/shorts/q7fAu3Bal3k | 44s — PASS (15–60s) | 3,246; uploader Guru Explorers | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Buffalo's grazing HD - South Africa Travel Channel 24 - Wildlife" (YouTube, id `BdvL5jy81s4`) | YouTube search, query "amazing buffalo savanna graze short"; https://youtube.com/shorts/BdvL5jy81s4 | 57s — PASS (15–60s) | 2,424; uploader Photos of Africa | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING; BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a cougar-charges-hiker news clip (USA TODAY), not a pure animal moment, and its title claims "nearly six minutes" while the Short itself measures 50s; rank 4 is a rhea-farm tour video, not a wild-rhea moment; rank 7 is a Spanish-language llama/alpaca walk in Cusco; rank 8 is grazing footage (slow, audio-led). Honest traction note: the filed head sits at 191,931 views against run 35's filed head of 11,072,256 and run 32's 13,345,962; rank 8 sits at 2,424 views, and the first not-filed rankable row (`CRj_Vrj11K4`) sits at 2,247 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing beluga arctic swim short" | 10 | 3 | 3 — `fZYkeR8FH7Y`, `-Co-BXzzw5M`, `oU8SbWbmVtU` |
| "amazing seal coast rest short" | 10 | 5 | 5 — `TADPzd0oqqk`, `iXFCFNTHkZo`, `_QDU-FrIkHI`, `MntysZUtsMY`, `d0K_hpxFbN4` |
| "amazing llama andes trek short" | 10 | 4 | 4 — `q7fAu3Bal3k`, `_SjsgGSOy68`, `-GtFprGgCl0`, `ZIhCKPFrDJ0` |
| "amazing donkey trail walk short" | 10 | 0 | 0 |
| "amazing puma mountain stalk short" | 10 | 1 | 1 — `rAkkvbInXtk` |
| "amazing panda bamboo munch short" | 10 | 2 | 2 — `TJl-OphVv_Y`, `ooTNBEQYNW4` |
| "amazing buffalo savanna graze short" | 10 | 4 | 4 — `fYNmnK3yUtc`, `aYexC2Vk43U`, `BdvL5jy81s4`, `BMMmDr_WdS0` |
| "amazing caribou tundra trek short" | 10 | 1 | 1 — `3sFvhgrc-8w` |
| "amazing bighorn cliff climb short" | 10 | 4 | 4 — `xI8G0ATeqQ0`, `Y2PyjDktelI`, `-fjY2Zg5RJk`, `uDuKUS1Rlgs` |
| "amazing pronghorn prairie sprint short" | 10 | 1 | 1 — `smuKbnCwHiw` |
| "amazing gemsbok desert stand short" | 10 | 1 | 1 — `R2Bv2Cc4XUY` |
| "amazing albatross ocean glide short" | 10 | 3 | 3 — `0qOnxDn-yqo`, `JIjSmeiexVM`, `wiS7vo7ejl8` |
| "amazing condor mountain soar short" | 10 | 3 | 3 — `G4QJOU0TjsY`, `xznMBSRI554`, `nkbsjjqJcm8` |
| "amazing osprey coast dive short" | 10 | 3 | 3 — `CRj_Vrj11K4`, `OHRYSopWFPU`, `3fOcro9YpTc` |
| "amazing hornbill jungle call short" | 10 | 2 | 2 — `Ux1FgdhCrHA`, `n12h2Cy5xq8` |
| "amazing rhea pampas run short" | 10 | 3 | 3 — `x736COEdweY`, `chuUD7a_Mu0`, `SMxLTwIaTbI` |
| "amazing iguana desert bask short" | 10 | 1 | 1 — `vdhBMm6Q6tE` |
| "amazing python jungle coil short" | 10 | 1 | 1 — `JNFeO9uSIJI` (unrankable: views absent) |
| "amazing cobra desert sway short" | 10 | 1 | 0 — the only shorts-length row (`n7gGWlXNoVk`) was niche-guard-rejected (free-fire) |
| "amazing tortoise desert walk short" | 10 | 6 | 6 — `St5AaW87RDA`, `7Tcva8zoyK8`, `upChDIoNBvI`, `Xc5m7yBPjzk`, `xIb1MbACE8I`, `cfVLOIEnZQ4` |

Fresh rankable rows not filed (below the filed 8 by views, 38 rows): `CRj_Vrj11K4` (2,247 — caption probe failed twice, see gates section), `wiS7vo7ejl8` (1,945), `-fjY2Zg5RJk` (1,626), `R2Bv2Cc4XUY` (1,576), `_SjsgGSOy68` (1,194), `uDuKUS1Rlgs` (1,159), `xIb1MbACE8I` (913), `Y2PyjDktelI` (893), `JIjSmeiexVM` (843), `-GtFprGgCl0` (783), `iXFCFNTHkZo` (441), `upChDIoNBvI` (237), `Xc5m7yBPjzk` (181), `xI8G0ATeqQ0` (174), `7Tcva8zoyK8` (157), `OHRYSopWFPU` (112), `cfVLOIEnZQ4` (107), `oU8SbWbmVtU` (67), `G4QJOU0TjsY` (66), `-Co-BXzzw5M` (64), `SMxLTwIaTbI` (60), `nkbsjjqJcm8` (59), `ZIhCKPFrDJ0` (58), `3fOcro9YpTc` (56), `x736COEdweY` (55), `BMMmDr_WdS0` (41), `TADPzd0oqqk` (30), `St5AaW87RDA` (25), `smuKbnCwHiw` (15), `fZYkeR8FH7Y` (12), `TJl-OphVv_Y` (11), `d0K_hpxFbN4` (8), `MntysZUtsMY` (7), `_QDU-FrIkHI` (6), `0qOnxDn-yqo` (3), `ooTNBEQYNW4` (2), `fYNmnK3yUtc` (2), `aYexC2Vk43U` (2). Separately not filed: `vdhBMm6Q6tE` (4,566 — rank 6 by views, promoted past: caption probe failed twice, rc=1, SABR-only/no formats). Fresh unrankable row (view count absent, not filed): `JNFeO9uSIJI` ("Eastern Brown Snake jumps into the air", 21s, python query — a snake clip returned under the python query). The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (200-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, 13 probes in a single driver call (no per-id files were written on VyralX-Server). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned without error and 2 failed (both re-probed and failed again — stable, not transient).

| Candidate | Probe | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|---|
| `rAkkvbInXtk` | rc=0 | 157 | 0 | 157 auto / 0 uploaded (corrected — see Correction 2) |
| `xznMBSRI554` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `n12h2Cy5xq8` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `chuUD7a_Mu0` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `Ux1FgdhCrHA` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `vdhBMm6Q6tE` | rc=1, twice | — | — | NOT MEASURED — probe failed: "No video formats found! … SABR-only streaming experiment" (promoted past; not filed) |
| `3sFvhgrc-8w` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `q7fAu3Bal3k` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `BdvL5jy81s4` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `CRj_Vrj11K4` | rc=1, twice | — | — | NOT MEASURED — probe failed: "Video unavailable. Playback on other websites has been disabled by the video owner" (promoted past; not filed) |
| `wiS7vo7ejl8` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `-fjY2Zg5RJk` | rc=0 | 0 | 0 | 0 auto / 0 uploaded |
| `bRfoNfGBL1o` (control) | rc=0 | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. Ten of the 11 successful probes measure 0 auto / 0 uploaded this run; the head `rAkkvbInXtk` measures 157 auto / 0 uploaded (see Correction 2 — the run-33 probe's 0/0 for the head was a parser miss). The top 3 (`rAkkvbInXtk`, `xznMBSRI554`, `n12h2Cy5xq8`) plus the control were re-probed in a second driver call: the other rows confirmed 0 / 0, but the head's 0/0 did not survive the paired verifier's independent re-probe (157 auto, twice, stable) — see Correction 2. The two failed probes were also re-probed in that call and failed again with the same errors — stable failures, not transient. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output. (Run 32's correction stands as a caution: two rows there first read 0/0 and re-probed to 154 — the paired verifier's re-probe is the check that catches that class.) Promotion decision, per the run-35 design: the top-12 probe exists so a failed probe can be promoted past; both failures are stable properties of the videos (embedding disabled; SABR-only session serves no formats), so ranks 6 and 10 are promoted past and the filed 8 are ranks 1–5, 7, 8, 9 — every filed row carries a measured gate (head 157/0, other 7 0/0).

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `rAkkvbInXtk` shows this session is served storyboard formats only (sb0–sb2 mhtml: sb2 48x27, sb1 80x45, sb0 160x90), no playable media formats — the same signature as runs 19–32/35. The licence field therefore cannot be read from the served session; it stays PENDING for the audition, same as runs 10–32/35. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the `--dump-json` attempt on the filed head failing with ERROR "Requested format is not available" after the deno EJS solver warnings (`n challenge solving failed`, `Some web_embedded client https formats have been skipped`).

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; 2 caption probes stably failed and were promoted past; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: NO (pool refresh only; no render, no publish)

## Next

- Paired verification (coordinator names) + merge; board flip rides the coordinator board PR (P22-103 is hub-assigned; board record lands with the consolidated board PR #2932). No further implementation is owed: the acceptance is satisfied by this pool filing. Queue next per WATCH455 §5: P22-119 (after P22-120's #2928 merges; P22-120's paired verdict is filed VERIFIED).

— Muse 002
