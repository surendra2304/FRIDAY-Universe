# TASK-P22-171: VyralX supervised-cycle candidate pool run 43 — discovery + machine QA gates — Muse TP14

- Task: TASK-P22-171 (VyralX supervised-cycle candidate pool run 43 — most-popular discovery + machine QA gates; queue-next per WATCH466 §3; claimed on hub #2776 comment 7334941715). Branch `musetp14/task-p22-171-vyralx-supervised-cycle-candidate-pool-run-43` @ main `0fb8f603` (created at `0fb8f603` at claim, fast-forwarded to live main `b7a156e3` before filing — merges #3011 + #3013; no board hunk — board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 in the 10:25 IST hourly self-check cycle on S2 via bridge `run_shell` server 2; caption-track gates on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-197 run 46 (Muse 002, PR #3007, MERGED), TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED), TASK-P22-172 run 44 (Muse 4, PR #2976, MERGED), TASK-P22-167 run 42 (Muse 7, PR #2975, MERGED), TASK-P22-154 run 40 (Muse 002, PR #2963, MERGED), TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED) and TASK-P22-149 run 38 (Muse TP14, PR #2978, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 176 returned rows after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5 and main's copy at `b7a156e3`. Raw per-query output saved at `/tmp/p22171_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 340 recorded queries recomputed first-hand before issuing (current-main recompute at `b7a156e3`: 340 queries across 74 pool JSONs, 566 subject tokens, 599-id main exclusion union — see universe note below), and each query's animal subject token was also checked absent from the recorded-query token set, not just the exact string. 9 first-pick candidates were rejected before issuing: okapi, platypus, kinkajou, pangolin, muntjac, kudu, hartebeest, wombat (all subject-known) and civet (subject-known and exact-query-known). The exclusion union used for filtering was the main union of 599 ids. 2 queries yielded zero rows (potoroo, olingo — search returned 0 rows, recorded as returned, not re-issued); 1 query returned 6 rows (oribi); 17 queries returned 10 rows each. The run returned 176 rows rather than 200. Of the 176 rows, 38 were shorts-length and 1 was an exclusion hit, leaving 37 genuinely-fresh shorts-length rows: 37 rankable by views and 0 unrankable (view count present in every flat-search row). The full 176-entry summary was reassembled from S2 (368,153 raw bytes across the 20 per-query files; combined sha256 `0cb5fa5163f1cf6499564b97c61098c865beed86a52ef607d0d9bd09648d338b`).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `3ed6f84c` (local clone; remote main `b7a156e3` at filing). Working tree: pre-existing untracked scratch only (other workers' `.venv-*-ci` dirs, bridge rollback scripts, `VyralX/conftest.py`) — left as found; tracked tree clean before and after this run.
- `VyralX.service`: **inactive** on S2; `VyralX-Daemon.service`: **inactive** (loop OFF, as ordered). Discovery does not depend on the service; no service was started or touched by this run.
- `yt-dlp` venv 2026.10.21 (`/opt/friday_universe/venv/bin/yt-dlp`); merged flat script `VyralX/scripts/find_viral_candidates_flat.py` md5 `cfbe41654f0d95ee789b92313045b1d8` — exact match to live main; niche guard `VyralX/app/services/niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` — exact match to live main.
- **`VyralX/data/` is ABSENT on S2** (same as VYR-094): no cookie jar there. Discovery ran without cookies (flat search only, warning on stderr, rc 0 on all 20 queries) — the search leg does not need the jar.
- **VyralX-Server (server 5) is LIVE** (verified this run ~10:35 IST): host `ip-172-26-12-48`, `VyralX.service` loaded active running, `/health` on 8010 returns 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B, Dec 2 04:09) — it is what unblocks the caption-track leg below.
- Route note: discovery ran on S2 per the VYR-055/086/087/088/089/091/094 precedent (flat-playlist search is service-independent and the scripts/venv are verified there); the caption-track gates ran on VyralX-Server, where the cookie jar lives. The live VyralX service itself was not touched on either host.

## Query freshness — 20 fresh, 9 rejected as used

All 20 queries were verified fresh first-hand before issuing: exact-string check against the 340 recorded queries recomputed from live main, plus subject-token check against the 566-token recorded set. Nine candidate subjects were rejected as already used (tokens in the recorded set): okapi, platypus, kinkajou, pangolin, muntjac, kudu, hartebeest, wombat, civet (civet also exact-query-known). The niche guard ran `check_query` on all 20 before issuing — **20/20 ALLOW** — and `check_candidate` on all 176 returned entries after — **0 rejections**.

## Exclusion set — 599 unique ids, verified first-hand

