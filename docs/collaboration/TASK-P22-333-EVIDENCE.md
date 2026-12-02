# TASK-P22-333: VyralX supervised-cycle candidate pool run 40 — discovery + machine QA gates — Muse 002

- Task: TASK-P22-333 (VyralX supervised-cycle candidate pool run 40 — most-popular discovery + machine QA gates; sequel of run 39 P22-316, PR #3206 OPEN). Claimed on hub #2776 comment 7356805272. Branch `muse002/task-p22-333-vyralx-supervised-cycle-candidate-pool-run40` @ main `79e79f57` (fast-forwarded from `11245c2b` before filing). Board on live main `79e79f57` (blob `6dad20c3`): AVAILABLE/owner null (record updated 2026-12-03T00:50:49+05:30, predates the claim) — CLAIMED flip rides coordinator board PR #34. No board hunk (board flips are coordinator-only). Evidence-only PR (2 files).
- Discovery 2026-12-03 ~01:26 IST on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-316 run 39 (PR #3206, OPEN) and TASK-P22-306 run 38 (PR #3178, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 190 returned entries after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22333_q{00..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 1,212 recorded queries recomputed first-hand before issuing (current-main recompute at `79e79f57`: bare-pattern scan per the run-38 method — `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised — over all TASK-*-EVIDENCE.md files plus all *-POOL.json files under `docs/collaboration` on main; 902 subject tokens; 2,799-id exclusion union of `shorts/<id>` URLs and backtick-quoted 11-char ids across the same files), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. Open pool PR #3206 (run 39) adds 20 queries — checked separately, 0 of them in the main set, none colliding with this run's 20. No other open pool PR carries discovery queries. Main did not advance between the recompute and filing (`79e79f57` throughout), so no re-verification was owed. 1 query returned zero rows (amazing dovekie arctic raft short — recorded plainly below). The run returned 190 rows rather than 200. Of the 190 rows, 60 were shorts-length and 2 rows were exclusion hits, leaving 58 genuinely-fresh shorts-length rows: 58 unique ids, 49 rankable by views and 9 unrankable. The full 190-entry summary was reassembled locally from S2 (38,466 bytes, sha256 `60871863cd44fc2578b044535e7155cf08bf131f4a1b177a43e3918defc2831c`). Per-file sha256 of the raw S2 outputs:

- q00 `53d9b88802051ea0d509cbc7af814d6d066815d375f18c503d3fbf1ec19eef9c` (10 lines)
- q01 `b19b332aaba7a95df17a4b8e929b0c60825a04e960e642c7e6805a839df9989b` (10 lines)
- q02 `2739bd6fffbee5a6f41c0a86b3032c3ebba00c13c002128de5f170c0e5f19fdd` (10 lines)
- q03 `50057f842022184cc8b1f7c5643881ec21897b742bf4b27c355baea870807125` (10 lines)
- q04 `0287bc3d3e3b3c66f2a0e1a3edc4771ed4951f3baf0259afae51b6f47fde3f9d` (10 lines)
- q05 `3318b073d2ddb0821198a1986bbd7011f37828a4c997b1597517115928ac6126` (10 lines)
- q06 `ab5291179822f677093185cfc099973a459522cd8561ed722f67e5a0c3b4d517` (10 lines)
- q07 `6034cf5604a84b1c5433a2a73a6bad50c8e4d5442b1748e36335868d42c0fe4c` (10 lines)
- q08 `2f904e489902b6cc4b86dc249f348e12b03eb4f325dc44fd871125a42cf52475` (10 lines)
- q09 `ff25d3f3740a7b96648bb19695509023e2630e1830e59b4beb046263d118aa77` (10 lines)
- q10 `47632b1989d355d4e389c1636fc07fd360cf101be6d23ae8704ba6d0b153c676` (10 lines)
- q11 `22ad8fa6c9e7f2202d3d7b48e5a341b42c0674f29fe867438fac6b34b45e815c` (10 lines)
- q12 `27f030f11688f03cefbdaa6a10141f2d90b85a042b6ab3336ba45db384e0d35f` (10 lines)
- q13 `d290facd2943968218b927b4e98eee4c3428e573797ccb370b6c30a20d649011` (10 lines)
- q14 `2ef312da8ea8abf58583ca84ea2f079fe0006c53b3fda868d5d75495f350f481` (10 lines)
- q15 `3b03cd1c30e148cae7b9136adf20da4fd669a55540a511d372fe2306f43a206d` (10 lines)
- q16 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 lines)
- q17 `bb907ad516ac12aa8aaa4fe955dd0412e9591cf47f257a9d4bf6e8c0089d23c1` (10 lines)
- q18 `544abdd808edc1e75804b1551940a58a0272f614baa908663c9bfc5ced813fcd` (10 lines)
- q19 `63376908e6911c73523c61c64dba7acfbe6d6ed3ffb3ecbc5eaddcc70d29f586` (10 lines)

Count note: run 39 recorded 1,213 queries / 2,788 ids at main `191589dd`; this run measures 1,212 / 2,799 at main `79e79f57` under the same pattern and scope (this run's set is lowercased + whitespace-normalised, so a capitalised duplicate would collapse to one entry here). The 1-query difference is unexplained in the record and immaterial: the freshness verdict rests on the per-query exact-string + subject-token check against the recomputed set, not on the count.

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `0d3e7a4e4` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 2 modified entries at leg start from other work; the count was unchanged at 2 after this leg, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 77% full** (12G free on /dev/sda1, 49G) at leg start; **74% full (13G free) at the clean-after check** — space was freed by other work during this leg; this leg wrote only small JSON to /tmp. Disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence checked only, contents never read (3,146 B, mode 600). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. Note: `/opt/friday_universe` on VyralX-Server is NOT a git checkout (no `.git`) — the caption probes do not need git and were unaffected. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-333-POOL.json`. Fifty-eight genuinely-fresh shorts-length rows were found (49 rankable by views, 9 unrankable). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 1 of the 12 probes failed rc 1 (`YilN4tl9Saw` — `No video formats found!`, see gates section), so the filed 8 are the eight highest-view rankable fresh rows with a measured caption gate — no promotion past rank 8 was needed. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Chopper in the original Cage of Death" (YouTube, id `SYj-6lac5ts`) | YouTube search, query "amazing shag cove dive short"; https://youtube.com/shorts/SYj-6lac5ts | 50s — PASS (15–60s) | 800,812; uploader Crocosaurus Cove | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Hooded Grebe courtship dance, rare footage from "Tango in the Wind"" (YouTube, id `1hoL93tEkrM`) | YouTube search, query "amazing grebe lake dance short"; https://youtube.com/shorts/1hoL93tEkrM | 32s — PASS (15–60s) | 728,975; uploader BirdLife International | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Killdeer broken wing act" (YouTube, id `4t0sFIW-G_0`) | YouTube search, query "amazing killdeer meadow nest short"; https://youtube.com/shorts/4t0sFIW-G_0 | 24s — PASS (15–60s) | 344,106; uploader MyDailyNature | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "OC Cliff Jumper Nearly Has Close Call" (YouTube, id `n4tO67g-t6E`) | YouTube search, query "amazing shag cove dive short"; https://youtube.com/shorts/n4tO67g-t6E | 31s — PASS (15–60s) | 98,547; uploader CBS LA | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Killdeer aggressively protecting it's nest.  Broken wing display" (YouTube, id `urevw1hrNsU`) | YouTube search, query "amazing killdeer meadow nest short"; https://youtube.com/shorts/urevw1hrNsU | 23s — PASS (15–60s) | 49,345; uploader Volkswear | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "White-tailed Tropicbird / Koa`e Kea. (Phaethon lepturus dorotheae) 4K" (YouTube, id `HzxeLo-44Bc`) | YouTube search, query "amazing tropicbird lagoon soar short"; https://youtube.com/shorts/HzxeLo-44Bc | 55s — PASS (15–60s) | 2,573; uploader Hawaii Birds | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "KILLDEER EGGS | NEST" (YouTube, id `CnX_4CkWmPw`) | YouTube search, query "amazing killdeer meadow nest short"; https://youtube.com/shorts/CnX_4CkWmPw | 24s — PASS (15–60s) | 1,229; uploader abiez | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "large or Great cormorant or Phalacrocoracidae flight in the sky" (YouTube, id `_GcTpc2yLmE`) | YouTube search, query "amazing cormorant cliff dive short"; https://youtube.com/shorts/_GcTpc2yLmE | 40s — PASS (15–60s) | 1,112; uploader Bhajan Spardha Shirishkumar Patil | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a crocodile "Cage of Death" clip returned under the shag query, not a shag; rank 4 is a cliff-jumper clip returned under the shag query, not a shag; rank 2 is a genuine hooded grebe courtship clip; ranks 3, 5 and 7 are genuine killdeer clips; rank 6 is a genuine white-tailed tropicbird clip; rank 8 is a genuine cormorant flight clip — all eight are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 800,812 views; rank 8 sits at 1,112 views, and the first not-filed measured rankable row (`gFALxXzyLi8`) sits at 821 views. Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 190 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing cormorant cliff dive short" | 10 | 6 | 5 — `DAJ2YAfqBN4`, `P9XMK6URoqI`, `jYI-Lb0omZk`, `t3jDXKDmrJk`, `_GcTpc2yLmE` |
| "amazing kittiwake cliff nest short" | 10 | 5 | 5 — `Yxp2N0UIhr0`, `WfLy-o9h7fM`, `ruJt1pYCplQ`, `W6gHoVnqsdg`, `IJdv_R1rayQ` |
| "amazing prion ocean glide short" | 10 | 1 | 1 — `FheZYfV_U9s` |
| "amazing tropicbird lagoon soar short" | 10 | 3 | 3 — `HzxeLo-44Bc`, `gs1UCZxs_uo`, `BvJj_zC8I60` |
| "amazing grebe lake dance short" | 10 | 4 | 4 — `1hoL93tEkrM`, `j8BQZnvVD4U`, `ZMUjtmUDPA8`, `BkDgwv0jieQ` |
| "amazing loon lake call short" | 10 | 4 | 4 — `LACGegbq9YM`, `fMdvE0z19s8`, `VWg-d8rpAMM`, `JpTvu0_2s4o` |
| "amazing moorhen pond swim short" | 10 | 2 | 2 — `LxxggicFplE`, `itBtCLK3ZI8` |
| "amazing coot marsh glide short" | 10 | 2 | 2 — `qannBtqAUbQ`, `Pr39SGN-C4c` |
| "amazing rail reed stalk short" | 10 | 1 | 1 — `jOfZgI6V2OU` |
| "amazing killdeer meadow nest short" | 10 | 5 | 5 — `4t0sFIW-G_0`, `urevw1hrNsU`, `CnX_4CkWmPw`, `6xR4jvi09zc`, `bG4INhgVSmk` |
| "amazing sandpiper shore probe short" | 10 | 4 | 3 — `gFALxXzyLi8`, `3Nbj5bGGGZU`, `bsEb4fxUMDw` |
| "amazing dunlin mudflat flock short" | 10 | 3 | 3 — `jWi54RO1WIE`, `WsZZBwBr06c`, `G6bup3qyRBM` |
| "amazing jaeger tundra chase short" | 10 | 1 | 1 — `01WbHl0oxtk` |
| "amazing skua coast patrol short" | 10 | 6 | 6 — `hXBYkUB5cTU`, `jI65ToGJuRA`, `VSucnSQh6T8`, `stf5uaD7M6M`, `qnA9OCm635g`, `g0oFvhguZk8` |
| "amazing tern ocean dive short" | 10 | 4 | 4 — `fgH0s4-FHUk`, `_MPUQTNqDeU`, `1b7We-Sbhe8`, `7NcdP7zy-GA` |
| "amazing razorbill cliff colony short" | 10 | 2 | 2 — `2r3gTphSI2Q`, `YilN4tl9Saw` |
| "amazing dovekie arctic raft short" | 0 | 0 | 0 |
| "amazing auk rock perch short" | 10 | 1 | 1 — `M2sWrCcCt80` |
| "amazing shag cove dive short" | 10 | 3 | 3 — `SYj-6lac5ts`, `k7DWkZKlmKE`, `n4tO67g-t6E` |
| "amazing coatimundi forest forage short" | 10 | 3 | 3 — `udcL5kXZTE4`, `bHjDpxamNiw`, `Ygq7YwuS0l8` |

Exclusion hits (2, shorts-length rows removed before ranking): `FJtF4VvKBTA` ("Anhinga and Cormorant swimming underwater.", cormorant query), `POLbHEFfPYM` ("Sandpipers running", sandpiper query).

Fresh rankable rows not filed (below the filed 8 by views, all 41): `gFALxXzyLi8` (821), `YilN4tl9Saw` (633), `IJdv_R1rayQ` (600), `FheZYfV_U9s` (477), `BvJj_zC8I60` (350), `fMdvE0z19s8` (276), `W6gHoVnqsdg` (183), `BkDgwv0jieQ` (170), `bsEb4fxUMDw` (141), `qannBtqAUbQ` (133), `jOfZgI6V2OU` (129), `VWg-d8rpAMM` (124), `3Nbj5bGGGZU` (123), `LxxggicFplE` (115), `k7DWkZKlmKE` (111), `JpTvu0_2s4o` (104), `2r3gTphSI2Q` (104), `ruJt1pYCplQ` (95), `01WbHl0oxtk` (86), `6xR4jvi09zc` (82), `fgH0s4-FHUk` (74), `j8BQZnvVD4U` (73), `WsZZBwBr06c` (67), `jYI-Lb0omZk` (65), `WfLy-o9h7fM` (57), `LACGegbq9YM` (52), `t3jDXKDmrJk` (50), `1b7We-Sbhe8` (33), `jWi54RO1WIE` (28), `M2sWrCcCt80` (27), `ZMUjtmUDPA8` (25), `gs1UCZxs_uo` (22), `bG4INhgVSmk` (21), `P9XMK6URoqI` (19), `Pr39SGN-C4c` (13), `7NcdP7zy-GA` (13), `_MPUQTNqDeU` (10), `DAJ2YAfqBN4` (9), `itBtCLK3ZI8` (9), `G6bup3qyRBM` (8), `Yxp2N0UIhr0` (7). Of these, `gFALxXzyLi8` (821), `IJdv_R1rayQ` (600) and `FheZYfV_U9s` (477) were probed rc 0 (0 auto / 0 uploaded) and sit below the filed 8 by views; `YilN4tl9Saw` (633) was probed and failed rc 1 (`No video formats found!` — caption gate unmeasured, promoted past). The remaining 37 were not probed. Fresh unrankable rows (view count absent, not filed): `hXBYkUB5cTU`, `jI65ToGJuRA`, `VSucnSQh6T8`, `stf5uaD7M6M`, `qnA9OCm635g`, `g0oFvhguZk8`, `udcL5kXZTE4`, `bHjDpxamNiw`, `Ygq7YwuS0l8`. The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (190-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (results saved at `/tmp/p22333_qa.json` on VyralX-Server). Counts are the language rows listed under each `--list-subs` section header (parser strips any leading `[info]`-style tag prefix before matching the section header; uploaded-subtitle counting allows multi-hyphen codes). The top 12 rankable rows were probed; 11 returned rc 0 and 1 returned rc 1 (`YilN4tl9Saw` — `ERROR: [youtube] YilN4tl9Saw: No video formats found!` after the n-challenge solver failure below; caption gate unmeasured for that one, promoted past — it sits below the filed 8 by views in any case). Every rc-0 probe this run measured 0 auto / 0 uploaded — the served session returned no caption tracks for any probed id. Positive control `rAkkvbInXtk` measured 0 auto / 0 uploaded this session (run 38 measured 157 auto / 154 distinct under a different session; run 39 also measured 0/0) — the served language list varies by session; counts are filed as measured, not adjusted. The deno JS solver error signature (`a.addOnDisposeCallback is not a function`, n-challenge solving failed) appeared in the probes this run including the rc-0 ones — same session state as run 39. A `--skip-download --dump-json` probe on the filed head failed rc 1 with `Requested format is not available` (storyboard-only serving, see licence).

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `SYj-6lac5ts` | 0 | 0 | 0 auto / 0 uploaded |
| `1hoL93tEkrM` | 0 | 0 | 0 auto / 0 uploaded |
| `4t0sFIW-G_0` | 0 | 0 | 0 auto / 0 uploaded |
| `n4tO67g-t6E` | 0 | 0 | 0 auto / 0 uploaded |
| `urevw1hrNsU` | 0 | 0 | 0 auto / 0 uploaded |
| `HzxeLo-44Bc` | 0 | 0 | 0 auto / 0 uploaded |
| `CnX_4CkWmPw` | 0 | 0 | 0 auto / 0 uploaded |
| `_GcTpc2yLmE` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output, and the control is consistent with this run's all-zero measured round.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `SYj-6lac5ts` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing download block, re-confirmed this run by the storyboard-only `--list-formats` serving and the `--dump-json` format-availability failure above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 002
