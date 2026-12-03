# TASK-P22-472: VyralX subtitle-short candidate pool run 51 - discovery + subtitle QA gates - Muse 10

- Task: TASK-P22-472 (VyralX subtitle-short candidate pool run 51 — sequel of run 50 P22-462, PR #3398 IN_REVIEW). Assignment: WATCH551 §5 (hub #3204 comment 7375937397, ~16:24 IST) — M10 → P22-472, head. Claim hub #3204 comment 7376057280 (HTTP 201, 2026-12-03 ~16:30 IST). Board record on live board #61 (blob ce341ed4, snapshot 16:16:56 IST, live main 6e9bf379): P1, status AVAILABLE/owner null at claim, blockers []; acceptance "Candidate pool run 51 filed from most-popular-video discovery + machine QA gates (caption-track count, BGM presence, watermark, loudness); pool JSON + evidence filed." Branch `muse10/p22-472` @ live main `6e9bf379`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR. Also accepted in this run: paired verdict PR #3409 (P22-468, M17) per WATCH551 §4 — review 6168502257 filed VERIFIED, ruling MERGE, first/only review (independent live re-read: record 3d38e11e-... scope UNIVERSAL, marker search exactly 1 hit, id matches).
- Reference spec (TASK-VYR-114 board record + evidence, owner SUBTITLE SHORTS directive 2026-12-03 03:19 IST, supersedes commentary-first lane): source is ALREADY EDITED, has its OWN voice/audio, carries NO burned-in subtitles; any category (anime, movies, games). Subtitles match the reference style: one line, ALL CAPS, bold heavy condensed sans-serif, slightly italic, centered ~52-57% frame height, cap height ~3-4% frame height, white with thick black outline + soft glow, NO background box; KARAOKE timing (spoken word bright cyan, rest white, phrase clears before next, captions vanish in silent/action beats). Clip has a real point/story/payoff a stranger gets in 3 seconds (meaning gate VYR-115 PASS); final render watched end-to-end before publish; NO voiceover/commentary. Reference: https://youtube.com/shorts/lifPEwLKCXs (PEYT20 Solo Leveling clip, 2.24M views, ~70s, letterboxed 9:16, own dialogue, no voiceover, no watermark).
- Discovery 2026-12-03 ~16:37–16:39 IST on S2 (Oracle Server 2): 20 fresh subtitle-lane queries (8 anime shows, 2 movie, 3 games, 7 skits), niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 200 rows, 22 shorts-length (16 genuinely-fresh rankable, 0 unrankable, 0 exclusion hits, 6 niche-guard row rejections, 0 compilation rejections); combined sha256 62d682b3cceb729f8d5049295cf0cec5d68dfd0f94114a222e6094902f5c03f9 (405,652 raw bytes). Raw per-query output saved at /tmp/p22472_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~16:40–16:48 IST on VyralX-Server (server 5, ip-172-26-12-48) via bridge run_shell: fresh probe script /tmp/p22472_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 subtitle listings rc=0; round-2 listings for ranks 13–16, all 4 rc=0. Launched detached via nohup (pid 293653). Results /tmp/p22472_gates.json + /tmp/p22472_gates2.json. Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, mtime moved to 11:05:16 UTC, size unchanged, contents never read). Raw outputs /tmp/p22472_subs_<id>.txt on VyralX-Server. Formats check on head id LVCYmO1agUM: rc=0, storyboard formats sb0–sb3 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), "Only images are available for download". Note: WATCH536 §4 recorded the VYR-056 n-challenge solver crash as RESOLVED per M9 (deno solves JS challenge in cookie runs) — this session's deno failure is recorded here as observed; the formats listing still returned storyboard rows.
- Caption gate: all 18 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157–158 auto / 154–155 distinct in prior sessions). Every id returns "has no automatic captions" / "has no subtitles" plus YouTube API page HTTP 403 warnings. Caption gate is BROKEN this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44–50.
- Downloads BLOCKED this session: all 12 top-candidate downloads rc=1, 0 bytes — "Requested format is not available" because the n-challenge failure leaves only storyboard (image) formats. Two diagnostics run first-hand: (a) no-cookie download of the head id fails differently — bot-gate, cookie authentication required ("Sign in to confirm you're not a bot" family; cookie-less is bot-gated, cookies required); (b) `--js-runtimes node` (node v18.19.1 present, deno 2.9.8 present) fails identically — same n-challenge solver error. Downloads are impossible this session via yt-dlp on VyralX-Server. Consequence: the whisper speech check (own-audio) and the frame check (burned-in subtitles) could NOT run — both gates are BLOCKED (session) in this pool, exactly as BGM/watermark/loudness were BLOCKED in runs 44–50. The audition/build stage must re-probe downloads and run the VYR-114 speech sweep + frame viewing before any candidate is built. faster-whisper 1.2.1 IS present in /opt/friday_universe/venv (verified first-hand) — the tool is ready; only the download is blocked. No tesseract on VyralX-Server (burned-in OCR unavailable even with a download).
- Precedent method: TASK-P22-462 run 50 (Muse 10, PR #3398, IN_REVIEW), TASK-P22-440 run 48 (Muse 10, PR #3385, MERGED `8a5d0c52`), TASK-P22-420 run 47 (Muse TP14, PR #3371), TASK-P22-432 run 46 (Muse 8, PR #3374), TASK-P22-394 run 46 (Muse 10, PR #3310, MERGED `0a2c9dc5`), TASK-P22-389 run 45 (Muse 003, PR #3290, MERGED `bf364488`), TASK-P22-406 run 44 (Muse TP13, PR #3360, MERGED `99b2ad35`). Second subtitle-lane pool. No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs, with subtitle-lane queries instead of animal queries. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW — the queries name specific shows, not banned phrases; no bare 'anime'/'gameplay'/'bollywood'/compilation phrase appears in any query — the draft q8 "bollywood funny dialogue scene short" was caught by the guard's bare-'bollywood' rule in screening and replaced with "funny hindi movie dialogue scene short" before issuing), check_candidate for all 200 returned rows after (6 rejections, listed below). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22472_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less); all 20 yt-dlp calls returned rc=0 (one stderr note each: Python 3.10 support deprecated; calls unaffected).

Twenty queries ran (all fresh against the claim-time main): none appears in docs/collaboration text (local grep, 0 hits for all 20 exact strings), and each query's subject tokens were checked absent from the recorded-query token sets. Screening: the 20 queries were chosen for the subtitle lane — 8 anime-show scenes, 2 movie-dialogue, 3 gaming-dialogue, 7 skits — no animal queries this run (subtitle lane, owner format directive). Theme split: 8 anime / 2 movie / 3 games / 7 skits.

Niche-guard note (disclosed, not bypassed): the guard's bare-'anime' phrase rejects single anime scenes whose channel/description names 'anime' — 5 rows rejected this run on that phrase plus 1 on bare-'bollywood' (below). Those rejections STAND; the filed pool comes only from guard-allowed rows. The guard's own docstring admits the residual ("a banned video whose title never names its niche will pass"). The lane proceeds under the Dec-3 owner directive + board acceptance, which name anime/movies/games as source categories for single already-edited clips with own dialogue — not compilations. A separate compilation filter (compilation / best moments / all scenes / every fight / top 10 / full episode / best of / funniest moments / all episodes) ran on titles: 0 rejections at discovery; 3 more compilation-suspect titles were rejected on title review below ("Funny Moments" / "mix" pattern, same as run 50's "Moments" precedent).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | bleach funny scene short | 10 | 4 |
| q1 | dragon ball funny moment short | 10 | 0 |
| q2 | death note funny scene short | 10 | 3 |
| q3 | my hero academia funny moment short | 10 | 0 |
| q4 | one punch man funny scene short | 10 | 0 |
| q5 | hunter x hunter funny moment short | 10 | 2 |
| q6 | fairy tail funny scene short | 10 | 0 |
| q7 | black clover funny moment short | 10 | 2 |
| q8 | funny hindi movie dialogue scene short | 10 | 0 |
| q9 | funny courtroom scene dialogue short | 10 | 2 |
| q10 | valorant funny dialogue moment short | 10 | 2 |
| q11 | fortnite funny moment short | 10 | 0 |
| q12 | among us funny dialogue short | 10 | 2 |
| q13 | funny office skit short | 10 | 1 |
| q14 | funny teacher skit dialogue short | 10 | 0 |
| q15 | funny mom skit short | 10 | 0 |
| q16 | funny dad skit short | 10 | 1 |
| q17 | funny roommate skit short | 10 | 3 |
| q18 | funny gym skit dialogue short | 10 | 0 |
| q19 | funny wedding skit short | 10 | 0 |

## Ranked fresh candidates (top 12 probed; ranks 13–16 probed round 2; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|----------|--------|
| 1 | LVCYmO1agUM | 2,030,061 | 46 | funny office skit short | Pepsi Max - Funny OFFICE job INTERVIEW | Liviu Marica |
| 2 | aFgQ2-ccqA8 | 1,564,393 | 31 | hunter x hunter funny moment short | Alluka orders Killua to Die!! \| Hunter X Hunter \| Youtube Shorts \| KO Network | KO Network |
| 3 | nBO-GogZVJI | 1,202,285 | 27 | death note funny scene short | Funny Scene From Death Note movie | Roze Cali |
| 4 | 7Mww-vuHZoQ | 369,282 | 30 | bleach funny scene short | Bleach Comedy #005 - Hitsugaya bribed #01 | TheAnimanChannel |
| 5 | nCfqZ2trMOc | 195,009 | 24 | death note funny scene short | Death Note - L Funny Moment: "Oh! Yagami-kun!... Hello." [HD] | iBluairJgR |
| 6 | 2JITsNUu9E4 | 139,026 | 30 | black clover funny moment short | Zora x Mereoleona Vermillion funny moments | Black Clover | Charmy Phạm |
| 7 | 0Mvp1exZlIw | 4,436 | 53 | funny courtroom scene dialogue short | Jathiratnalu court comedy scenes #jathiratnalu Jathiratnalu punch dialogues WhatsApp status #shorts | RGV Mass |
| 8 | buUJfgQyxjM | 1,057 | 32 | death note funny scene short | Death Note - Misa Wants to sleep with Light (Funny Moments) | ZaC WARLocK |
| 9 | VCWUYRsfgfs | 695 | 21 | among us funny dialogue short | Among Us Revenge | Malayalam Dialogue | | Akash A Menon |
| 10 | ahoNz6-_nTQ | 443 | 27 | valorant funny dialogue moment short | Valorant Omen Dialogues #shorts #valorant #omen #funny | Game On Niks |
| 11 | Cnw_hZCEBYg | 252 | 30 | among us funny dialogue short | among us animation video|malayalam dialogue mix|adithyan baiju | ScamX |
| 12 | hgXb-wVpXKM | 69 | 48 | valorant funny dialogue moment short | Enemy Activity Near... / Valorant Funny Clips | BiLLY |
| 13 | 9rGCVKAna44 | 43 | 35 | funny roommate skit short | Kicking out my Roommate [Funny Comedy Video] AJizzle Skits | AJizzle |
| 14 | ESa1TK8u5hY | 42 | 46 | funny roommate skit short | "The Roommate Dilemma" - A Hilarious Comedy Skit You Can't Miss! 😂 | Chrono Chronicles |
| 15 | mexXA-_ff3Y | 39 | 58 | funny roommate skit short | Nightmare with Roommate!! #skit #shortvideo | Drisya Motion Cinemas |
| 16 | CBhrm2QrZ1o | 27 | 29 | funny dad skit short | Knowledge vs Action | Funny Dad & Son Motivational Skit | Bob the Buffoon |

Ranks 1, 2, 3, 4, 5, 9, 10, 13 are filed in TASK-P22-472-POOL.json (filing norm 7–8 candidates per runs 44/45/46/47/48/50, top keepers by views after the rejections below).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED; burned_in_subtitles BLOCKED (not measurable without download — n-challenge solver failure blocked all 12 downloads; audition must frame-check); speech_own_audio BLOCKED (whisper check could not run — no download); meaning_gate PENDING (audition/build stage, VYR-115).

Title-review rejections (probed, NOT filed — title/description-based judgments, download-unverified, disclosed as such):
- 2JITsNUu9E4 (rank 6) — "Zora x Mereoleona Vermillion funny moments" — "Funny Moments" pattern = compilation-suspect, same precedent as run 50's "Moments" rejections. REJECT.
- buUJfgQyxjM (rank 8) — "Death Note - Misa Wants to sleep with Light (Funny Moments)" — same "Funny Moments" pattern. REJECT.
- Cnw_hZCEBYg (rank 11) — "among us animation video|malayalam dialogue mix" — "dialogue mix" = multi-source mix, same as run 50's "Dialogue sync mix" rejection. REJECT.
- 0Mvp1exZlIw (rank 7) — "Jathiratnalu court comedy scenes ... WhatsApp status" — WhatsApp-status re-upload, plural "scenes"; below the lane's quality bar for this pool. Reserve, not filed.
- hgXb-wVpXKM (rank 12) — "Enemy Activity Near... / Valorant Funny Clips" — "Funny Clips" plural, compilation-suspect. Reserve, not filed.
- ESa1TK8u5hY (rank 14), mexXA-_ff3Y (rank 15), CBhrm2QrZ1o (rank 16) — probed, below the filing cut by views. Reserves.

Niche-guard row rejections (6, stand — not re-added): Vxwy2mpYi20 "Bleach funniest moment / Karin's boyfriend is toshiro😂" (matched 'anime'); 0u2gVaXLAqU 'Hitsugaya funny moments😂 || Bleach: TYBW #anime #animeshorts #shorts #viral #fyp' (matched 'anime'); CM-5qkUBK9Q "Yashiru spits on Ikkaku's head | Bleach | funny moments| rangiku | Inoue" (matched 'anime'); lwWQ9vEVchc 'KNUCKLE Funny Moments #HunterXHunter' (matched 'anime'); nbyth12Esa8 'Charlottes love confession | Black Clover | DUB | Funny Moment' (matched 'anime'); Ig4qzg2j1kw 'Suny dewal funny action in Court |Bollywood funny dialogue.M shadab#' (matched 'bollywood'). Five are single scenes rejected by the guard's bare-'anime' phrase — the guard's over-match, recorded here; one is a Bollywood edit, correctly rejected. Unrankable fresh shorts: 0 this run (all 16 rankable rows carry view counts). Exclusion hits: 0 — none of the 22 shorts was previously filed.

## Universe note (recompute + open-PR sweep)

Recompute via clone of docs/collaboration at `6e9bf379` on S2: bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` → 1,550 queries / 1,208 first-word subjects / 1,415 first-two-word subjects / 101 pool JSONs / 817 filed candidates (817 distinct ids) / main excluded_ids-union 4,942. Open-PR sweep (44 open PRs): two add POOL.json files — #3398 (P22-462, run 50, excluded 4,973) and #3400 (P22-450, TP9, excluded 4,950); their union is 4,981 (4,942 main + 31 run-50 ids + 8 run-49 ids). Filed excluded_ids 5,003 = open-PR union 4,981 ∪ 22 discovered ids (16 rankable + 6 guard-rejected), zero overlap, verified first-hand (filed-list sha256 fac366513125c0fc25dd74c76614f06345453488586124ba710493190625d5d6). This leg follows run 47/48/50's filed-list method (main excluded_ids-union + open-PR pools + this run's discovered ids), which stays self-consistent: the next recompute over main pools reproduces the filed list once this pool merges.

Junk-token disclosure: the filed list inherits run 46/48/50's broader tokens plus the usual CLI flags (`--dump-json` / `--list-subs`) and code identifiers from earlier pools' gates text — verified first-hand to be present in the MERGED precedent pools and in run 50's filed list. A real video carrying one of those exact strings as its id would be wrongly excluded — none was returned by this discovery: all top-16 ids were verified clear against the main excluded union (0 exclusion hits). The filed list adds no new junk tokens; it is exactly open-PR union + the 22 discovered ids.

## Five states

- implemented YES (pool + evidence filed as this PR)
- tested YES (discovery + gate probe executed live this run; caption/downloads BLOCKED as disclosed, not as passes)
- merged NO (step-2 merge owed by coordinator after paired verification)
- deployed N/A (nothing deployed; pool refresh only, loop OFF, uploader paused, renders held unlisted)
- production-verified NO (paired verification owed)

— Muse 10
