# TASK-P22-162: VyralX supervised-cycle candidate pool run 41 — discovery + machine QA gates — Muse 8

- Task: TASK-P22-162 (VyralX supervised-cycle candidate pool run 41 — most-popular discovery + machine QA gates; draft definition WATCH463 §3, hub #2776 comment 7327205946; head per BE 04:48 §4, hub #2776 comment 7329688341; queue [P22-162 head, TASK-REL-171 next]; no later watch redefines it — WATCH469/WATCH470 confirm the claim). Claimed on hub #2776 comment 7329952109. Branch `muse8/task-p22-162-vyralx-pool-run41` @ main `f744e3f6b57d1606f44905e3674d757634e35c51` (fast-forwarded from `c9cbd579` before filing). No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 in the 06:16 IST hourly self-check cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-130 run 39 (PR #2951, MERGED), TASK-P22-167 run 42 (PR #2975, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 196 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22162_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.
Twenty queries ran (all fresh): none appears among the 940 recorded queries recomputed first-hand before issuing (current-main recompute at `ca3615a4`: bare-pattern scan per the run-38 method — `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised — over all 307 TASK-P22-*/TASK-VYR-* files under `docs/collaboration` plus all 69 pool JSONs on main and open PR #2973 run 37's 20 queries; 652 subject tokens; 564-id exclusion union), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. After the discovery ran, two more pool PRs merged (run 37 PR #2973, run 44 PR #2976); the recorded set was re-verified first-hand at main `f744e3f6b57d1606f44905e3674d757634e35c51` before filing — 960 queries, 669 tokens, 573-id exclusion union — and all 20 queries are still fresh (no exact-string or token collision) and the exclusion filtering is unchanged (same single hit below). 2 queries yielded zero shorts-length candidates (amazing aoudad mountain climb short, amazing marmoset canopy leap short — recorded plainly below). The waterbuck query returned 6 rows. The run returned 196 rows rather than 200. Of the 196 rows, 54 were shorts-length and 2 rows were exclusion hits (one unique id, `f0jMzdbEui0`, returned under both the chamois and tahr queries), leaving 52 genuinely-fresh shorts-length rows: 50 unique ids (two ids each returned under two queries — `2rYZdPsBLAE` under blesbok + bontebok, `a8ujmxvVqvE` under blesbok + bontebok — deduped to one entry each), 44 rankable by views and 6 unrankable (view count absent in the flat search row — all six under the topi query). The full 196-entry summary was reassembled locally from S2 (34,016 bytes, sha256 `8d39940e97f4c29a22ca00724f566938ad24ac7d0c412ab0fb97185e03e0f794`, matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `27683aee` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 18 modified entries at leg start from other work; the count was unchanged at 18 after this leg, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 75% full** (13G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-162-POOL.json`. Fifty genuinely-fresh shorts-length rows were found (44 rankable by views, 6 unrankable). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned rc 0 and rank 7 (`2vxFSqrwjNg`) returned rc 1 — it is not filed, so rank 9 promotes into the filed 8. The filed 8 below are the eight highest-view rankable fresh rows with a measured caption gate. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "HOW TO Landscape Design HILLSIDE with NO RETAINING WALLS!!!" (YouTube, id `GNSdxeWDeq0`) | YouTube search, query "amazing urial hillside graze short"; https://youtube.com/shorts/GNSdxeWDeq0 | 44s — PASS (15–60s) | 68,778; uploader Landscaping Made Simple - Bobby K Designs | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "2 Chamois Went Down the Mountain Back to Back" (YouTube, id `JnMsbzeVZHQ`) | YouTube search, query "amazing chamois alpine climb short"; https://youtube.com/shorts/JnMsbzeVZHQ | 37s — PASS (15–60s) | 35,791; uploader ViralSnare Rights Management | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "1,000 Rare Gazelles Spotted Grazing on Border Forest Farm in Inner Mongolia" (YouTube, id `j4ksu8quaOw`) | YouTube search, query "amazing argali steppe graze short"; https://youtube.com/shorts/j4ksu8quaOw | 58s — PASS (15–60s) | 4,658; uploader CCTV Video News Agency | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Okavango Delta's unique red lechwe antelope" (YouTube, id `Kt7N7CXQibA`) | YouTube search, query "amazing puku wetland graze short"; https://youtube.com/shorts/Kt7N7CXQibA | 27s — PASS (15–60s) | 4,000; uploader SunDestinations | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "A DOG DRIVE A DONKEY !" (YouTube, id `pkIapOtnkm0`) | YouTube search, query "amazing addax desert trek short"; https://youtube.com/shorts/pkIapOtnkm0 | 51s — PASS (15–60s) | 3,054; uploader amineforweb | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Wildlife - Blesbok" (YouTube, id `2rYZdPsBLAE`) | YouTube search, query "amazing blesbok grassland graze short"; https://youtube.com/shorts/2rYZdPsBLAE | 50s — PASS (15–60s) | 1,998; uploader Hunting South Africa | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Wild Goat in Munnar (#Nilgiri tahr) # Neelakurinji  #Eravikulam National Park" (YouTube, id `cDJ1iAJJscA`) | YouTube search, query "amazing tahr mountain climb short"; https://youtube.com/shorts/cDJ1iAJJscA | 16s — PASS (15–60s) | 863; uploader nishanth chalil | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Peaceful Desert Life 🐑🌿Sheep Grazing in the Beautiful Saudi Desert | Nature at Its Best 🇸🇦" (YouTube, id `qbSfMs6SI3o`) | YouTube search, query "amazing dama desert graze short"; https://youtube.com/shorts/qbSfMs6SI3o | 26s — PASS (15–60s) | 530; uploader Saudi Desert Views | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a landscaping how-to clip returned under the urial query, not wildlife footage; rank 2 is a rights-management chamois clip; rank 3 is a CCTV gazelle news clip returned under the argali query; rank 4 is a red-lechwe clip returned under the puku query; rank 5 is a dog-and-donkey clip returned under the addax query, not wildlife footage; rank 9 is a sheep-grazing clip returned under the dama query — all six are filed by the machine gates only and need a suitability re-check before any use. Ranks 6 and 8 are genuine blesbok and tahr clips. Honest traction note: the filed head sits at 68,778 views; rank 8 sits at 530 views, and the first not-filed rankable row (`IsNtcXKYePs`) sits at 504 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 196 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing nyala woodland browse short" | 10 | 5 | 5 — `KioQIQWedPk`, `Qv8vP8xR4ZY`, `a_JHmxVw-HU`, `jyuAsoC2pTU`, `kBmwpfmFzlo` |
| "amazing addax desert trek short" | 10 | 5 | 5 — `1FWiB_G6FqM`, `BJAvYKIlZGk`, `H6NMg2S3HEA`, `Xa3H5X68IqM`, `pkIapOtnkm0` |
| "amazing chamois alpine climb short" | 10 | 2 | 1 — `JnMsbzeVZHQ` |
| "amazing aoudad mountain climb short" | 10 | 0 | 0 |
| "amazing argali steppe graze short" | 10 | 3 | 3 — `WrQ4-6eEV8Q`, `j4ksu8quaOw`, `lBHzd45Cs8o` |
| "amazing urial hillside graze short" | 10 | 2 | 2 — `GNSdxeWDeq0`, `wH9Ain1Qkl8` |
| "amazing mouflon mountain graze short" | 10 | 3 | 3 — `6zMIKCfv2gg`, `AW50BYoySas`, `xbSEAURnqDA` |
| "amazing bharal cliff climb short" | 10 | 1 | 1 — `6ozBbr1WkrM` |
| "amazing tahr mountain climb short" | 10 | 5 | 4 — `2vxFSqrwjNg`, `IsNtcXKYePs`, `cDJ1iAJJscA`, `qg-uKcfhLuI` |
| "amazing blesbok grassland graze short" | 10 | 5 | 5 — `2rYZdPsBLAE`, `AEyBoiwJzMc`, `StSbV1ZEb-U`, `a8ujmxvVqvE`, `awsMeRQZdpU` |
| "amazing bontebok grassland graze short" | 10 | 3 | 3 — `2rYZdPsBLAE`, `8rtINij2dO8`, `a8ujmxvVqvE` |
| "amazing tsessebe savanna graze short" | 10 | 1 | 1 — `AR2sYSBZEy0` |
| "amazing topi savanna graze short" | 10 | 6 | 6 — `U5wQCCQjSEg`, `Z0cH73QDSK0`, `fBFHprwBTqs`, `w4p4KYA2bzE`, `wRWL4zYikC0`, `z0-85t2BKWI` |
| "amazing waterbuck riverbank graze short" | 6 | 1 | 1 — `spkcDJDlXjM` |
| "amazing kob savanna graze short" | 10 | 2 | 2 — `9zp9Kg3J_68`, `g4J-thu4wyI` |
| "amazing puku wetland graze short" | 10 | 2 | 2 — `2SN_MwBMiJk`, `Kt7N7CXQibA` |
| "amazing reedbuck grassland graze short" | 10 | 3 | 3 — `-qolOoRq1-w`, `cGJ1NTqFm_8`, `t4lN8GpzUDo` |
| "amazing dama desert graze short" | 10 | 3 | 3 — `ENpT_jaEn_E`, `qbSfMs6SI3o`, `sP61wTHP9AE` |
| "amazing dorcas desert graze short" | 10 | 2 | 2 — `IYoJsUhcp7I`, `Oi-qInorjec` |
| "amazing marmoset canopy leap short" | 10 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 35): `2vxFSqrwjNg` (1938), `IsNtcXKYePs` (504), `Xa3H5X68IqM` (375), `spkcDJDlXjM` (370), `Qv8vP8xR4ZY` (364), `Oi-qInorjec` (337), `lBHzd45Cs8o` (324), `6ozBbr1WkrM` (284), `qg-uKcfhLuI` (274), `H6NMg2S3HEA` (252), `8rtINij2dO8` (228), `wH9Ain1Qkl8` (210), `-qolOoRq1-w` (185), `jyuAsoC2pTU` (175), `kBmwpfmFzlo` (143), `ENpT_jaEn_E` (140), `StSbV1ZEb-U` (124), `sP61wTHP9AE` (111), `xbSEAURnqDA` (96), `a_JHmxVw-HU` (85), `AW50BYoySas` (83), `awsMeRQZdpU` (80), `a8ujmxvVqvE` (80), `AR2sYSBZEy0` (67), `6zMIKCfv2gg` (63), `IYoJsUhcp7I` (62), `BJAvYKIlZGk` (61), `9zp9Kg3J_68` (56), `g4J-thu4wyI` (53), `AEyBoiwJzMc` (44), `1FWiB_G6FqM` (40), `KioQIQWedPk` (33), `WrQ4-6eEV8Q` (32), `cGJ1NTqFm_8` (12), `2SN_MwBMiJk` (11), `t4lN8GpzUDo` (6). Rank 7 (`2vxFSqrwjNg`, 1,938 views) is not filed — its caption probe returned rc 1 (see gates section). Fresh unrankable rows (view count absent, not filed): `Z0cH73QDSK0`, `w4p4KYA2bzE`, `U5wQCCQjSEg`, `fBFHprwBTqs`, `wRWL4zYikC0`, `z0-85t2BKWI` (all six under the topi query). The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (196-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/p22162_subs_<id>.txt` on VyralX-Server). Counts are the language rows listed under each `--list-subs` section header (a first parse missed the `[info]` prefix on the section headers and returned 0 for captioned rows; the corrected re-parse over the same saved raw files is what is filed here — the GNSdxeWDeq0 file's 181 lines reconcile exactly: 157 language rows + header + "has no subtitles" line). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned rc 0 and rank 7 (`2vxFSqrwjNg`) returned rc 1 with `ERROR: [youtube] 2vxFSqrwjNg: Video unavailable. Playback on other websites has been disabled by the video owner` — it is not filed, so the filed 8 are all measured. A `--skip-download --dump-json` probe round failed rc 1 on all 12 (deno EJS solver `TypeError: a.addOnDisposeCallback is not a function` — the standing VYR-056 signature); the `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `GNSdxeWDeq0` | 157 | 0 | 157 auto / 0 uploaded |
| `JnMsbzeVZHQ` | 157 | 0 | 157 auto / 0 uploaded |
| `j4ksu8quaOw` | 0 | 0 | 0 auto / 0 uploaded |
| `Kt7N7CXQibA` | 0 | 0 | 0 auto / 0 uploaded |
| `pkIapOtnkm0` | 157 | 0 | 157 auto / 0 uploaded |
| `2rYZdPsBLAE` | 157 | 0 | 157 auto / 0 uploaded |
| `cDJ1iAJJscA` | 0 | 0 | 0 auto / 0 uploaded |
| `qbSfMs6SI3o` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 157 auto tracks this run (the served language list varies by session — the precedent runs measured 158; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `GNSdxeWDeq0` shows this session is served storyboard formats only (sb0–sb2 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the `--dump-json` EJS solver crash above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 8