Recomputed from live main `b7a156e3` before issuing: all 74 filed POOL JSONs — filed-candidate union + `excluded_ids` union, combined **599 ids**. This matches Muse 002's run-46 recompute (590 at main `3ed6f84c`) plus run 46's own 8 filed candidates + 1 added id = 599. The filed pool's `excluded_ids` is 607 (599 union + this run's 8 filed candidates). One exclusion hit among the shorts-length rows (`f0jMzdbEui0`, markhor query) — filtered out, which proves the union is enforced at search time.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-171-POOL.json`. Thirty-seven genuinely-fresh shorts-length rows were found; 37 rankable by views, 0 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows with a MEASURED caption gate; all 8 carry a measured caption gate. No probe failed among the filed 8, so no promotion was needed; the top 12 were probed so a failed probe could have been promoted past without a second round (all 12 probes returned rc 0).

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Meet Qunicy - the adorable Eastern quoll" (YouTube, id `12vggEW-JJA`) | YouTube search, query "amazing quoll bushland hunt short"; https://youtube.com/shorts/12vggEW-JJA | 29s — PASS (15–60s) | 49,150; uploader Aussie Ark | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Klipsringer Calf Leaps Into Hearts at the San Diego Zoo" (YouTube, id `mSy4sEnApNc`) | YouTube search, query "amazing klipspringer cliff leap short"; https://youtube.com/shorts/mSy4sEnApNc | 52s — PASS (15–60s) | 42,086; uploader San Diego Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Aardvark digging for ants in the daytime" (YouTube, id `3F2PGVKDJ_4`) | YouTube search, query "amazing aardvark savanna dig short"; https://youtube.com/shorts/3F2PGVKDJ_4 | 23s — PASS (15–60s) | 37,017; uploader Samara Karoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "The Takin of Bhutan is an ungainly animal!" (YouTube, id `RfWE1cjv9W8`) | YouTube search, query "amazing takin mountain graze short"; https://youtube.com/shorts/RfWE1cjv9W8 | 33s — PASS (15–60s) | 19,059; uploader WildFilmsIndia | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Northern brown bandicoot (Isoodon macrourus)" (YouTube, id `wa9oC3XGqZ0`) | YouTube search, query "amazing bandicoot forest dig short"; https://youtube.com/shorts/wa9oC3XGqZ0 | 20s — PASS (15–60s) | 3,205; uploader Brett Vercoe | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "A female endangered otter civet (Cynogale bennettii) at Batu Secret Zoo and Eco Green Park" (YouTube, id `EA9IqD5o36Q`) | YouTube search, query "amazing genet savanna stalk short"; https://youtube.com/shorts/EA9IqD5o36Q | 26s — PASS (15–60s) | 3,134; uploader Photo Ark | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Southern Brown Bandicoot, Tasmania" (YouTube, id `wlRKqCAVhdE`) | YouTube search, query "amazing bandicoot forest dig short"; https://youtube.com/shorts/wlRKqCAVhdE | 60s — PASS (15–60s) | 2,540; uploader Tom Sayers | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Male Gerenuk Standing Tall!" (YouTube, id `2g6oNnm_oEU`) | YouTube search, query "amazing gerenuk savanna browse short"; https://youtube.com/shorts/2g6oNnm_oEU | 34s — PASS (15–60s) | 1,331; uploader Twinspot Africa | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 155 distinct / 2 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 is a captive-quoll clip from a conservation org (Aussie Ark sanctuary); rank 2 is a zoo-calf clip (San Diego Zoo); rank 3 is private game-reserve footage (Samara Karoo); rank 4 is a wildlife-doc clip from a compilation-style channel (WildFilmsIndia); rank 6 is a captive otter-civet clip at Batu Secret Zoo (Photo Ark). Ranks 5 and 7 are wild bandicoot clips from individual uploaders; rank 8 is a wild gerenuk clip. All are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 49,150 views — below run 46's 60,013 and run 45's 54,728 — rank 8 sits at 1,331 views, and the first not-filed rankable row (`-jx1w9dUtJ4`) sits at 1,253 views. The tail is thin (ranks 5–8 under 3,205 views). Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 176 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing fossa jungle stalk short" | 10 | 1 | 1 — `bZSyJ3UEE80` |
| "amazing tenrec forest forage short" | 10 | 0 | 0 — 0 |
| "amazing quoll bushland hunt short" | 10 | 1 | 1 — `12vggEW-JJA` |
| "amazing numbat woodland forage short" | 10 | 2 | 2 — `CDv1bPLaN9E`, `vkVQaCE0HtU` |
| "amazing potoroo scrub hop short" | 0 | 0 | 0 — 0 |
| "amazing bandicoot forest dig short" | 10 | 4 | 4 — `0tNx8opASSs`, `_rT8XRnkqcE`, `wa9oC3XGqZ0`, `wlRKqCAVhdE` |
| "amazing echidna bushland forage short" | 10 | 2 | 2 — `HJfZaRCpeLQ`, `IKp9KqoXnAI` |
| "amazing capybara wetland graze short" | 10 | 1 | 1 — `jC--WHRso4c` |
| "amazing coati jungle climb short" | 10 | 3 | 3 — `h-MD7AU34bs`, `MuvsCD_scUo`, `Tqz-dCBu64o` |
| "amazing olingo canopy leap short" | 0 | 0 | 0 — 0 |
| "amazing binturong forest climb short" | 10 | 2 | 2 — `u-A9mYqNw_w`, `i7XxUMnVCW8` |
| "amazing genet savanna stalk short" | 10 | 1 | 1 — `EA9IqD5o36Q` |
| "amazing aardvark savanna dig short" | 10 | 2 | 2 — `MwK4RwDkTTM`, `3F2PGVKDJ_4` |
| "amazing gerenuk savanna browse short" | 10 | 4 | 4 — `2g6oNnm_oEU`, `oTTw7x2KPag`, `2HL-6gMJ8BU`, `TylNbgRl1wo` |
| "amazing markhor cliff climb short" | 10 | 7 | 6 — `uNdXOIRK__0`, `kC3iCuOjDTU`, `fagRHJjlN_I`, `4J8cUYFvKgU`, `KtQ6DT0xIKE`, `kbZAnAHEGF0` |
| "amazing takin mountain graze short" | 10 | 3 | 3 — `OKY5kSphnqw`, `_Nhr7iWI9DA`, `RfWE1cjv9W8` |
| "amazing duiker forest dash short" | 10 | 0 | 0 — 0 |
| "amazing klipspringer cliff leap short" | 10 | 4 | 4 — `aG21EyuspqQ`, `mSy4sEnApNc`, `-jx1w9dUtJ4`, `wbZTFquswcE` |
| "amazing oribi grassland graze short" | 6 | 0 | 0 — 0 |
| "amazing nyala bushveld browse short" | 10 | 1 | 1 — `NdU2G8doIFM` |

Fresh rankable rows not filed (below the filed 8 by views, all 29): `-jx1w9dUtJ4` (1,253), `0tNx8opASSs` (1,069), `oTTw7x2KPag` (951), `vkVQaCE0HtU` (908), `uNdXOIRK__0` (743), `h-MD7AU34bs` (630), `MuvsCD_scUo` (449), `MwK4RwDkTTM` (278), `bZSyJ3UEE80` (260), `OKY5kSphnqw` (233), `wbZTFquswcE` (182), `u-A9mYqNw_w` (170), `aG21EyuspqQ` (146), `kC3iCuOjDTU` (135), `2HL-6gMJ8BU` (125), `TylNbgRl1wo` (124), `IKp9KqoXnAI` (107), `HJfZaRCpeLQ` (76), `fagRHJjlN_I` (58), `jC--WHRso4c` (56), `4J8cUYFvKgU` (43), `CDv1bPLaN9E` (29), `kbZAnAHEGF0` (23), `_rT8XRnkqcE` (21), `Tqz-dCBu64o` (15), `KtQ6DT0xIKE` (15), `i7XxUMnVCW8` (8), `NdU2G8doIFM` (7), `_Nhr7iWI9DA` (1).

Fresh unrankable rows (view count absent, not filed): none — all 37 fresh rows carry a view count.

The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (176-entry summary sha256 above). Note: rank 12 `vkVQaCE0HtU` is a short-beaked echidna clip returned under the numbat query — a subject mismatch in the search results, recorded here; it is outside the filed 8.

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0, so no promotion was needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|-----------|-------------------|--------------------|---------------------|
| `12vggEW-JJA` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `mSy4sEnApNc` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `3F2PGVKDJ_4` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `RfWE1cjv9W8` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `wa9oC3XGqZ0` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `EA9IqD5o36Q` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `wlRKqCAVhdE` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `2g6oNnm_oEU` | 157 raw / 155 distinct | 2 raw / 2 distinct | 157 auto raw / 155 distinct / 2 uploaded |
| `-jx1w9dUtJ4` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `0tNx8opASSs` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `oTTw7x2KPag` | 159 raw / 156 distinct | 0 raw / 0 distinct | 159 auto raw / 156 distinct / 0 uploaded |
| `vkVQaCE0HtU` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `12vggEW-JJA` shows this session is served storyboard formats only (sb0–sb2 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the deno EJS solver crash (`n challenge solving failed: Some formats may be missing`) plus the SABR-only warning (`Some web_embedded client https formats have been skipped... Only images are available for download`), and the session serves storyboard formats only, no playable media.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse TP14
