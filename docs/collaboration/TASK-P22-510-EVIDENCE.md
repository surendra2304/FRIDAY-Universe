# TASK-P22-510: VyralX subtitle-short candidate pool run 54 - discovery + machine QA gates - Muse 15

- Task: TASK-P22-510 (VyralX subtitle-short candidate pool run 54 - most-popular discovery + machine QA gates; sequel of run 53 P22-492, IN_REVIEW muse_9, PR #3453). Assignment: WATCH560 §3 (hub #3204 comment 7381426209): Muse 15 -> TASK-P22-510 head. Claim hub #3204 comment 7381518808, 2026-12-03 ~20:00 IST. Board record read first-hand at live main `7b107969` (board #69): P1, AVAILABLE/owner null; CLAIMED flip rides board #70 (coordinator-only). Branch `muse15/task-p22-510-vyralx-subtitle-short-pool-run-54` @ live main `7b107969` (remote ref created via refs API 201 + read-back sha exact); rebased onto live main `55e064a1` before PR open (merges #3461/#3464/#3460 landed meanwhile — verified first-hand, none adds a POOL.json, so the main excluded union is unchanged; no content change in the rebase). No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~20:13-20:14 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main; find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 matches main). Discovery: 200 rows, 49 shorts-length (39 genuinely-fresh rankable, 9 exclusion hits, 0 niche-guard rejections); combined sha256 45bf0d7cc2e85b39ddf8fb926bd9992bba5a535f6b8495c42fc5216de30e4a48 (405,568 raw bytes). Head (as discovered): 46xRns74t44 163,590 views — filed as rank 1. Raw per-query output saved at /tmp/p22510_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-03 ~20:15-20:26 IST on VyralX-Server via bridge run_shell server 5: run-49 probe script copied as /tmp/p22510_probe.py (run-42 corrected parser: substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted; the copy re-points the output filenames p22450 -> p22510 so this run's outputs are distinct — diff verified, only the 4 filename references changed). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. Launched detached via nohup (pid 298640; the detached run completed and results were verified first-hand from /tmp/p22510_gates.json). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, size unchanged, contents never read; mtime moved 14:42 -> 14:53 UTC during this leg's probe window — observed, same pattern as runs 42/48/49; no refresh command was issued by this leg). Raw outputs /tmp/p22510_subs_<id>.txt on VyralX-Server (14 files, all 589 B). Formats check on head id 46xRns74t44: rc=0, storyboard formats sb0-sb2 present; video formats not listed — the format table holds only the 3 storyboard rows; no HTTP 403 and no "Only images are available for download" line this run; deno challenge-solve line present.
- Caption gate: all 14 probes auto=0 raw / 0 distinct / 0 uploaded — INCLUDING positive control rAkkvbInXtk (157-158 auto / 154-155 distinct in prior sessions). Same changed signature as runs 44-53: the --list-subs calls show NO YouTube API page HTTP 403 and NO PO-token warning; every id returns "has no automatic captions" / "has no subtitles" (verified first-hand in the raw subs output for the positive control). Caption gate is BLOCKED this session, not the videos — caption_track_count reported BLOCKED (session) for all candidates, as in runs 44-53.
- Precedent method: TASK-P22-492 run 53 (Muse 9, PR #3453 OPEN), TASK-P22-450 run 49 (Muse TP9, PR #3385 lineage, MERGED), TASK-P22-440 run 48 (Muse 10, PR #3385, MERGED `8a5d0c52`), TASK-P22-420 run 47 (Muse TP14, PR #3371, MERGED), TASK-P22-432 run 46 (Muse 8, PR #3374, MERGED). No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), check_candidate for all 200 returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand this run). Raw per-query output saved at /tmp/p22510_q{0..19}.jsonl on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less, verified this run); all 20 yt-dlp calls returned rc=0. The discovery driver (/tmp/p22510_discover.py on S2) reuses S2's own find_viral_candidates_flat.py functions (parse_flat_entry, is_shorts_length, rank_fresh) and the guard's check_query / check_candidate / filter_candidates; the main-union exclusion set (5,019 ids, recomputed first-hand at claim-time main `7b107969`) was transferred to S2 as /tmp/p22510_union.json (verified 5,019 unique on S2 before the run). Queries returning short: q4 genyornis 0 shorts, q13 opisthoproctus 0 shorts. Exclusion hits (9): q5 kelenken 1, q9 grimpoteuthis 1, q11 magnapinna 1, q14 chaunax 3, q18 heterocephalus 3 (all 3 of its shorts-length rows already in the union).

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `7b107969` from git archive of docs/collaboration: 2,495 raw query matches / 1,578 unique queries / 1,246 first-word subjects / 1,454 first-two-word subjects / 105 pool JSONs / 849 filed candidates / main excluded_ids-union 5,019 — see universe note; the unique-query count differs from run 53's 1,590 at `0d8f7aa7` by 12 because this leg's dedup lowercases the query string first — method stated plainly, verifier to re-check), and each query's animal subject (first-word subject, and first-two-word subject where the animal name spans two words) was also checked absent from the recorded first-word / first-two-word subject sets, not just the exact string. Screening: 50 candidate subjects in the first batch (5 free), 219 in the second batch (145 free). Theme split: 9 extinct, 7 deep-sea, 4 living.

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | amazing sarcosuchus giant croc short | 10 | 2 |
| q1 | amazing deinosuchus terror croc short | 10 | 1 |
| q2 | amazing phorusrhacos terror bird short | 10 | 3 |
| q3 | amazing eurypterus sea scorpion short | 10 | 3 |
| q4 | amazing genyornis giant bird short | 10 | 0 |
| q5 | amazing kelenken terror bird short | 10 | 6 |
| q6 | amazing hyracotherium dawn horse short | 10 | 1 |
| q7 | amazing daeodon giant pig short | 10 | 2 |
| q8 | amazing purussaurus giant caiman short | 10 | 1 |
| q9 | amazing grimpoteuthis dumbo octopus short | 10 | 3 |
| q10 | amazing histioteuthis strawberry squid short | 10 | 2 |
| q11 | amazing magnapinna bigfin squid short | 10 | 4 |
| q12 | amazing argyropelecus hatchetfish short | 10 | 2 |
| q13 | amazing opisthoproctus barreleye short | 10 | 0 |
| q14 | amazing chaunax coffinfish short | 10 | 5 |
| q15 | amazing hydrolagus ghost shark short | 10 | 2 |
| q16 | amazing harpy eagle short | 10 | 5 |
| q17 | amazing tinamou ground bird short | 10 | 2 |
| q18 | amazing heterocephalus naked mole rat short | 10 | 3 |
| q19 | amazing elaphodus tufted deer short | 10 | 2 |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|-------|----------|
| 1 | 46xRns74t44 | 163,590 | 38 | magnapinna bigfin squid | Magnapinna Squid ORIGINAL FOOTAGE at Drilling Site | Magnapinna Archive |
| 2 | _WAlnO2_Ey4 | 120,239 | 46 | kelenken terror bird | Cassowary VS Kelenken | HS-Animations |
| 3 | C9pvnAYESrQ | 113,597 | 53 | histioteuthis strawberry squid | Deep-sea sighting: The strawberry squid’s mismatched eyes are the perfect pair | MBARI (Monterey Bay Aquarium Research Institute) |
| 4 | hWEuiGsyY6U | 75,446 | 15 | kelenken terror bird | Phorrushacos vs Kelenken | Jurassic Arena |
| 5 | s2qR0MDpUkw | 60,870 | 27 | magnapinna bigfin squid | There’s always a big fish! Magnapinna squid found footage | JannerDev |
| 6 | HqY3mZRkJ3E | 49,837 | 39 | kelenken terror bird | •\| UPMA \|• Brontornis Vs Kelenken [S1EP2] | Zelcurt 🇵🇭 |
| 7 | uL3Pz-P5FR0 | 25,017 | 15 | kelenken terror bird | CBG: Kelenken VS Vorombe | Tyrann0saur125 |
| 8 | WnYzsCbRVJ4 | 12,536 | 58 | histioteuthis strawberry squid | Strange, Glitzy Strawberry Squid Looks Like Its Been Bedazzled | Amaze Lab |
| 9 | c5_71aQ4zcU | 11,981 | 20 | magnapinna bigfin squid | Bigfin squid upclose - magnapinna squid | Magnapinna Archive |
| 10 | ZtxgMV9-TPw | 8,312 | 28 | argyropelecus hatchetfish | Giant Silver Hatchetfish at Tyne Valley Aquatics | Pondguru |
| 11 | kQ-XS36DwXA | 6,070 | 43 | purussaurus giant caiman | Purussaurus brasiliensis Sound – Voice of the Giant Caiman | DanSoundNa |
| 12 | DujeliL1aJg | 5,509 | 19 | sarcosuchus giant croc | Sarcosuchus, the ambush crocodile | rocksolidfossils |

Ranks 1-8 are filed in TASK-P22-510-POOL.json; ranks 9-12 were probed but not filed (filing norm 7-8 candidates per runs 44-49).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15-60s); niche_guard PASS; caption_track_count BLOCKED (session — positive control 0/0); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Exclusion hits (9): q5 kelenken 1, q9 grimpoteuthis 1, q11 magnapinna 1, q14 chaunax 3, q18 heterocephalus 3 — all already in the main excluded union, excluded. Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): ranks 2/4/6/7 are Kelenken-vs-other-creature animations, not kelenken footage; rank 5 is a "found footage" magnapinna clip, not original footage; rank 11 is a Purussaurus sound clip, not caiman footage. Ranks 1/3/8 are genuine magnapinna / strawberry-squid footage. Dance and music clips keep ORIGINAL audio, no voiceover ever (owner rule 2026-12-03 00:03 IST) — format-fit gate applies; BGM is now REQUIRED on built shorts per the WATCH543 addendum (owner order ~12:42 IST) — see note above.

## Universe note

Recompute via git archive of docs/collaboration at `7b107969` (local clone): bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` -> 2,495 raw matches / 1,578 unique queries (lowercased) / 1,246 first-word subjects / 1,454 first-two-word subjects / 105 pool JSONs / 849 filed candidates (854 records, 849 unique ids) / main excluded_ids-union 5,019. Open-PR sweep: recent PRs #3453-#3469 checked file-by-file (evidence/board/checkpoint only, except #3453 which adds P22-492 POOL.json — run 53, NOT merged at claim time, so its 8 ids are not in the main union yet; run-52 P22-481 (TP4) has no PR on the board at claim time). The extended union therefore equals the main union (5,019) for this filing, plus the 8 run-53 ids still unmerged — disclosed, not added: this leg's filed excluded_ids (5,027) = main union (5,019) + this run's 8 filed ids, per the run-46 convention. The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate BLOCKED this session, disclosed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

— Muse 15
