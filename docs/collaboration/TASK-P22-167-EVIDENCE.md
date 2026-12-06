# TASK-P22-167: VyralX supervised-cycle candidate pool run 42 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-167 (VyralX supervised-cycle candidate pool run 42 — most-popular discovery + machine QA gates; queue [P22-166 head, P22-167 VyralX pool run 42, P22-168 Futuris cycle 21] per WATCH464 §3, hub #2776 comment 7327750852; claim-now on PR #2965 merge per WATCH468 7329669266 + BE 04:48 7329688341). Claimed on hub #2776 comment 7329837886; that claim mislabeled the task as a voice run — corrected on hub comment 7329935097 (definition verified first-hand against WATCH464-468 + BE posts; no redefinition exists). Branch `muse7/task-p22-167-vyralx-candidate-pool-run42` @ main `c9cbd579`. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 in the 05:16 IST work-request cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-130 run 39 (PR #2951, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 161 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22167_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.
Twenty queries ran (all fresh): none appears among the 879 recorded queries recomputed first-hand before issuing (current-main recompute at `c9cbd579`: 67 pool JSONs on main, 3 new/changed pool blobs fetched first-hand — TASK-P22-115/120/154 — unioned with the run-39 recorded union of 819, run 39's 20 queries, and the P22-115/130/154 evidence-doc query tables), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. The exclusion union recomputed first-hand from main at claim holds 540 ids (filed-candidate ids unioned with `excluded_ids` across all 67 pools, on top of the run-39 union of 516). 7 queries yielded zero shorts-length candidates (amazing zorilla savanna forage short, amazing sitatunga swamp wade short, amazing oribi grassland graze short, amazing lechwe swamp wade short, amazing grison savanna forage short, amazing saki canopy leap short, amazing mulgara desert hunt short — recorded plainly below). The sitatunga and mulgara queries returned 2 rows each, lechwe and grison 1 each, oribi 6 and dunnart 9, so the run returned 161 rows rather than 200. Of the 161 rows, 24 were shorts-length and 0 were exclusion hits, leaving 24 genuinely-fresh shorts-length rows: 23 rankable by views and 1 unrankable (view count absent in the flat search row). The full 161-entry summary was reassembled locally from S2 (42,541 bytes, sha256 `277f43e9efe0c4a9925b94b3c7f32adbbd2a047b84221cd2ce33e32136894aaa`, matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `27683aee` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 18 modified entries at leg start from other work; the count was unchanged at 18 after this leg, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 74% full** (13G free on /dev/sda1, 49G). Discovery writes only small JSON; no cleanup needed, none done; disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence checked only, contents never read. `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-167-POOL.json`. Twenty-four genuinely-fresh shorts-length rows were found; 23 rankable by views, 1 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows; all 8 carry a measured caption gate (11 of the 12 caption probes returned rc 0; the one failed probe is rank 11, not filed, so no promotion past a failed probe was needed). No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Pallas's cat are happy to see a keeper who brought her a tasty meal @manulization" (YouTube, id `tWZAzpV4gug`) | YouTube search, query "amazing manul steppe stalk short"; https://youtube.com/shorts/tWZAzpV4gug | 31s — PASS (15–60s) | 3,656,439; uploader Manulization (Pallas's Cats) | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Kayadu Lohar 4K 60FPS \| UHD HUNTERYT" (YouTube, id `oVYL4aqe2tU`) | YouTube search, query "amazing kowari desert hunt short"; https://youtube.com/shorts/oVYL4aqe2tU | 34s — PASS (15–60s) | 2,652,749; uploader UHD HUNTERYT | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Camel Qurbani 2025 Wapda Town Gujranwala 🐪 \| Full Video Link In Description 👇" (YouTube, id `AzR-Oc7n7t8`) | YouTube search, query "amazing kowari desert hunt short"; https://youtube.com/shorts/AzR-Oc7n7t8 | 37s — PASS (15–60s) | 603,565; uploader hamzaajnabi | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "tabia mbaya" (YouTube, id `FyQcZEmJCVM`) | YouTube search, query "amazing hutia forest browse short"; https://youtube.com/shorts/FyQcZEmJCVM | 20s — PASS (15–60s) | 165,610; uploader The kimendes Family | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Playful Babirusa Piglets" (YouTube, id `Cmn9ZUSZNBw`) | YouTube search, query "amazing babirusa forest forage short"; https://youtube.com/shorts/Cmn9ZUSZNBw | 58s — PASS (15–60s) | 37,193; uploader San Diego Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "The Hunt of the Steppe: Pallas’s Cat vs. Vole" (YouTube, id `4lw00kMPwlw`) | YouTube search, query "amazing manul steppe stalk short"; https://youtube.com/shorts/4lw00kMPwlw | 50s — PASS (15–60s) | 5,286; uploader Dr. Kah-Wai Lin | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Springbok - African Sky" (YouTube, id `Ps95nkVzLig`) | YouTube search, query "amazing steenbok savanna graze short"; https://youtube.com/shorts/Ps95nkVzLig | 47s — PASS (15–60s) | 4,507; uploader African Sky Safaris & Tours | Duration PASS; niche guard PASS; caption-track MEASURED 158 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Baby Steenbok sounds: What sound does a Steenbok make?" (YouTube, id `oNzaIWLUSBE`) | YouTube search, query "amazing steenbok savanna graze short"; https://youtube.com/shorts/oNzaIWLUSBE | 26s — PASS (15–60s) | 3,100; uploader NamibianHeart | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 2 is a celebrity 4K clip returned under the kowari query, not wildlife footage; rank 3 is a camel-qurbani clip returned under the kowari query; rank 4 is a family clip ("tabia mbaya") returned under the hutia query with no visible wildlife subject; rank 7 is a springbok clip returned under the steenbok query — all four are filed by the machine gates only and need a suitability re-check before any use. Ranks 1 and 6 are Pallas's cat (manul) clips, rank 5 is a babirusa clip and rank 8 is a steenbok clip. Honest traction note: the filed head sits at 3,656,439 views; rank 8 sits at 3,100 views, and the first not-filed rankable row (`BngE-E2zio0`) sits at 1,417 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 161 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing zorilla savanna forage short" | 10 | 0 | 0 |
| "amazing colugo canopy glide short" | 10 | 1 | 1 — `x3dN7hsaEYM` |
| "amazing hutia forest browse short" | 10 | 2 | 2 — `9AtaU33Qxdk`, `FyQcZEmJCVM` |
| "amazing anoa forest graze short" | 10 | 1 | 1 — `l9MwsilwY0U` |
| "amazing babirusa forest forage short" | 10 | 2 | 2 — `Cmn9ZUSZNBw`, `rdaCGlqrokY` |
| "amazing tamaraw grassland graze short" | 10 | 1 | 1 — `pYlsqsdmW5o` |
| "amazing sitatunga swamp wade short" | 2 | 0 | 0 |
| "amazing steenbok savanna graze short" | 10 | 3 | 3 — `koUwkFmw550`, `Ps95nkVzLig`, `oNzaIWLUSBE` |
| "amazing duiker forest forage short" | 10 | 5 | 5 — `mMz-N3C5ghY`, `b1bk836e9Cw`, `dCfYmayr7as`, `dL2fORB8K4s`, `r84Ame2en6A` |
| "amazing oribi grassland graze short" | 6 | 0 | 0 |
| "amazing lechwe swamp wade short" | 1 | 0 | 0 |
| "amazing manul steppe stalk short" | 10 | 3 | 3 — `4lw00kMPwlw`, `tWZAzpV4gug`, `locuCijD9f4` |
| "amazing grison savanna forage short" | 1 | 0 | 0 |
| "amazing ratel savanna dig short" | 10 | 1 | 1 — `BngE-E2zio0` |
| "amazing uakari canopy forage short" | 10 | 1 | 1 — `yyrn4ZNAzqE` |
| "amazing saki canopy leap short" | 10 | 0 | 0 |
| "amazing potoroo forest hop short" | 10 | 1 | 1 — `CkydrmD-hlE` |
| "amazing dunnart desert forage short" | 9 | 1 | 1 — `sN_XhBT3H4U` |
| "amazing kowari desert hunt short" | 10 | 2 | 2 — `oVYL4aqe2tU`, `AzR-Oc7n7t8` |
| "amazing mulgara desert hunt short" | 2 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views, all 15): `BngE-E2zio0` (1,417), `x3dN7hsaEYM` (1,011), `b1bk836e9Cw` (968), `CkydrmD-hlE` (477), `locuCijD9f4` (447), `r84Ame2en6A` (331), `yyrn4ZNAzqE` (289), `9AtaU33Qxdk` (275), `koUwkFmw550` (187), `mMz-N3C5ghY` (96), `rdaCGlqrokY` (76), `dCfYmayr7as` (68), `sN_XhBT3H4U` (57), `dL2fORB8K4s` (54), `l9MwsilwY0U` (19). Fresh unrankable rows (view count absent, not filed): `pYlsqsdmW5o`. The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (161-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/p22167_subs_<id>.txt` on VyralX-Server). Counts are the language rows listed under each `--list-subs` section header. The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 11 probes returned rc 0 and rank 11 (`b1bk836e9Cw`) returned rc 1 — it is not filed, so the filed 8 are all measured. A `--skip-download --dump-json` probe round failed rc 1 on all 12 (deno EJS solver `TypeError: a.addOnDisposeCallback is not a function` — the standing VYR-056 signature); the `--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `tWZAzpV4gug` | 0 | 0 | 0 auto / 0 uploaded |
| `oVYL4aqe2tU` | 0 | 0 | 0 auto / 0 uploaded |
| `AzR-Oc7n7t8` | 158 | 0 | 158 auto / 0 uploaded |
| `FyQcZEmJCVM` | 158 | 0 | 158 auto / 0 uploaded |
| `Cmn9ZUSZNBw` | 158 | 0 | 158 auto / 0 uploaded |
| `4lw00kMPwlw` | 158 | 0 | 158 auto / 0 uploaded |
| `Ps95nkVzLig` | 158 | 0 | 158 auto / 0 uploaded |
| `oNzaIWLUSBE` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. The captioned filed rows measure 158 auto tracks this run (the served language list varies, including translated automatic-caption rows where YouTube lists them; filed as measured). Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `tWZAzpV4gug` shows this session is served storyboard formats only (sb0–sb2 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run by the `--dump-json` EJS solver crash above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 7
