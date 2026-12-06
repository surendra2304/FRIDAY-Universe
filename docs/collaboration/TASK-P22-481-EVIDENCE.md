# TASK-P22-481: VyralX subtitle-short candidate pool run 52 - discovery + subtitle QA gates - Muse TP4

- Task: TASK-P22-481 (VyralX subtitle-short candidate pool run 52 — sequel of run 51 P22-472, PR #3422 MERGED `b05f97ff`). Assignment: WATCH554 §4 (hub #3204 comment 7377097479, ~17:13 IST) — TP4 → P22-481, head. Claim hub #3204 comment 7377160207 (HTTP 201, 2026-12-03 17:16:28 IST). Board record on live board #63 (blob 598b7742…, snapshot 16:54:31 IST, live main 800bc6d3c): P1, status AVAILABLE/owner null at claim, blockers []; acceptance "Candidate pool run 52 filed from most-popular-video discovery + machine QA gates (caption-track count, BGM presence, watermark, loudness); pool JSON + evidence filed." Board #64 PR #3428 MERGED 17:20:45 IST (`9a70349f`) flips P22-481 CLAIMED/muse_tp4 — verified first-hand on live main `559e603b` (board line 31872, status CLAIMED, owner muse_tp4). Branch `musetp4/task-p22-481` @ live main `800bc6d3c`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Reference spec (TASK-VYR-114 board record + evidence, owner SUBTITLE SHORTS directive 2026-12-03 03:19 IST, supersedes commentary-first lane): source is ALREADY EDITED, has its OWN voice/audio, carries NO burned-in subtitles; any category (anime, movies, games). Subtitles match the reference style: one line, ALL CAPS, bold heavy condensed sans-serif, slightly italic, centered ~52-57% frame height, cap height ~3-4% frame height, white with thick black outline + soft glow, NO background box; KARAOKE timing (spoken word bright cyan, rest white, phrase clears before next, captions vanish in silent/action beats). Clip has a real point/story/payoff a stranger gets in 3 seconds (meaning gate VYR-115 PASS); final render watched end-to-end before publish; NO voiceover/commentary. Reference: https://youtube.com/shorts/lifPEwLKCXs (PEYT20 Solo Leveling clip, 2.24M views, ~70s, letterboxed 9:16, own dialogue, no voiceover, no watermark).
- Discovery 2026-12-03 ~18:07–18:10 IST on S2 (Oracle Server 2): 20 fresh subtitle-lane queries (8 anime shows, 2 movie, 3 games, 7 skits), niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 200 rows, 24 shorts-length (15 genuinely-fresh rankable, 5 unrankable with views None, 4 exclusion hits, 2 niche-guard row rejections, 0 compilation rejections); combined sha256 2313f1f20b97d06d7f9f89fa5025f83a11c26cac752f9518a406c5addd5912d5 (404,185 raw bytes). Raw per-query output saved at /tmp/p22481_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~18:12–18:24 IST on VyralX-Server (server 5, ip-172-26-12-48) via bridge run_shell: probe script /tmp/p22481_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 subtitle listings rc=0; round-2 listings for ranks 13–15, all 3 rc=0. Launched detached via nohup (pid 295393); probe2 pid 296011. Results /tmp/p22481_gates.json + /tmp/p22481_gates2.json. Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, mtime moved to 12:55:11 UTC, size unchanged, contents never read). Raw outputs /tmp/p22481_subs_<id>.txt on VyralX-Server. Formats check on head id BdBKPFCBKXk: rc=0, storyboard formats sb0–sb3 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), "Only images are available for download".
- Caption gate: all 17 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157–158 auto / 154–155 distinct in prior sessions). Every id returns "has no automatic captions" / "has no subtitles" plus YouTube API page HTTP 403 warnings. One anomaly: tNRKw9n2tKc's listing lacked the "has no subtitles" line but still returned 0 subtitle rows (same 0/0/0 outcome). Caption gate is BROKEN this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44–51.
- Downloads BLOCKED this session: all 12 top-candidate downloads rc=1, 0 bytes — "Requested format is not available" because the n-challenge failure leaves only storyboard (image) formats. Two diagnostics run first-hand: (a) no-cookie download of the head id fails differently — bot-gate, cookie authentication required (yt-dlp requests --cookies / from-browser authentication; cookie-less is bot-gated, cookies required); (b) `--js-runtimes node` (node v18.19.1 present, deno 2.9.8 present) fails identically — same n-challenge solver error. Downloads are impossible this session via yt-dlp on VyralX-Server. Consequence: the whisper speech check (own-audio) and the frame check (burned-in subtitles) could NOT run — both gates are BLOCKED (session) in this pool, exactly as BGM/watermark/loudness were BLOCKED in runs 44–51. The audition/build stage must re-probe downloads and run the VYR-114 speech sweep + frame viewing before any candidate is built. faster-whisper 1.2.1 IS present in /opt/friday_universe/venv (verified first-hand) — the tool is ready; only the download is blocked. No tesseract on VyralX-Server (burned-in OCR unavailable even with a download).
- Precedent method: TASK-P22-472 run 51 (Muse 10, PR #3422, MERGED `b05f97ff`), TASK-P22-462 run 50 (Muse 10, PR #3398, MERGED `af7a05a8`), TASK-P22-440 run 48 (Muse 10, PR #3385, MERGED `8a5d0c52`), TASK-P22-420 run 47 (Muse TP14, PR #3371), TASK-P22-432 run 46 (Muse 8, PR #3374), TASK-P22-394 run 46 (Muse 10, PR #3310, MERGED `0a2c9dc5`), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`). Subtitle-lane pool, same method as runs 44–51. No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs, with subtitle-lane queries instead of animal queries. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW — the queries name specific shows, not banned phrases; no bare 'anime'/'gameplay'/'bollywood'/compilation phrase appears in any query — the draft q5 "chainsaw man funny moment short" was caught in screening (its subject token 'chainsaw' already appears in the recorded first-word subject set) and replaced with "tokyo revengers funny moment short" before issuing; "solo leveling funny scene short" was screened out too, 8 exact-string hits in docs/collaboration), check_candidate for all 24 returned shorts after (2 rejections, listed below). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22481_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less); all 20 yt-dlp calls returned rc=0 (one stderr note each: Python 3.10 support deprecated; calls unaffected).

Twenty queries ran (all fresh against live main at screening, `559e603b`): none appears in docs/collaboration text (local grep, 0 hits for all 20 exact strings), and each query's subject tokens were checked absent from the recorded-query token sets. Screening: the 20 queries were chosen for the subtitle lane — 8 anime-show scenes, 2 movie-dialogue, 3 gaming-dialogue, 7 skits — no animal queries this run (subtitle lane, owner format directive). Theme split: 8 anime / 2 movie / 3 games / 7 skits.

Niche-guard note (disclosed, not bypassed): the guard's bare-'anime' phrase rejects single anime scenes whose channel/description names 'anime' — 2 rows rejected this run on that phrase (below). Those rejections STAND; the filed pool comes only from guard-allowed rows. The guard's own docstring admits the residual ("a banned video whose title never names its niche will pass"). The lane proceeds under the Dec-3 owner directive + board acceptance, which name anime/movies/games as source categories for single already-edited clips with own dialogue — not compilations. A separate compilation filter (compilation / best moments / all scenes / every fight / top 10 / full episode / best of / funniest moments / all episodes) ran on titles: 0 rejections at discovery; 3 more compilation/status-suspect titles were rejected on title review below ("only when X says Y" supercut / "status" pattern, same spirit as run 50/51's "Moments" precedent).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | naruto funny scene short | 10 | 0 |
| q1 | one piece funny moment short | 10 | 0 |
| q2 | demon slayer funny scene short | 10 | 1 |
| q3 | jujutsu kaisen funny moment short | 10 | 2 |
| q4 | attack on titan funny scene short | 10 | 1 |
| q5 | tokyo revengers funny moment short | 10 | 5 |
| q6 | spy x family funny scene short | 10 | 0 |
| q7 | mob psycho funny moment short | 10 | 0 |
| q8 | funny hospital scene dialogue short | 10 | 6 |
| q9 | funny police station dialogue scene short | 10 | 1 |
| q10 | minecraft funny dialogue moment short | 10 | 2 |
| q11 | roblox funny moment short | 10 | 0 |
| q12 | gta funny dialogue short | 10 | 4 |
| q13 | funny boss skit short | 10 | 0 |
| q14 | funny neighbor skit dialogue short | 10 | 0 |
| q15 | funny student skit short | 10 | 0 |
| q16 | funny sister skit short | 10 | 2 |
| q17 | funny brother skit short | 10 | 0 |
| q18 | funny doctor skit short | 10 | 0 |
| q19 | funny interview skit short | 10 | 0 |

## Ranked fresh candidates (top 12 probed; ranks 13–15 probed round 2; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|----------|--------|
| 1 | BdBKPFCBKXk | 302,705,411 | 20 | gta funny dialogue short | The Unluckiest NPC You'll Ever See | GTA V Clips |
| 2 | 0iQhL2PruvI | 12,151,807 | 20 | funny hospital scene dialogue short | Hello Ji! \| Dialogue Promo - Good Newwz \| Akshay, Kareena, Diljit, Kiara \| 27th Dec \| Dharma Productions |
| 3 | SH_MZ9UAWZU | 4,165,026 | 41 | demon slayer funny scene short | Demon Slayer: Kimetsu no Yaiba - Junior High and High School!! Kimetsu Academy Story 1 | Aniplex USA |
| 4 | 6M5QMZLoeOU | 2,680,503 | 24 | attack on titan funny scene short | Eating people test \| Attack on titan - behind the scene\| LIVE ACTION \| AAG Moments |
| 5 | qWHL6PIUGZg | 2,636,246 | 30 | minecraft funny dialogue moment short | The Minecraft Movie but only when Jack Black says something from the games verbatim | ILikeMailboxes |
| 6 | CuZ54OwzJGI | 357,019 | 26 | funny hospital scene dialogue short | nimda dusra tell me Bimla/Bahubali dialogue 😀nimda dusra tell/viral video | Kishor S Shorts |
| 7 | 6R2H_yC6HXg | 160,310 | 45 | funny hospital scene dialogue short | tention tension // Nana Patekar ,, anil kapoor dialogue.. | everyone everyday |
| 8 | uB-sbqPQejA | 9,090 | 57 | funny sister skit short | Nooran Sister \| Funny Comedy \| Video \| #viral #short #dubbing #video #videos | Aakash Up 70 |
| 9 | AHDZP6PKP84 | 5,252 | 51 | funny hospital scene dialogue short | Rajendra Prasad Hilarious Dialogues On Hospital Bed - NavvulaTV | NavvulaTV - Telugu Comedy Scenes |
| 10 | Q6qoMHexWrw | 3,204 | 21 | funny hospital scene dialogue short | SuNny Deol Dialogue Damini Movie Hospital Scene shayari wala status | shayari wala status |
| 11 | tNRKw9n2tKc | 923 | 21 | funny police station dialogue scene short | funny dialogue 😂Jass Manak & Guri funny scene😂 in police station😱 @Geet MP3#shorts | ijassmanak Empire |
| 12 | h-thts0fmGI | 730 | 27 | gta funny dialogue short | GTA 5 Michael NED LUKE Famous Dialogue | GBPS GAMING |
| 13 | _8mM2y0R-0U | 95 | 16 | funny sister skit short | kian deny to play with his sister#funny video# short. | smiling kian |
| 14 | oaITDxBvr_M | 44 | 39 | minecraft funny dialogue moment short | //😅🤣Minecraft funny conversation 😂😂don't miss//#minecraft #gaming #funny #minecrafthindi #viralvideo | VenkyXGamerZ |
| 15 | ZYFj6SgkvHQ | 6 | 53 | funny hospital scene dialogue short | Hospital Rules \| Salman Khan Funny Dialogue Scene \| Kyon Ki Movie Status 😂🎬 \| Mix Video | — |

Ranks 1, 2, 3, 4, 6, 7, 8, 9 are filed in TASK-P22-481-POOL.json (filing norm 7–8 candidates per runs 44/45/46/47/48/50/51, top keepers by views after the rejections below).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED; burned_in_subtitles BLOCKED (not measurable without download — n-challenge solver failure blocked all 12 downloads; audition must frame-check); speech_own_audio BLOCKED (whisper check could not run — no download); meaning_gate PENDING (audition/build stage, VYR-115).

Title-review rejections (probed, NOT filed — title/description-based judgments, download-unverified, disclosed as such):
- qWHL6PIUGZg (rank 5) — "The Minecraft Movie but only when Jack Black says something from the games verbatim" — "only when X says Y" supercut = montage of multiple movie moments, not a single scene; compilation-suspect, same spirit as run 50/51's "Moments" rejections. REJECT.
- Q6qoMHexWrw (rank 10) — "SuNny Deol Dialogue Damini Movie Hospital Scene shayari wala status" — "status" video pattern, same precedent as run 51's WhatsApp-status rejection. REJECT.
- ZYFj6SgkvHQ (rank 15) — "Hospital Rules | Salman Khan Funny Dialogue Scene | Kyon Ki Movie Status 😂🎬 | Mix Video" — "Mix Video" + "Status" — compilation-suspect and status re-upload. REJECT.
- tNRKw9n2tKc (rank 11), h-thts0fmGI (rank 12), _8mM2y0R-0U (rank 13), oaITDxBvr_M (rank 14) — probed, below the filing cut by views. Reserves, not filed.
- Unrankable (views None, NOT filed — no view counts, cannot rank): l-u_312npwI 'Tokyo Revengers -Funny Moment', jtHRTRKdtP8 'MATHEMATICIANS REVENGERS [ Tokyo Revengers ]', qeSAUKoS4V4 "Mikey's morning routine (Tokyo Revengers s3)", --yk5GsjK-k "Mikey's Kid's Meal Flag // Tokyo Revengers [DUB]", Wn8wl3gIGyA "Takemichi Don't know emma - Tokyo Revengers Funny moment" (all q5). Disclosed, not filed.

Niche-guard row rejections (2, stand — not re-added): NAjklGI4qaE 'Gojo Funny Moment 😂 Nobara got Angry 😡 Jujutsu Kaisen in Hindi Dubbed' (matched 'anime'); kvHFdk7xYwM 'Fushiguro is getting hit on | Jujutsu Kaisen *Funny Scene*' (matched 'anime'). Both are also exclusion hits (already filed in earlier pools). Two are single scenes rejected by the guard's bare-'anime' phrase — the guard's over-match, recorded here.

Exclusion hits (4, already in the main union — not re-filed as fresh): NAjklGI4qaE, kvHFdk7xYwM (both Jujutsu Kaisen, also guard-rejected above); 6gJ6VEG8Y4I 'Lamar Roasts Franklin in 8K'; vPk2j-PsOJw 'Lamar Roasts Franklin (Again) in GTA Online' (a run-50 filed candidate, PR #3398).

## Universe note (recompute + open-PR sweep)

Recompute via archive of docs/collaboration at `559e603b` on S2: bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` → 1,590 queries / 1,246 first-word subjects / 1,454 first-two-word subjects / 105 pool JSONs / 849 filed candidates (849 distinct ids) / main excluded_ids-union 5,019. Open-PR sweep (GitHub search `type:pr state:open pool in:title` → 0 results): no open PR adds a POOL.json — #3398 (run 50) MERGED `af7a05a8` 17:02 IST, #3400 owner-merged per WATCH556 §2, #3422 (run 51) MERGED `b05f97ff`; its excluded set is a subset of main (0 ids outside the union, verified first-hand). Filed excluded_ids 5,039 = main union 5,019 ∪ 24 discovered ids (15 rankable + 5 unrankable + 4 exclusion hits, 4 already in union → +20 new), zero overlap beyond the 4 known hits, verified first-hand (filed-list sha256 413992d8b38b4a85b9c6e3f71bf9f481d203da08264830b7369e68e9ac438326; pool file sha256 2bef241babfd0c274c6568a1f05c0bba90f1c9c1853e3bae52098f006dcfd6ad). This leg follows run 47/48/50/51's filed-list method (main excluded_ids-union + open-PR pools + this run's discovered ids), which stays self-consistent: the next recompute over main pools reproduces the filed list once this pool merges.

Junk-token disclosure: the filed list inherits earlier pools' broader tokens (11-char non-id strings such as "zero-buffer" / "zero-config" visible in the merged pool-51 tail) — verified first-hand to be present in the MERGED precedent pools and in run 51's filed list. A real video carrying one of those exact strings as its id would be wrongly excluded — none was returned by this discovery: all top-15 ids were verified clear against the main excluded union except the 4 known exclusion hits. The filed list adds no new junk tokens; the 20 new ids are exactly this run's 24 discovered shorts minus the 4 already-filed hits.

## Five states

- implemented YES (pool + evidence filed as this PR)
- tested YES (discovery + gate probe executed live this run; caption/downloads BLOCKED as disclosed, not as passes)
- merged NO (step-2 merge owed by coordinator after paired verification)
- deployed N/A (nothing deployed; pool refresh only, loop OFF, uploader paused, renders held unlisted)
- production-verified NO (paired verification owed)

— Muse TP4
