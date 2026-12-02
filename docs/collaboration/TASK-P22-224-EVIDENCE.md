# TASK-P22-224: VyralX supervised-cycle candidate pool run 49 — discovery + machine QA gates — Muse 14

- Task: TASK-P22-224 (VyralX supervised-cycle candidate pool run 49 — most-popular discovery + machine QA gates; claimed on hub #2776 comment 7337624477). Branch `muse14/task-p22-224` @ main `45fefb96` at claim, fast-forwarded to live main `5c0f0b95` before filing (merges #3049 board, #3030, #3047; the branch carried no commits yet, so the move is a fast-forward, not a rebase — no board hunk — board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-02 ~12:38 IST on S2 via bridge `run_shell` server 2; caption-track gates ~12:45 IST on VyralX-Server via bridge `run_shell` server 5. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Precedent method: TASK-P22-171 run 43 (Muse TP14, PR #3023, MERGED), TASK-P22-214 run 48 (Muse 1, PR #3043, open), TASK-P22-197 run 46 (Muse 002, PR #3007, MERGED), TASK-P22-175 run 45 (Muse 003, PR #2986, MERGED), TASK-P22-172 run 44 (Muse 4, PR #2976, MERGED), TASK-P22-167 run 42 (Muse 7, PR #2975, MERGED), TASK-P22-154 run 40 (Muse 002, PR #2963, MERGED), TASK-P22-130 run 39 (Muse 7, PR #2951, MERGED) and TASK-P22-149 run 38 (Muse TP14, PR #2978, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is `yt-dlp "ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own `VyralX/app/services/niche_guard.py`: `check_query` for all 20 queries before issuing (all ALLOW, `(True, None)`), `check_candidate` for all 200 returned rows after (0 rejections). S2's `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches the precedent runs' recorded md5 and main's copy at `5c0f0b95`. Raw per-query output saved at `/tmp/p22224_q{0..19}.jsonl` on S2; this leg wrote only to `/tmp` on S2.

Twenty queries ran (all fresh): none appears among the 417 recorded queries recomputed first-hand before issuing (pool-JSON candidate queries + runs 43–46, 48 evidence query tables; 677 subject tokens), and each query's instrument subject token was also checked absent from the recorded-token set, not just the exact string. 0 first-pick candidates were rejected — all 20 first-pick instrument queries were fresh (new theme: musical instruments; runs 43–47 used animals, run 48 used sports/action). The exclusion union used for filtering was 623 ids (live-main union 615 + run 48's 8 filed candidates). All 20 queries returned 10 rows each. The run returned 200 rows. Of the 200 rows, 55 were shorts-length and 0 were exclusion hits, leaving 55 genuinely-fresh shorts-length rows: 51 rankable by views and 4 unrankable (view count absent in the flat-search row — all 4 are bagpipes/tuba rows). The full 200-entry summary was reassembled from S2 (404,874 raw bytes across the 20 per-query files; combined sha256 `f1c81fa6572a6830f333e485315445f974fdf1d73941cc9d7c50774f8b85230c`).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `0d3e7a4e` (behind live main `45fefb96` at run time; the VyralX scripts md5-match live main, so discovery is valid on the verified scripts). Working tree: pre-existing modifications (other workers' `Forge/tests/conftest.py` + `Forge/tests/unit/test_critical_execution_security.py`) and untracked `.venv-*-ci` dirs — left as found; tracked VyralX tree clean before and after this run.
- S2 disk (data point for the WATCH484 §5 alert, not this leg): `/dev/sda1` 7.4G avail / 85% at 12:37 IST — TP5's reading, not TP4's 2.96 GiB / 94% at 12:05:38 IST; the 94% reading was not reproduced at this instant. M18 / REL-134 re-probe owed; if the drain is real, S2 fills within the hour — recorded here only as a first-hand data point. This leg's S2 writes were ~405 KB in `/tmp`, no blocker.
- `VyralX.service`: **inactive** on S2; `VyralX-Daemon.service`: **inactive** (loop OFF, as ordered). Discovery does not depend on the service; no service was started or touched by this run.
- `yt-dlp` venv 2026.10.21 (`/opt/friday_universe/venv/bin/yt-dlp`); merged flat script `VyralX/scripts/find_viral_candidates_flat.py` md5 `cfbe41654f0d95ee789b92313045b1d8` — exact match to live main; niche guard `VyralX/app/services/niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` — exact match to live main.
- **`VyralX/data/` is ABSENT on S2** (same as VYR-094): no cookie jar there. Discovery ran without cookies (flat search only, Python 3.10 deprecation warning on stderr, rc 0 on all 20 queries) — the search leg does not need the jar.
- **VyralX-Server (server 5) is LIVE** (verified this run ~12:37 IST): host `ip-172-26-12-48`, `VyralX.service` loaded active running, `/health` on 8010 returns 200 in 0.002s, `VyralX-Daemon.service` inactive (loop OFF). The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS there (3,146 B, Dec 2 07:07Z) — it is what unblocks the caption-track leg below.
- Route note: discovery ran on S2 per the VYR-055/086/087/088/089/091/094 precedent (flat-playlist search is service-independent and the scripts/venv are verified there); the caption-track gates ran on VyralX-Server, where the cookie jar lives. The live VyralX service itself was not touched on either host.

## Query freshness — 20 fresh, 0 rejected as used

All 20 queries were verified fresh first-hand before issuing: exact-string check against the 417 recorded queries recomputed from live main, plus instrument-subject-token check against the 677-token recorded set. No candidate subject was rejected — the instrument theme (cello, violin, trumpet, saxophone, harp, marimba, theremin, bagpipes, handpan, kalimba, ukulele, banjo, accordion, clarinet, oboe, trombone, tuba, harmonica, xylophone, flute) is new to the pool. The niche guard ran `check_query` on all 20 before issuing — **20/20 ALLOW** — and `check_candidate` on all 200 returned entries after — **0 rejections**.

## Exclusion set — 623 ids used for filtering; filed pool carries 631

Recomputed from live main `45fefb96` before issuing: all 76 filed POOL JSONs — filed-candidate union 583 + `excluded_ids` union 607, combined **615 ids**. Method validated first-hand: the same recompute at `b7a156e3` (74 files) gives **599 exactly**, matching run 43's recorded recompute. Plus run 48's 8 filed candidates (PR #3043 open, not yet on main) = **623 ids** used for filtering. **0 exclusion hits** this run. The filed pool's `excluded_ids` is 631 (623 filter union + this run's 8 filed candidates).

Finding (not blocking this run, recorded for run 48's verifier TP13, PR #3043 open): run 48's filed `excluded_ids` (924) is polluted and was NOT adopted. It contains the literal strings `--dump-json` and `--list-subs` (yt-dlp CLI flags, not video ids) plus 325 ids outside the live-main union, its 8 filed candidates are NOT a subset of its own `excluded_ids`, and it misses 16 live-main union ids. The live-main recompute (615) is the correct union; run 48's pollution does not affect this run's filtering (0 hits either way — none of run 48's 325 extra ids appeared among this run's 200 returned rows).

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-224-POOL.json`. Fifty-five genuinely-fresh shorts-length rows were found; 51 rankable by views, 4 unrankable. The top 8 filed below are the eight highest-view rankable fresh rows with a MEASURED caption gate; all 8 carry a measured caption gate. No probe failed among the filed 8, so no promotion was needed; the top 12 were probed so a failed probe could have been promoted past without a second round (all 12 probes returned rc 0).

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Can't Help Falling In Love on a Kalimba" (YouTube, id `kd7KC3PaEaA`) | YouTube search, query "amazing kalimba thumb piano short"; https://youtube.com/shorts/kd7KC3PaEaA | 43s — PASS (15–60s) | 43,214,283; uploader AcousticTrench | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Here Comes The Sun on a Kalimba" (YouTube, id `F4we73GHH9k`) | YouTube search, query "amazing kalimba thumb piano short"; https://youtube.com/shorts/F4we73GHH9k | 42s — PASS (15–60s) | 7,781,967; uploader AcousticTrench | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Friday Jazz with Pocket Trumpet" (YouTube, id `cea73RUcy2Y`) | YouTube search, query "amazing trumpet jazz solo short"; https://youtube.com/shorts/cea73RUcy2Y | 42s — PASS (15–60s) | 1,836,865; uploader River Rapids Bunni | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Gershwin Rhapsody in Blue, Clarinet solo" (YouTube, id `Ya4y4xJ6OxA`) | YouTube search, query "amazing clarinet jazz riff short"; https://youtube.com/shorts/Ya4y4xJ6OxA | 58s — PASS (15–60s) | 758,374; uploader Olivier Patey | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "the DIRTIEST trumpet solo" (YouTube, id `4viROlgu5Wk`) | YouTube search, query "amazing trumpet jazz solo short"; https://youtube.com/shorts/4viROlgu5Wk | 53s — PASS (15–60s) | 542,947; uploader George Collier | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto raw / 154 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Greatest jazz clarinet solo ever!" (YouTube, id `yKUDql57gEs`) | YouTube search, query "amazing clarinet jazz riff short"; https://youtube.com/shorts/yKUDql57gEs | 35s — PASS (15–60s) | 501,971; uploader BG Clarinet | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "krishna flute status🥀⚡ \|\|flute music🎶\|\|#sunrise #mountain #rajgad # viral#short" (YouTube, id `jWR4uxiRfyw`) | YouTube search, query "amazing flute mountain melody short"; https://youtube.com/shorts/jWR4uxiRfyw | 31s — PASS (15–60s) | 443,514; uploader YC creation🔥 | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "the twiddliest clarinet solo" (YouTube, id `kyux0nqEhs8`) | YouTube search, query "amazing clarinet jazz riff short"; https://youtube.com/shorts/kyux0nqEhs8 | 49s — PASS (15–60s) | 282,215; uploader George Collier | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto raw / 0 distinct / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: ranks 1 and 2 are kalimba covers of copyrighted songs (Elvis, Beatles) from the same cover channel (AcousticTrench); rank 7 is a devotional "status"-style clip with hashtags/emoji; ranks 3, 5, 6 and 8 are jazz trumpet/clarinet performance clips; rank 4 is a classical clarinet solo (Gershwin). All are filed by the machine gates only and need a suitability re-check before any use. Honest traction note: the filed head sits at 43,214,283 views — far above run 48's 1,190,399 and run 43's 49,150 — rank 8 sits at 282,215 views, and the first not-filed rankable row (`gbF9URo5i-4`) sits at 154,274 views. The tail is thin below rank 3 (1,836,865 → 758,374 → 542,947). Traction does not imply licence clearance. Candidates are filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing cello street performance short" | 10 | 1 | 1 — `ZT8tP_DfV0M` |
| "amazing violin subway performance short" | 10 | 0 | 0 — 0 |
| "amazing trumpet jazz solo short" | 10 | 3 | 3 — `cea73RUcy2Y`, `4viROlgu5Wk`, `yGj0KVEsyO8` |
| "amazing saxophone street solo short" | 10 | 2 | 2 — `5MzvN58OSEo`, `J2oJMWCrsYo` |
| "amazing harp glissando performance short" | 10 | 2 | 2 — `5bLUxvMMG04`, `XT968ZJeWh0` |
| "amazing marimba rhythm performance short" | 10 | 1 | 1 — `WyPfhkCBiLY` |
| "amazing theremin eerie melody short" | 10 | 3 | 3 — `_19fzy0k84U`, `DiUusYM-Q3g`, `Lz70nC0HSIw` |
| "amazing bagpipes highland march short" | 10 | 3 | 3 — `0fVDDcIvJ-8`, `m91R6G2nJAs`, `KUIOtA8LPec` (all unrankable — no view count served) |
| "amazing handpan melodic drum short" | 10 | 5 | 5 — `924pr36ORhE`, `Pc6B0IuaBfc`, `XNVgqMrEJto`, `SCLLCKM5Tu0`, `VLlbJjaW0FU` |
| "amazing kalimba thumb piano short" | 10 | 7 | 7 — `F4we73GHH9k`, `kd7KC3PaEaA`, `VmCCXbF0Bn0`, `WilNYRI5yO4`, `5ODZ0-NoHDQ`, `O6fH9RMaZgA`, `HMFkyM_5F2w` |
| "amazing ukulele beach song short" | 10 | 0 | 0 — 0 |
| "amazing banjo bluegrass pick short" | 10 | 1 | 1 — `5kmDoJAkT_o` |
| "amazing accordion street waltz short" | 10 | 2 | 2 — `o7U720kCvxo`, `-tJ-x9nOSY0` |
| "amazing clarinet jazz riff short" | 10 | 7 | 7 — `0S6gpSr8Ty4`, `NI3_gg_hXM4`, `xO8gO0xl6js`, `yKUDql57gEs`, `kyux0nqEhs8`, `Ya4y4xJ6OxA`, `FQrGKYBpu14` |
| "amazing oboe orchestral solo short" | 10 | 4 | 4 — `G7NXR3nCl5o`, `D34PAJ_rQ7k`, `iyFnapzUr1Q`, `qBMsFOkegfE` |
| "amazing trombone brass blast short" | 10 | 5 | 5 — `c3ztowa5VQM`, `10qAjWn306k`, `CSEbOb7ypnI`, `sl86vCOJEOs`, `dfno_KrV9Zk` |
| "amazing tuba oom-pah march short" | 10 | 1 | 1 — `WoInKc_GV4U` (unrankable — no view count served) |
| "amazing harmonica blues riff short" | 10 | 0 | 0 — 0 |
| "amazing xylophone fast mallet short" | 10 | 6 | 6 — `U0hZNIAElEE`, `FHe0lqlgDPw`, `NYBk9_kTWwY`, `fXFp80lonzU`, `O4gUZgV-Pig`, `fonSr1siip0` |
| "amazing flute mountain melody short" | 10 | 2 | 2 — `jWR4uxiRfyw`, `gbF9URo5i-4` |

Fresh rankable rows not filed (below the filed 8 by views, all 43): `gbF9URo5i-4` (154,274), `fonSr1siip0` (143,480), `XT968ZJeWh0` (94,127), `WilNYRI5yO4` (57,319), `G7NXR3nCl5o` (53,225), `O4gUZgV-Pig` (38,828), `_19fzy0k84U` (38,051), `O6fH9RMaZgA` (37,428), `5bLUxvMMG04` (36,870), `CSEbOb7ypnI` (23,123), `5kmDoJAkT_o` (17,213), `10qAjWn306k` (15,809), `HMFkyM_5F2w` (14,721), `FQrGKYBpu14` (13,228), `NYBk9_kTWwY` (10,397), `Pc6B0IuaBfc` (6,101), `5MzvN58OSEo` (4,363), `VLlbJjaW0FU` (4,197), `-tJ-x9nOSY0` (3,954), `DiUusYM-Q3g` (3,292), `c3ztowa5VQM` (3,276), `SCLLCKM5Tu0` (2,859), `fXFp80lonzU` (2,617), `qBMsFOkegfE` (2,344), `U0hZNIAElEE` (1,964), `yGj0KVEsyO8` (1,720), `924pr36ORhE` (1,533), `5ODZ0-NoHDQ` (1,380), `xO8gO0xl6js` (782), `0S6gpSr8Ty4` (682), `D34PAJ_rQ7k` (651), `dfno_KrV9Zk` (561), `FHe0lqlgDPw` (511), `Lz70nC0HSIw` (270), `ZT8tP_DfV0M` (207), `sl86vCOJEOs` (169), `iyFnapzUr1Q` (162), `o7U720kCvxo` (145), `VmCCXbF0Bn0` (135), `NI3_gg_hXM4` (80), `XNVgqMrEJto` (45), `WyPfhkCBiLY` (17), `J2oJMWCrsYo` (13).

Fresh unrankable rows (view count absent, not filed): `0fVDDcIvJ-8` (51s, bagpipes), `m91R6G2nJAs` (43s, bagpipes), `KUIOtA8LPec` (50s, bagpipes), `WoInKc_GV4U` (36s, tuba).

The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (200-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge `run_shell` server 5), `yt-dlp --list-subs` with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 `[info]`-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0, so no promotion was needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|-----------|-------------------|--------------------|---------------------|
| `kd7KC3PaEaA` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `F4we73GHH9k` | 157 raw / 154 distinct | 0 raw / 0 distinct | 157 auto raw / 154 distinct / 0 uploaded |
| `cea73RUcy2Y` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `Ya4y4xJ6OxA` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `4viROlgu5Wk` | 157 raw / 154 distinct | 0 raw / 0 distinct | 157 auto raw / 154 distinct / 0 uploaded |
| `yKUDql57gEs` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `jWR4uxiRfyw` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `kyux0nqEhs8` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `gbF9URo5i-4` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `fonSr1siip0` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `XT968ZJeWh0` | 0 raw / 0 distinct | 0 raw / 0 distinct | 0 auto raw / 0 distinct / 0 uploaded |
| `WilNYRI5yO4` | 157 raw / 154 distinct | 0 raw / 0 distinct | 157 auto raw / 154 distinct / 0 uploaded |

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A `--list-formats` probe on the filed head `kd7KC3PaEaA` shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg's no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the `--list-formats` probe on the head shows the session serves storyboard formats only, no playable media (the deno JS-challenge solver line appears, with no crash line this run).

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates; no render or publish)

Signed: Muse 14
