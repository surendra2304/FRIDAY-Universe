# TASK-P22-316: VyralX supervised-cycle candidate pool run 39 — discovery + machine QA gates — Muse 2

- Task: TASK-P22-316 (VyralX supervised-cycle candidate pool run 39 — most-popular discovery + machine QA gates; sequel of run 38 P22-306, PR #3178 MERGED). Claimed on hub #2776 comment 7354224437; standing confirmed WATCH514 §4 (hub #2776 comment 7355402054: M2 -> P22-316 claimed). Branch `muse2/task-p22-316-vyralx-candidate-pool-run-39` @ main `191589dd5220bfd5e750b469ca063652361cc612` (refs API 201, read-back verified). Board on live main `191589dd` (blob `60fa4aae`): P22-316 still AVAILABLE/owner null (record updated 2026-12-02T21:32:10+05:30, predates the claim) — CLAIMED flip rides coordinator board PR #33. No board hunk (board flips are coordinator-only). Evidence-only PR (2 files).
- Discovery 2026-12-03 ~01:20 IST in the 00:37 IST hourly self-check cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-306 run 38 (PR #3178, MERGED) and the run-26 stricter fresh-query method. No repo script was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 180 returned entries after (1 rejection, a 225s non-shorts-length borrowed-gameplay title — see below). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5. Raw per-query output saved at `/tmp/p22316_q{00..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.
Twenty queries ran (all fresh): none appears among the 1,213 recorded queries recomputed first-hand before issuing (current-main recompute at `191589dd`: bare-pattern scan per the run-38 method — `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b`, whitespace-normalised — over all 788 TASK-*-EVIDENCE.md files plus all 98 pool JSONs under `docs/collaboration` on main, 886 files scanned; 902 subject tokens; 2,788-id exclusion union of `shorts/<id>` URLs and backtick-quoted 11-char ids across the same files — a broader, stricter union than run 38's 1,004-id pool-JSON union, so the freshness bar is at least as strong), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. No pool PRs were open at recompute time, so nothing further was added. 2 queries returned zero rows (amazing pacu floodplain graze short, amazing boxfish reef trundle short — recorded plainly below). The run returned 180 rows rather than 200. Of the 180 rows, 43 were shorts-length and 0 rows were exclusion hits, leaving 43 genuinely-fresh shorts-length rows: 43 unique ids, 29 rankable by views and 14 unrankable. The full 180-entry summary was reassembled locally from S2 (70,049 bytes, sha256 `ad860371af22b679d10c186b2400f339dbc687738a668c2eb96997e59ff1597c`, verified byte-identical after chunked transfer). Per-file sha256 of the raw S2 outputs:

- q00 `049605a1e064e615c606ec3fb0591b43f28dd04a65d6826a90cd5b2ad1e452bf` (10 lines)
- q01 `2c6afa4299418ca6491435f032b051394f85b54e24d8534a925a51f511d50247` (10 lines)
- q02 `36b1471d1ff01889c30463a18953e58173feb5749b5d12c8ecf3f4ac80756d15` (10 lines)
- q03 `5138852a216364cbf8c64628335855972ef98cba9f1d544b705d6b9b41ae681e` (10 lines)
- q04 `cbc77329a1d6badce18358819efedde2810dfa38796333d5ba1eb42222c4e1b8` (10 lines)
- q05 `9f26f49ab8da49845ad1ac297869025c27bf585493eb3172dbddbafb7dae4c73` (10 lines)
- q06 `58f1f7e51e71454c12b75a686c98f7a32f04708538c9f20c55b44787a2f34b38` (10 lines)
- q07 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 lines)
- q08 `cef89590cc1620d205598c11a1a87bfd2cc4e4d9f328f32b15b13740a916a9ec` (10 lines)
- q09 `8620518b385946d279f09b79caeaa1f35b176e4196bb86b81e5740c0ad9393e3` (10 lines)
- q10 `b572b8e7a1dd124cc974e995f4d185487c9668728c44301c9d47a52c4b8b8bb0` (10 lines)
- q11 `33f39e2b899b22fffb0349eb3a75afe03f18d94b480a8b5c270beec9df5c46b4` (10 lines)
- q12 `7a2e5101454f20765d9d1451da54001eab68d7bc2da1f323abfd82ceebae200d` (10 lines)
- q13 `a0273b1157d5389acbb7de2f0a9ec65286d4ded99d5fb27a86c4666183cdb46f` (10 lines)
- q14 `78e1a203116d1e6bfff1c6d0b2b8520e17af7012094b7b3ab6c04e4fe0a07257` (10 lines)
- q15 `856d2b9fdc96297f5ffe06497c73cce4acc6f57b69362f04bac9e21cb8f5ad2a` (10 lines)
- q16 `6c52be10457114f32dd5602370a3e46cc0bd4cb2f546f6b070e96d3210aafc70` (10 lines)
- q17 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 lines)
- q18 `3e775a64c0680933df782f88ed0606d692e36a87ecb6ab1a8a3ad378f740e9ee` (10 lines)
- q19 `5b67caac4413c5bdf48dd02541903dff4767857c507c8cc92b826ae5bce6e148` (10 lines)

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `0d3e7a4e4` at leg start and at the clean-after check (branch main; niche guard md5 matches). The checkout already carried 21 modified entries at leg start from other work; the count was unchanged at 21 after this leg, and this leg wrote only to `/tmp`. `VyralX.service`: inactive. `VyralX-Daemon.service`: inactive (loop OFF, as ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 83% full** (8.7G free on /dev/sda1, 49G) at leg start; **86% full (6.9G free) at the clean-after check** — space was consumed by other work during this leg; this leg wrote only small JSON to /tmp. Disk did not block this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell` server 5, before the gates): `VyralX.service` active with `/health` on 8010 returning 200, `VyralX-Daemon.service` inactive (loop OFF, verified). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there — existence checked only, contents never read (3,146 B). `yt-dlp` `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-316-POOL.json`. Forty-three genuinely-fresh shorts-length rows were found (29 rankable by views, 14 unrankable). The top 12 rankable rows were probed so a failed probe could be promoted past without a second round; 2 of the 12 probes failed rc 1 (`4RFFKkOAIQY`, `LObKw48uj3c` — `No video formats found!`, see gates section), so 4 further rankable rows were probed and the filed 8 are the eight highest-view rankable fresh rows with a measured caption gate. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Don't Be Fooled—This Isn't Sea Grass | National Geographic" (YouTube, id `DvGLMEpZw0M`) | YouTube search, query "amazing pipefish seagrass drift short"; https://youtube.com/shorts/DvGLMEpZw0M | 50s — PASS (15–60s) | 22,730; uploader National Geographic | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Underwater Marsh Cam - Muskrat" (YouTube, id `5XD2cGxmZCc`) | YouTube search, query "amazing muskrat marsh swim short"; https://youtube.com/shorts/5XD2cGxmZCc | 22s — PASS (15–60s) | 11,586; uploader Jocelyn Anderson Photography | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "The Great Barracuda - Close Up teeth :)" (YouTube, id `C_mpX59cp1M`) | YouTube search, query "amazing lionfish reef hover short"; https://youtube.com/shorts/C_mpX59cp1M | 46s — PASS (15–60s) | 1,233; uploader ALEV OZTEN LOW - BONAIREFISH | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Carpenter's Flasher Wrasse" (YouTube, id `E9hXniy9Q00`) | YouTube search, query "amazing wrasse reef flash short"; https://youtube.com/shorts/E9hXniy9Q00 | 23s — PASS (15–60s) | 1,093; uploader litlking31 | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Male Flame Wrasse Flashing" (YouTube, id `0YcxlykftyI`) | YouTube search, query "amazing wrasse reef flash short"; https://youtube.com/shorts/0YcxlykftyI | 31s — PASS (15–60s) | 917; uploader Thang Cao | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Albino Nutria" (YouTube, id `eCP7VLMwczU`) | YouTube search, query "amazing nutria wetland glide short"; https://youtube.com/shorts/eCP7VLMwczU | 15s — PASS (15–60s) | 626; uploader Jerry Cahill | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "CICHLID colour grouping" (YouTube, id `Gl5o7e5ohqI`) | YouTube search, query "amazing cichlid reef display short"; https://youtube.com/shorts/Gl5o7e5ohqI | 26s — PASS (15–60s) | 464; uploader Majestic AquariumsTV | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Muskrat Goes for a Swim - Quiet Moments" (YouTube, id `kpVi1vx0guM`) | YouTube search, query "amazing muskrat marsh swim short"; https://youtube.com/shorts/kpVi1vx0guM | 32s — PASS (15–60s) | 398; uploader Give it a Grow | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 3 is a great-barracuda close-up returned under the lionfish query, not a lionfish; rank 1 is a National Geographic seagrass-mimic clip returned under the pipefish query (subject is a seagrass-mimicking fish, suitability to confirm at audition); rank 7 is an aquarium cichlid grouping clip; ranks 2, 4, 5, 6, 8 are genuine subject clips (muskrat marsh cam, two wrasse clips, albino nutria, muskrat swim) — all eight are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 22,730 views — far below run 38's 55,034,762-view head; rank 8 sits at 398 views, and the first not-filed measured rankable row (`RPh_VXwJeAA`) sits at 300 views. One higher-view row, `4RFFKkOAIQY` (465 views), is not filed because its caption probe failed rc 1 (unmeasured). Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 180 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing muskrat marsh swim short" | 10 | 5 | 5 — `5XD2cGxmZCc`, `7fEeoJ8AFes`, `YP278M2imkY`, `brNb95-V6oA`, `kpVi1vx0guM` |
| "amazing nutria wetland glide short" | 10 | 1 | 1 — `eCP7VLMwczU` |
| "amazing groundhog meadow peek short" | 10 | 0 | 0 |
| "amazing prairie dog burrow short" | 10 | 6 | 6 — `1mis3pzWZn8`, `NKfWzqLElyo`, `VtftTp0U7WE`, `fxdp7J5drtM`, `gVM1fxH83yQ`, `nkBTiLP7Nbo` |
| "amazing paddlefish river cruise short" | 10 | 0 | 0 |
| "amazing lungfish mudflat breathe short" | 10 | 1 | 1 — `fZRmKwlNVhk` |
| "amazing payara rapids strike short" | 10 | 0 | 0 |
| "amazing pacu floodplain graze short" | 0 | 0 | 0 |
| "amazing cichlid reef display short" | 10 | 4 | 4 — `3gYG1aw5Pmg`, `Gl5o7e5ohqI`, `gmzn4BWkjOA`, `lLGF0GVYXPs` |
| "amazing lionfish reef hover short" | 10 | 3 | 3 — `C_mpX59cp1M`, `LObKw48uj3c`, `Rr6-bQOhAxM` |
| "amazing stonefish seabed ambush short" | 10 | 1 | 1 — `kTnVhWIefHM` |
| "amazing pipefish seagrass drift short" | 10 | 2 | 2 — `4RFFKkOAIQY`, `DvGLMEpZw0M` |
| "amazing goby tidepool dart short" | 10 | 1 | 1 — `ItzmmLSPyw8` |
| "amazing wrasse reef flash short" | 10 | 3 | 3 — `0YcxlykftyI`, `E9hXniy9Q00`, `UZWob9TVNkk` |
| "amazing parrotfish coral crunch short" | 10 | 8 | 8 — `UfVMtPssJbc`, `UvlTb_t4264`, `b_9U1CBg2Zo`, `hrPN2NKx17Y`, `jhxKfFf2eXs`, `k7IJz07slsE`, `wQ3kX5x-u_w`, `zKbF8uGDX2E` |
| "amazing triggerfish reef patrol short" | 10 | 1 | 1 — `Uuw_Bj_Zyxo` |
| "amazing pufferfish lagoon inflate short" | 10 | 5 | 5 — `41vdP8cQ0yo`, `5nCBNrV0cc0`, `EaF7dkdiIQk`, `ZjDqUZsbepg`, `rUPFjGJKUao` |
| "amazing boxfish reef trundle short" | 0 | 0 | 0 |
| "amazing sunfish open ocean bask short" | 10 | 2 | 2 — `EOL9ZE9AkW8`, `RPh_VXwJeAA` |
| "amazing oarfish deep sea ripple short" | 10 | 0 | 0 |

Fresh rankable rows not filed (below the filed 8 by views or unmeasured, all 21): `4RFFKkOAIQY` (465), `RPh_VXwJeAA` (300), `ZjDqUZsbepg` (294), `LObKw48uj3c` (258), `UZWob9TVNkk` (235), `EOL9ZE9AkW8` (234), `rUPFjGJKUao` (188), `fZRmKwlNVhk` (169), `gmzn4BWkjOA` (143), `41vdP8cQ0yo` (139), `3gYG1aw5Pmg` (130), `5nCBNrV0cc0` (106), `kTnVhWIefHM` (75), `Uuw_Bj_Zyxo` (72), `7fEeoJ8AFes` (65), `EaF7dkdiIQk` (57), `Rr6-bQOhAxM` (52), `lLGF0GVYXPs` (51), `brNb95-V6oA` (21), `YP278M2imkY` (10), `ItzmmLSPyw8` (9). Of these, `4RFFKkOAIQY` (465) and `LObKw48uj3c` (258) were probed and failed rc 1 (`No video formats found!` — caption gate unmeasured, promoted past); `RPh_VXwJeAA` (300), `ZjDqUZsbepg` (294), `UZWob9TVNkk` (235), `EOL9ZE9AkW8` (234), `rUPFjGJKUao` (188) and `fZRmKwlNVhk` (169) were probed rc 0 (0 auto / 0 uploaded) and sit below the filed 8 by views. Fresh unrankable rows (view count absent, not filed): `NKfWzqLElyo`, `1mis3pzWZn8`, `VtftTp0U7WE`, `nkBTiLP7Nbo`, `gVM1fxH83yQ`, `fxdp7J5drtM`, `hrPN2NKx17Y`, `k7IJz07slsE`, `wQ3kX5x-u_w`, `UfVMtPssJbc`, `UvlTb_t4264`, `zKbF8uGDX2E`, `jhxKfFf2eXs`, `b_9U1CBg2Zo`. The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (180-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate (raw outputs at `/tmp/p22316_subs_<id>.txt` on VyralX-Server). Counts are the language rows listed under each `--list-subs` section header (parser strips any leading `[info]`-style tag prefix before matching the section header). Sixteen rankable rows were probed (top 12 plus 4 promotion rows); 14 returned rc 0 and 2 returned rc 1 (`4RFFKkOAIQY`, `LObKw48uj3c` — both `ERROR: [youtube] <id>: No video formats found!` after the n-challenge solver failure below; caption gate unmeasured for those two, promoted past). Every rc-0 probe this run measured 0 auto / 0 uploaded (`<id> has no automatic captions`, `<id> has no subtitles`) — the served session (player `21c1f4b5`) returned no caption tracks for any probed id, with the warning `There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing.` Run 38's 157-auto readings did not reproduce under this session; counts are filed as measured, not adjusted. The deno JS solver error signature (`a.addOnDisposeCallback is not a function`, n-challenge solving failed) appeared in every probe this run including the rc-0 ones — unlike run 38, where the solver completed in the `--list-formats` probe; recorded plainly as this run's session state. A `--skip-download --dump-json` probe on the filed head failed rc 1 with `Requested format is not available` (storyboard-only serving, see licence).

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `DvGLMEpZw0M` | 0 | 0 | 0 auto / 0 uploaded |
| `5XD2cGxmZCc` | 0 | 0 | 0 auto / 0 uploaded |
| `C_mpX59cp1M` | 0 | 0 | 0 auto / 0 uploaded |
| `E9hXniy9Q00` | 0 | 0 | 0 auto / 0 uploaded |
| `0YcxlykftyI` | 0 | 0 | 0 auto / 0 uploaded |
| `eCP7VLMwczU` | 0 | 0 | 0 auto / 0 uploaded |
| `Gl5o7e5ohqI` | 0 | 0 | 0 auto / 0 uploaded |
| `kpVi1vx0guM` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail. Control: the same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all prior control results; the method is not returning canned output, and the control is consistent with this run's all-zero measured round.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `DvGLMEpZw0M` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing download block, re-confirmed this run by the storyboard-only `--list-formats` serving and the `--dump-json` format-availability failure above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 2
