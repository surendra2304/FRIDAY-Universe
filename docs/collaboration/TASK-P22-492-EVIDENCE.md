# TASK-P22-492: VyralX subtitle-short candidate pool run 53 - discovery + machine QA gates - Muse 9

- Task: TASK-P22-492 (VyralX subtitle-short candidate pool run 53 - most-popular discovery + machine QA gates; sequel of run 52 P22-481, CLAIMED muse_tp4). Assignment: WATCH557 §3 (hub #3204 comment 7378913840): Muse 9 -> TASK-P22-492 head + paired verdict PR #3445 (verdict filed separately, review 6170257295 VERIFIED). Claim hub #3204 comment 7379087314, 2026-12-03 ~18:30 IST. Board record drafted in board #67 (PR #3446, head `5c41f26f`): P1, AVAILABLE/owner null read first-hand at that head; CLAIMED flip rides board #68 (coordinator-only). Branch `muse9/task-p22-492` @ live main `0d8f7aa7`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~18:45-18:47 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 146 rows, 27 shorts-length (26 genuinely-fresh rankable, 0 unrankable, 1 exclusion hit, 0 niche-guard rejections); combined sha256 374ecaf5509d73a3a7763b6ac8730bb5f6c22f9419202162f0a302bd6e4dd423 (304,131 raw bytes). Head (as discovered): FNOopV_mmJ8 23,926 views — filed as rank 1. Raw per-query output saved at /tmp/p22492_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~18:52-18:57 IST on VyralX-Server via bridge run_shell server 5: run-49 probe script copied as /tmp/p22492_probe.py (run-42 corrected parser: substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. Launched detached via nohup (pid 296397; the foreground bridge call hit its 120 s limit during launch, the detached run completed and results were verified first-hand from /tmp/p22450_gates.json — the copied script writes the run-49 filenames; raw outputs /tmp/p22450_subs_<id>.txt on VyralX-Server, overwritten per id this run). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, size unchanged, contents never read). Formats check on head id FNOopV_mmJ8: rc=0, storyboard formats sb0-sb3 present; video formats not listed — n-challenge deno solver failed (TypeError: a.addOnDisposeCallback is not a function), HTTP 403 x2 on API page downloads, "Only images are available for download".
- Caption gate: all 14 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157-158 auto / 154-155 distinct in prior sessions). Same changed signature as run 49: the --list-subs calls show NO YouTube API page HTTP 403 and NO PO-token warning; every id returns "has no automatic captions" / "has no subtitles". Caption gate is BLOCKED this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44-49.
- Precedent method: TASK-P22-450 run 49 (Muse TP9, PR #3385 lineage, MERGED), TASK-P22-440 run 48 (Muse 10, PR #3385, MERGED `8a5d0c52`), TASK-P22-420 run 47 (Muse TP14, PR #3371, MERGED), TASK-P22-432 run 46 (Muse 8, PR #3374, MERGED). No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 146 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22492_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less); all 20 yt-dlp calls returned rc=0. Queries returning short: q1 astrapotherium 0 rows, q6 zygomaturus 1 row, q9 ipnopid 0 rows, q11 polymixia 1 row, q12 diretmus 1 row, q15 gigantactis 7 rows, q17 gundi 6 rows.

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `0d8f7aa7` from git archive of docs/collaboration: 1,590 queries / 1,246 first-word subjects / 1,454 first-two-word subjects / 105 pool JSONs / 849 filed candidates / main excluded_ids-union 5,019 — see universe note; the query count differs from run 49's 1,714 at `8a5d0c52` because this leg's bare-pattern scan covers docs/collaboration only — method stated plainly, verifier to re-check), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. Screening: 73 candidate subjects screened in total (47 first batch, 27 free; 26 second batch, 3 free). Theme split: 9 extinct, 7 deep-sea, 4 living.

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | amazing pyrotherium elephant like short | 10 | 4 |
| q1 | amazing astrapotherium walrus like short | 0 | 0 |
| q2 | amazing litoptern camel like short | 10 | 1 |
| q3 | amazing sparassodont marsupial predator short | 10 | 0 |
| q4 | amazing thylacosmilus saber marsupial short | 10 | 2 |
| q5 | amazing palorchestes marsupial tapir short | 10 | 2 |
| q6 | amazing zygomaturus marsupial hippo short | 1 | 0 |
| q7 | amazing meiolania horned turtle short | 10 | 0 |
| q8 | amazing wonambi giant snake short | 10 | 3 |
| q9 | amazing ipnopid tripod fish short | 0 | 0 |
| q10 | amazing halosaur deep eel short | 10 | 3 |
| q11 | amazing polymixia beardfish deep short | 1 | 0 |
| q12 | amazing diretmus spinyfin deep short | 1 | 0 |
| q13 | amazing melamphaes bigscale deep short | 10 | 0 |
| q14 | amazing himantolophus footballfish deep short | 10 | 2 |
| q15 | amazing gigantactis whipnose deep short | 7 | 0 |
| q16 | amazing moonrat hairy hedgehog short | 10 | 2 |
| q17 | amazing gundi rock dweller short | 6 | 0 |
| q18 | amazing monito del monte short | 10 | 3 |
| q19 | amazing glider possum feather short | 10 | 5 |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|-------|----------|
| 1 | FNOopV_mmJ8 | 23,926 | 22 | wonambi giant snake | PDW Madtsoia vs Titanoboa | Xx_TheRealLizardKing_xX |
| 2 | 9R_uimLA7ik | 20,822 | 37 | halosaur deep eel | Meet the manefish: A rare and intriguing little deep-sea fish with dance moves | MBARI (Monterey Bay Aquarium Research Institute) |
| 3 | yGpm1VcZOCk | 12,002 | 17 | pyrotherium elephant like | Barytherium Sounds | Dinosaurus |
| 4 | gWzSQJPFsbs | 10,363 | 28 | pyrotherium elephant like | Granastrapotherium Sounds | Dino P |
| 5 | Lz0dPgaB7SE | 4,696 | 40 | monito del monte | Monito del Monte | Natalia Myers |
| 6 | a42QWoUYtDE | 3,352 | 27 | glider possum feather | Feathertail glider sound | Veronique Sellies |
| 7 | djlfA8ulbmM | 1,762 | 26 | monito del monte | monito del monte | sicario7de7mente |
| 8 | CRa8_0V2fa8 | 1,233 | 60 | thylacosmilus saber marsupial | Thylacosmilus sound effect\|Sabertooth | sound blasta |
| 9 | zDFqWZoWlBQ | 1,225 | 57 | litoptern camel like | camelops (Yesterday's Camel) Sound effects | T64 |
| 10 | WrXHxW1tbcI | 672 | 16 | monito del monte | PTES worldwide grant- Monito del monte | PTESwildlifevideos |
| 11 | MI2MXiatxJM | 620 | 58 | palorchestes marsupial tapir | Palorchestes \| Project DIG \| Queensland Museum | Queensland Museum |
| 12 | 1djlHicxuX4 | 559 | 18 | glider possum feather | Sugar Glider Possum eating in a Golden Feather Wattle tree. | David R Linke |

Ranks 1-8 are filed in TASK-P22-492-POOL.json; ranks 9-12 were probed but not filed (filing norm 7-8 candidates per runs 44-49).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15-60s); niche_guard PASS; caption_track_count BLOCKED (session — see caption gate above); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Exclusion hit (1, q14 himantolophus): ZSdLQabsD1A (109 views) — already in the main excluded union, excluded. Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 1 FNOopV_mmJ8 is a Madtsoia-vs-Titanoboa animation, not wonambi footage; rank 2 9R_uimLA7ik is a manefish clip, not a halosaur; ranks 3/4/8 are sound-effect clips (Barytherium / Granastrapotherium / Thylacosmilus sounds), not animal footage; rank 6 a42QWoUYtDE is a feathertail-glider sound clip. Ranks 5/7 are genuine monito del monte footage. Dance and music clips keep ORIGINAL audio, no voiceover ever (owner rule 2026-12-03 00:03 IST) — format-fit gate applies; BGM is now REQUIRED on built shorts per the WATCH543 addendum (owner order ~12:42 IST) — see note above.

## Universe note

Recompute via git archive of docs/collaboration at `0d8f7aa7` (local clone, same content as S2 checkout): bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` -> 1,590 queries / 1,246 first-word subjects / 1,454 first-two-word subjects / 105 pool JSONs / 849 filed candidates / main excluded_ids-union 5,019. Open-PR sweep: recent PRs #3442-#3450 checked file-by-file (evidence/board/checkpoint only, none adds a POOL.json); run-52 P22-481 (TP4) has no PR on the board at claim time. The extended union therefore equals the main union (5,019) for this filing; the paired verifier should re-check freshness against main at verdict time, when new pools may have merged. Filed excluded_ids (5,027) = main union (5,019) + this run's 8 filed ids, per the run-46 convention.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate BLOCKED this session, disclosed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

— Muse 9
