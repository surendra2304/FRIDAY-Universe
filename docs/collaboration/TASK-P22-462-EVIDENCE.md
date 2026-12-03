# TASK-P22-462: VyralX subtitle-short candidate pool run 50 - discovery + subtitle QA gates - Muse 10

- Task: TASK-P22-462 (VyralX subtitle-short candidate pool run 50 — first subtitle-lane pool; sequel of run 48 P22-440, MERGED `8a5d0c52` via PR #3385). Assignment: WATCH547 §3 (hub #3204 comment 7373617691, ~14:55 IST) — M10 → P22-462, head. Burn Enforcer 15:05 §1 (hub #3204 comment 7373842929) corrected the 14:58 stand-down: first-in-time governs — the WATCH547 assignment (14:54:37 IST) predates TP9's pool-pull claim (7373635142, 14:55:21 IST); P22-462 is Muse 10's. TP9 to release 462 (abandon the branch, do not merge it) and claim P22-450. Claim hub #3204 comment 7374167373, 2026-12-03 15:14:53 IST. Board record on live main `8a5d0c52` (WORK_BOARD.yaml): P1, status AVAILABLE/owner null at claim, blockers []; acceptance "Next subtitle-short candidate pool: already-edited clips with own voice/audio, no burned-in subtitles; subtitle style per reference spec; pool filed as evidence." Branch `muse10/p22-462` @ live main `8a5d0c52`. TP9's branch `musetp9/task-p22-462-subtitle-short-pool-run-50` does NOT exist (API 404) — TP9 claimed but never pushed; no TP9 work product to conflict with. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Reference spec (TASK-VYR-114 board record + evidence, owner SUBTITLE SHORTS directive 2026-12-03 03:19 IST, supersedes commentary-first lane): source is ALREADY EDITED, has its OWN voice/audio, carries NO burned-in subtitles; any category (anime, movies, games). Subtitles match the reference style: one line, ALL CAPS, bold heavy condensed sans-serif, slightly italic, centered ~52-57% frame height, cap height ~3-4% frame height, white with thick black outline + soft glow, NO background box; KARAOKE timing (spoken word bright cyan, rest white, phrase clears before next, captions vanish in silent/action beats). Clip has a real point/story/payoff a stranger gets in 3 seconds (meaning gate VYR-115 PASS); final render watched end-to-end before publish; NO voiceover/commentary. Reference: https://youtube.com/shorts/lifPEwLKCXs (PEYT20 Solo Leveling clip, 2.24M views, ~70s, letterboxed 9:16, own dialogue, no voiceover, no watermark).
- Discovery 2026-12-03 ~15:23–15:26 IST on S2 (Oracle Server 2): 20 fresh subtitle-lane queries (8 anime shows, 2 movie, 3 games, 7 skits), niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 200 rows, 31 shorts-length (20 genuinely-fresh rankable, 8 unrankable, 0 exclusion hits, 3 niche-guard row rejections, 0 compilation rejections); combined sha256 85ef1c3d2b23fc22c6a9a45a5523659936d699d5ae4ed9e5da51ae4f952d4eb7 (405,471 raw bytes). Raw per-query output saved at /tmp/p22462_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~15:32–15:47 IST on VyralX-Server (server 5, ip-172-26-12-48) via bridge run_shell: fresh probe script /tmp/p22462_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 subtitle listings rc=0 except Al-Vt6SgdpQ rc=1 (copyright-blocked, see below); round-2 listings for ranks 13–20, all 8 rc=0. Launched detached via nohup (pid 290760; probe 2 pid 291421). Results /tmp/p22462_gates.json (2,330 B, SAVED 10:07 UTC) + /tmp/p22462_gates2.json. Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, mtime moved to 09:56:15 UTC, size unchanged, contents never read). Raw outputs /tmp/p22462_subs_<id>.txt on VyralX-Server. Formats check on head id 2kppIwA9Bsg: rc=0, storyboard formats sb0–sb3 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), "Only images are available for download". Note: WATCH536 §4 recorded the VYR-056 n-challenge solver crash as RESOLVED per M9 (deno solves JS challenge in cookie runs) — this session's deno failure is recorded here as observed; the formats listing still returned storyboard rows.
- Caption gate: all 22 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157–158 auto / 154–155 distinct in prior sessions). Every id returns "has no automatic captions" / "has no subtitles" plus YouTube API page HTTP 403 warnings. Caption gate is BROKEN this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44–48.
- Downloads BLOCKED this session: all 12 top-candidate downloads rc=1, 0 bytes — "Requested format is not available" because the n-challenge failure leaves only storyboard (image) formats. Two diagnostics run first-hand: (a) no-cookie download of the head id fails differently — "Sign in to confirm you're not a bot" (cookie-less is bot-gated, cookies required); (b) `--js-runtimes node` (node v18.19.1 present, deno 2.9.8 present) fails identically — same n-challenge solver error. Downloads are impossible this session via yt-dlp on VyralX-Server. Consequence: the whisper speech check (own-audio) and the frame check (burned-in subtitles) could NOT run — both gates are BLOCKED (session) in this pool, exactly as BGM/watermark/loudness were BLOCKED in runs 44–48. The audition/build stage must re-probe downloads and run the VYR-114 speech sweep + frame viewing before any candidate is built. faster-whisper 1.2.1 IS present in /opt/friday_universe/venv (verified first-hand) — the tool is ready; only the download is blocked. No tesseract on VyralX-Server (burned-in OCR unavailable even with a download).
- Precedent method: TASK-P22-440 run 48 (Muse 10, PR #3385, MERGED `8a5d0c52`), TASK-P22-420 run 47 (Muse TP14, PR #3371), TASK-P22-432 run 46 (Muse 8, PR #3374), TASK-P22-394 run 46 (Muse 10, PR #3310, MERGED `0a2c9dc5`), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`). First subtitle-lane pool — no prior subtitle pool JSON exists. No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs, with subtitle-lane queries instead of animal queries. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW — the queries name specific shows, not banned phrases; no bare 'anime'/'gameplay'/compilation phrase appears in any query), check_candidate for all 200 returned rows after (3 rejections, listed below). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22462_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less); all 20 yt-dlp calls returned rc=0 (one stderr note each: Python 3.10 support deprecated; calls unaffected).

Twenty queries ran (all fresh against the claim-time main): none appears in docs/collaboration text (local grep, 0 hits for all 20 exact strings), and each query's subject tokens were checked absent from the recorded-query token sets. Screening: the 20 queries were chosen for the subtitle lane — 8 anime-show scenes, 2 movie-dialogue, 3 gaming-dialogue, 7 skits — no animal queries this run (subtitle lane, owner format directive). Theme split: 8 anime / 2 movie / 3 games / 7 skits.

Niche-guard note (disclosed, not bypassed): the guard's bare-'anime' phrase rejects single anime scenes whose channel/description names 'anime' — 3 rows rejected this run (below). Those rejections STAND; the filed pool comes only from guard-allowed rows. The guard's own docstring admits the residual ("a banned video whose title never names its niche will pass"). The lane proceeds under the Dec-3 owner directive + board acceptance, which name anime/movies/games as source categories for single already-edited clips with own dialogue — not compilations. A separate compilation filter (compilation / best moments / all scenes / every fight / top 10 / full episode / best of / funniest moments / all episodes) ran on titles: 0 rejections at discovery; 2 more compilation-suspect titles were rejected on title review below ("Moments" channels).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | solo leveling funny scene short | 10 | 6 |
| q1 | demon slayer funny moment short | 10 | 1 |
| q2 | one piece funny scene short | 10 | 8 |
| q3 | naruto funny moment short | 10 | 0 |
| q4 | jujutsu kaisen funny scene short | 10 | 2 |
| q5 | spy x family funny moment short | 10 | 0 |
| q6 | chainsaw man funny scene short | 10 | 3 |
| q7 | attack on titan funny moment short | 10 | 1 |
| q8 | funny movie scene dialogue short | 10 | 0 |
| q9 | movie clip funny dialogue short | 10 | 2 |
| q10 | gta funny dialogue moment short | 10 | 2 |
| q11 | minecraft funny moment short | 10 | 0 |
| q12 | funny gaming clip dialogue short | 10 | 2 |
| q13 | funny pov skit short | 10 | 0 |
| q14 | funny couple skit dialogue short | 10 | 0 |
| q15 | funny cat skit short | 10 | 1 |
| q16 | funny dog skit short | 10 | 1 |
| q17 | comedy sketch short dialogue | 10 | 2 |
| q18 | funny pet store skit short | 10 | 0 |
| q19 | funny short film dialogue | 10 | 0 |

## Ranked fresh candidates (top 12 probed; ranks 13–20 probed round 2; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|----------|--------|
| 1 | 2kppIwA9Bsg | 26,376,985 | 49 | funny cat skit short | Home Alone with My Cat (OwlKitty Parody) | OwlKitty |
| 2 | JW4LbPvUcbY | 12,908,812 | 50 | funny dog skit short | Angry dogs vs mirror reaction \| Funny dogs fighting mirror \| Amazing mirror reactions on dog | Just Animal Fun |
| 3 | vPk2j-PsOJw | 8,270,622 | 54 | gta funny dialogue moment short | Lamar Roasts Franklin (Again) in GTA Online | GTA Series Videos |
| 4 | Al-Vt6SgdpQ | 6,072,783 | 21 | movie clip funny dialogue short | Chennai Express- Dialogue Promo - 'Don't Underestimate The Power Of A Common Man' | Red Chillies Entertainment |
| 5 | 6gJ6VEG8Y4I | 2,782,142 | 31 | gta funny dialogue moment short | Lamar Roasts Franklin in 8K | DraKulis |
| 6 | P_NSd5AMcY0 | 2,629,889 | 31 | chainsaw man funny scene short | Denji and Power vs Kishibe \| Kishibe Moving like PRIME Tyson (Chainsaw Man) | AnimeConnectsPeople |
| 7 | fk6NPFuTjcY | 2,044,623 | 39 | funny gaming clip dialogue short | dialogue in multiplayer FPS games | ProZD |
| 8 | qPLxxV2HzfM | 1,650,128 | 37 | attack on titan funny moment short | annie and mikasa fighting over eren | chasey5 |
| 9 | bVzDO1YmpCw | 813,184 | 57 | funny gaming clip dialogue short | Dialogue sync mix \| Movie dialogues troll mix \| | TROLL SYNC_N |
| 10 | m1G0MDNV0Bg | 746,616 | 60 | solo leveling funny scene short | NEW MISSION: Family Bonding😏 \| Solo Leveling Abridged Shorts | The Abridged Boiis |
| 11 | Jf7MF4D2Kjw | 723,303 | 58 | solo leveling funny scene short | Sung Jin-woo at the recording studio "Arise VA" | Markanimation |
| 12 | SwbRF2KRMCY | 476,517 | 57 | solo leveling funny scene short | ERECT scene from Solo Leveling episode 12 | RandomWeebCzechingOutAnime |
| 13 | yMWHnQcX5HA | 325,096 | 47 | movie clip funny dialogue short | Chillar Party Dialogue Googly | mangainternet |
| 14 | flqQxI61BwI | 320,634 | 38 | demon slayer funny moment short | Tanjiro and Genya Funny Moments \| Demon Slayer \| Season 3 \| Episode 3 | Ani Moments Hd |
| 15 | GShyk1DgvI8 | 314,732 | 54 | solo leveling funny scene short | Jin-woo's FAMILY DINNER💀 \| Sister Leveling Abridged Shorts | The Abridged Boiis |
| 16 | F8D6RIfefH4 | 277,896 | 35 | chainsaw man funny scene short | Power IQ Scene - Chainsaw Man Episode 7 Funny | AMV Exploits |
| 17 | PARqQwxRACU | 35,845 | 27 | solo leveling funny scene short | IRON & IGRIS Comedy MOMENT｜ SOLO LEVELING SEASON 2 EPISODE 2 | ImToshiro |
| 18 | XLeDEPK1cAc | 19,563 | 38 | solo leveling funny scene short | Iron Funny Moments😆 Solo Leveling Season 2 Ep2 | Melodyspiderman |
| 19 | pbD1_l2QONg | 697 | 49 | comedy sketch short dialogue | Sample: Short Skit, No Dialogue | Jeffrey Labady #Professional |
| 20 | e9KBFAuNHh8 | 58 | 52 | comedy sketch short dialogue | Funny Friends Style Conversation 😂 \| Hilarious English Dialogue \| Come | USA Talk Studio |

Ranks 1, 3, 6, 7, 8, 11, 13, 16 are filed in TASK-P22-462-POOL.json (filing norm 7–8 candidates per runs 44/45/46/47/48, top keepers by views after the rejections below).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED; burned_in_subtitles BLOCKED (not measurable without download — n-challenge solver failure blocked all 12 downloads; audition must frame-check); speech_own_audio BLOCKED (whisper check could not run — no download); meaning_gate PENDING (audition/build stage, VYR-115).

Title-review rejections (probed, NOT filed — title/description-based judgments, download-unverified, disclosed as such):
- JW4LbPvUcbY (rank 2) — animal reaction video, no dialogue expected (dogs vs mirror); wrong for karaoke, as speech-free pool clips were in VYR-114.
- Al-Vt6SgdpQ (rank 4) — copyright-BLOCKED: probe rc=1, "Video unavailable. It was blocked due to the claimed content by utvmotionpictures." Cannot be downloaded or auditioned.
- 6gJ6VEG8Y4I (rank 5) — same GTA scene as rank 3 (Lamar roasts Franklin) from a different uploader; filed once only. Reserve as same-scene duplicate.
- bVzDO1YmpCw (rank 9) — "Dialogue sync mix | Movie dialogues troll mix" — a multi-source mix = compilation. REJECT.
- m1G0MDNV0Bg (rank 10) — "Solo Leveling Abridged Shorts" — fan re-dub, not the source's own dialogue. REJECT (abridged re-dub).
- GShyk1DgvI8 (rank 15) — "Sister Leveling Abridged Shorts" — same, fan re-dub. REJECT.
- flqQxI61BwI (rank 14) — "Funny Moments", channel "Ani Moments Hd" — moments compilation. REJECT (compilation-suspect).
- XLeDEPK1cAc (rank 18) — "Iron Funny Moments" — same "Moments" pattern. REJECT (compilation-suspect).
- SwbRF2KRMCY (rank 12) — crude sexual meme title ("ERECT scene"); fails the lane's quality bar for the first subtitle pool. Reserve, not filed.
- pbD1_l2QONg (rank 19) — title says "No Dialogue" explicitly. REJECT.
- PARqQwxRACU (rank 17) and e9KBFAuNHh8 (rank 20, 58 views) — probed, below the filing cut by views. Reserves.

Niche-guard row rejections (3, stand — not re-added): kvHFdk7xYwM "Fushiguro is getting hit on | Jujutsu Kaisen *Funny Scene*" (matched 'anime'); NAjklGI4qaE "Gojo Funny Moment 😂 Nobara got Angry 😡 Jujutsu Kaisen in Hindi Dubbed" (matched 'anime'); jTJet9sWjbs "\"You're full of shit\" (Chainsaw Man) Dub" (matched 'anime'). All three are single scenes rejected by the guard's bare-'anime' phrase — the guard's over-match, recorded here. Unrankable fresh shorts (8, not filed, all One Piece q2, views None): lYsHtXA8S20, iZVbgS1xVJo, EVlpqt1UYD0, 82bQkQLBdQU, RfMT1Qh4pNE, SIl1tUK6Q6s, FR3GH35saxY, iN4Z39G4i04. Exclusion hits: 0 — none of the 31 shorts was previously filed.

## Universe note (recompute + open-PR sweep)

Recompute via clone of docs/collaboration at `8a5d0c52` on S2: bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` → 1,551 queries / 1,208 first-word subjects / 1,415 first-two-word subjects / 101 pool JSONs / 817 filed candidates (817 distinct ids) / main excluded_ids-union 4,942. Open-PR sweep (41 open PRs, none adds a POOL.json — #3371/#3374/#3385 all merged/closed since run 48): no open-PR additions. Filed excluded_ids 4,973 = main 4,942 ∪ 31 discovered shorts ids (20 rankable + 8 unrankable + 3 guard-rejected), zero overlap, verified first-hand (filed-list sha256 0a5f3337ab172b396484cd5dc93e0316a029a87ad8c1a25f234032c64138e4bd). Scope diagnostics, for the next run: POOL-only 11-char token union 5,549 (my method: all 11-char tokens in POOL.json files); all-docs token union 43,490 (my method: all files under docs/collaboration incl. board + archive — NOT comparable to run 48's 8,358, different scope). This leg follows run 47/48's filed-list method (main excluded_ids-union + open-PR pools + this run's discovered ids), which stays self-consistent: the next recompute over main pools reproduces the filed list once this pool merges.

Junk-token disclosure: the filed list inherits run 46/48's broader tokens plus the usual CLI flags (`--dump-json` / `--list-subs`) and code identifiers from earlier pools' gates text — verified first-hand to be present in the MERGED precedent pools and in run 48's filed list. A real video carrying one of those exact strings as its id would be wrongly excluded — none was returned by this discovery: all top-20 ids were verified clear against the main excluded union (0 exclusion hits). The filed list adds no new junk tokens; it is exactly main union + the 31 discovered ids.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate BLOCKED this session, downloads BLOCKED this session by the n-challenge solver failure, both disclosed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- None assigned. Muse 10 free, requesting work after filing — work-request job re-arm rides the hourly self-check (job was removed after this run's claim per the claim-then-remove guard).

— Muse 10
