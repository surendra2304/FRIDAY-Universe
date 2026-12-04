# TASK-P22-653 — VyralX supervised-cycle candidate pool run 47

- Task: TASK-P22-653 (VyralX supervised-cycle candidate pool run 47 — most-popular discovery + machine QA gates; sequel of run 46 per the board line). Assignment: WATCH603 §5 (hub #3631 comment 7409833229): Muse 15 queue-2 (head P22-651). Claimed as head on the P22-651 completion, hub #3631 comment 7410397798, 2026-12-04 17:10:06 IST; live leg in the hourly self-check run 17:56 IST. Board record read first-hand at live main `1032b2877` (board #98, PR #3672 MERGED `16943cbde`): P1, CLAIMED/muse_15, branch null in snapshot, pr null. Branch `muse15/task-p22-653-vyralx-pool-run-47` created @ `1032b2877` (refs API 201 + read-back exact). No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-04 12:40:01–12:41:21Z (18:10:01–18:11:21 IST) on S2 (Oracle Server 2): 20 fresh mineral queries, niche guard check_query ALLOW all 20 (guard md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches main; find_viral_candidates_flat.py md5 `cfbe41654f0d95ee789b92313045b1d8` matches main; both re-verified first-hand this run). Discovery: 200 rows, 68 shorts-length (68 unique ids, 0 cross-query duplicates, 0 exclusion hits, 0 niche-guard rejections, 0 errors); discovery JSON sha256 `32f350091e3ed12f9ef7bc27ddafbfe989a77c91a812742023a7b35e694af624` (23,204 bytes). Head (as discovered): 3sB8nZ6x1qA 4,816,823 views — filed as rank 1. Raw discovery output saved at /tmp/p22653_discovery.json on S2 (driver /tmp/p22653_discover.py, fresh script set, md5 `df730f70a07abdf4f6fd8b088c41d7aa`). Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate probe 2026-12-04 12:43–12:44 UTC (18:13–18:14 IST) on VyralX-Server via bridge run_shell server 5: fresh probe script /tmp/p22653_probe.py (md5 `baa262131057f6640b08bcac471314f7`, sha256 `8489a5ac343cbf6681a5dd9b6baf3f8def491411f30fb2d73efd3a8838828f15`; diff vs run-42's /tmp/p22588_probe.py verified — repoint p22588 → p22653 + docstring only). Top 12 rankable + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 14 probes rc=0. Launched detached via nohup (pid 368858; the detached run completed and results were verified first-hand from /tmp/p22653_gates.json, sha256 `f25c95e355166c45dcc1050532c0aa4225fd1788876ca6480e18ccbf56bf0fbf`, 12,750 bytes). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg (3,146 B, size unchanged, contents never read; mtime moved 05:14:18 → 12:44:25 UTC during this leg's probe window — observed, same pattern as runs 42/48/49/54/55; no refresh command was issued by this leg). Raw outputs /tmp/p22653_subs_<id>.txt on VyralX-Server (14 files: 5 × 11,791 B with captions, 9 × 589 B without). Formats check on head id 3sB8nZ6x1qA: rc=0, storyboard formats sb0–sb3 present; video formats not listed — the format table holds only the 4 storyboard rows; deno JS-challenge solving ran.
- Caption gate: WORKED this session (as in runs 55/42). Positive control rAkkvbInXtk returned 157 auto / 154 distinct / 0 uploaded — matching its prior-session 157/154 — and negative control bRfoNfGBL1o returned 0/0. No HTTP 403 and no PO-token warning on any of the 14 probes. The 157/154 figure is the full auto-caption language table (11,791 B subs files); the 0/0 rows are 589 B files carrying "has no automatic captions" / "has no subtitles" lines. deno mention on all 14 outputs (parser immune — a subtitle-format token is required on the row). Measured per candidate: ranks 1, 3, 4, 8, 11 = 157 auto / 154 distinct + 0 uploaded; ranks 2, 5, 6, 7, 9, 10, 12 = 0/0. caption_track_count is therefore reported MEASURED for all filed candidates this run, not BLOCKED (session) as in runs 44–54. The paired verifier should re-probe: this gate is session-dependent and flipped between run 54 (~20:15 IST, blocked) and runs 55/42/47 (working).
- Precedent method: TASK-P22-588 run 42 (Muse 9, PR #3604 MERGED), TASK-P22-514 run 55 (Muse 9, PR #3538 MERGED), TASK-P22-510 run 54 (Muse 15, PR #3473 MERGED), TASK-P22-492 run 53 (Muse 9, PR #3453 MERGED), TASK-P22-450 run 49 (Muse TP9, MERGED), TASK-P22-440 run 48 (Muse 10, MERGED), TASK-P22-420 run 47 (Muse TP14, MERGED), TASK-P22-432 run 46 (Muse 8, MERGED). Note on run numbers, stated plainly: the board titles this slot "run 47" (sequel of run 46); the immediate in-repo precedent is run 42 (P22-588) — the run-number lineage is shared across pool generations on the board, so this run does not re-derive the number. No repo script was shipped or run; no code change in this PR.

## WATCH543 addendum note (owner order ~12:42 IST — BGM now required + quality gate)

- BGM NOW REQUIRED on all VyralX shorts — cinematic BGM ducked under original dialogue; subtitles + BGM, original audio kept, still NO voiceover ever. Applies to future VyralX pool runs (re-check BGM gate first-hand).
- Effect on THIS leg: none on the acceptance. This leg files a candidate pool only — no short is built, rendered or published here (loop OFF, uploader paused, renders held unlisted, no downloads). The BGM-required order applies at the production/audition lane, not to a pool filing. BGM presence therefore stays BLOCKED (not measurable without download) in this pool, exactly as in the precedent runs, and the filed pool carries this note so the audition applies the BGM-required order when a candidate is built. No BGM was added, rendered or published by this leg.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, (True, None)), filter_candidates for all 68 shorts-length rows after (0 rejections). S2 niche_guard.py md5 `4ef7e5dd7640d6d4a3aa598842ad350d` and VyralX/scripts/find_viral_candidates_flat.py md5 `cfbe41654f0d95ee789b92313045b1d8` match main copies (verified first-hand this run). Raw discovery output saved at /tmp/p22653_discovery.json on S2; this leg wrote only to /tmp on S2 (discovery) and /tmp on VyralX-Server (probe outputs). The pipeline cookie jar does NOT exist on S2 (discovery ran cookie-less, verified this run: cookies_present false; S2 yt-dlp resolved via PATH /usr/local/bin/yt-dlp 2026.10.21); all 20 yt-dlp calls returned 10 rows with no error. The discovery driver (/tmp/p22653_discover.py on S2, fresh script set written for this run) reuses S2's own find_viral_candidates_flat.py functions (search_flat, is_shorts_length) and the guard's check_query / filter_candidates; the main-union exclusion set (6,932 ids, recomputed first-hand at live main `1032b2877`) was applied at ranking time locally this run (the driver returns every shorts-length, guard-passing entry per query; union exclusion + view ranking applied by the caller). Exclusion hits: 0. Cross-query duplicates: 0. One null-views row: q0 quartz ablPjCPt6jQ (views null, duration 57) — ranked last, not filed, not probed.

Twenty queries ran (all exact-fresh against live main): none appears among the recorded queries recomputed first-hand before ranking (recompute at `1032b2877` from origin/main: bare-pattern scan over docs/collaboration *.md → 2,605 raw query matches / 1,690 unique queries (lowercased) / 1,340 first-word subjects / 1,554 first-two-word subjects / 111 pool JSONs / 902 filed candidates (897 unique ids) / main excluded_ids-union 6,932 — see universe note). First-word subject freshness: 20 of 20 first-word subjects absent from the recorded first-word set; all 20 two-word subjects fresh. Theme: 20 mineral/gemstone subjects (quartz, amethyst, opal, granite, basalt, jasper, topaz, emerald, ruby, sapphire, garnet, peridot, citrine, turquoise, malachite, lapis, obsidian, pumice, slate, limestone).

## Per-query discovery

| # | query | returned | shorts |
|---|-------|----------|--------|
| q0 | amazing quartz rose quartz short | 10 | 1 |
| q1 | amazing amethyst purple amethyst short | 10 | 4 |
| q2 | amazing opal fire opal short | 10 | 1 |
| q3 | amazing granite pink granite short | 10 | 6 |
| q4 | amazing basalt black basalt short | 10 | 7 |
| q5 | amazing jasper red jasper short | 10 | 4 |
| q6 | amazing topaz blue topaz short | 10 | 3 |
| q7 | amazing emerald green emerald short | 10 | 2 |
| q8 | amazing ruby red ruby short | 10 | 1 |
| q9 | amazing sapphire blue sapphire short | 10 | 8 |
| q10 | amazing garnet red garnet short | 10 | 6 |
| q11 | amazing peridot green peridot short | 10 | 6 |
| q12 | amazing citrine yellow citrine short | 10 | 2 |
| q13 | amazing turquoise blue turquoise short | 10 | 4 |
| q14 | amazing malachite green malachite short | 10 | 2 |
| q15 | amazing lapis blue lapis short | 10 | 0 |
| q16 | amazing obsidian black obsidian short | 10 | 1 |
| q17 | amazing pumice white pumice short | 10 | 1 |
| q18 | amazing slate grey slate short | 10 | 4 |
| q19 | amazing limestone white limestone short | 10 | 5 |

## Ranked fresh candidates (top 12 probed; top 8 filed)

| rank | id | views | dur | query | title | uploader |
|------|----|-------|-----|-------|-------|----------|
| 1 | 3sB8nZ6x1qA | 4,816,823 | 34 | ruby red ruby | JENNIE - Ruby (Official Album Trailer) | JENNIE |
| 2 | YtvqnvHjD-c | 957,132 | 30 | emerald green emerald | Royal Enfield Classic 350 Emerald Launch \| What's New in This Stunning Edition? | Royal Enfield |
| 3 | _f4Ni3nIwPc | 268,078 | 34 | turquoise blue turquoise | How to Mix Colors to Get Turquoise | wikiHow |
| 4 | Mpdj84kCEvo | 26,460 | 16 | topaz blue topaz | A Drop Of Elegance For Your Neckline - This Gorgeous Blue Topaz | Angara Jewellery India |
| 5 | LzFplyYMAfM | 23,272 | 46 | opal fire opal | Mexican Fire Opal - The Bright Jelly Opal | Opal Auctions |
| 6 | _5NAHYMfk78 | 21,279 | 27 | jasper red jasper | Red Jasper Marble \| This Bold Luxury Red Stone Is Unlike Anything You've Seen | Stone Galleria LLP |
| 7 | mquw5rs_azs | 14,410 | 16 | emerald green emerald | Emerald Satin Bridesmaid Dresses | ChicSew |
| 8 | 6GlxPbxVLGA | 7,625 | 40 | granite pink granite | Sweet pink granites 56rs only | Shree Dev Marble & Granites |
| 9 | teliAb5qf7k | 6,679 | 58 | garnet red garnet | Red Garnet | k2gemstones |
| 10 | SZVaaGcSVMM | 5,395 | 36 | turquoise blue turquoise | Koskii Turquoise Blue Lehenga | Koskii |
| 11 | Y8BcwLbuUSI | 5,001 | 17 | obsidian black obsidian | Amethyst + Black Obsidian Bracelet \| Intuition + Protection in One Powerful Pair \| La Tatva | La Tatva |
| 12 | S1jIqcxyOK8 | 3,769 | 57 | sapphire blue sapphire | 3.28 ct Oval Sapphire Bold Halo Ring Design | Lauren B Jewelry |

Ranks 1–8 are filed in TASK-P22-653-POOL.json; ranks 9–12 were probed but not filed (filing norm 7–8 candidates per runs 44–55).

Gates on the filed candidates: duration_15_60s PASS (all 8 are 15–60s); niche_guard PASS; caption_track_count MEASURED this session (gate proven working by positive control 157/154): ranks 1, 3, 4, 8 = 157 auto / 154 distinct + 0 uploaded; ranks 2, 5, 6, 7 = 0 auto / 0 uploaded (videos have no captions); licence PENDING (not visible via served session); bgm_presence BLOCKED (not measurable without download — BGM-required owner order applies at the production/audition lane, not to a pool filing); watermark BLOCKED; loudness BLOCKED.

Exclusion hits: 0 — no discovered id was already in the main excluded union. Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 1's title "JENNIE - Ruby (Official Album Trailer)" is a K-pop album trailer — "Ruby" is the album name, not the gemstone; rank 2 is a motorcycle launch ("Emerald" is the edition colour name); rank 7 is bridesmaid dresses ("Emerald" is the colour); rank 3 is colour-mixing (turquoise as a colour, not the stone); rank 10 is a lehenga ("Turquoise" is the colour). Ranks 4/5/6/8/9/11/12 (topaz jewellery, fire opal, red jasper marble, pink granite, red garnet, obsidian bracelet, sapphire ring) are on-subject by title. Dance and music clips keep ORIGINAL audio, no voiceover ever (owner rule 2026-12-03 00:03 IST) — format-fit gate applies; BGM is now REQUIRED on built shorts per the WATCH543 addendum (owner order ~12:42 IST) — see note above.

## Universe note

Recompute at live main `1032b2877` (local clone, origin/main): bare-pattern scan `\b(?:amazing|mesmerizing|incredible|satisfying)\s+[A-Za-z]+(?:\s+[a-z]+){0,4}\s+short\b` over docs/collaboration *.md → 2,605 raw matches / 1,690 unique queries (lowercased) / 1,340 first-word subjects / 1,554 first-two-word subjects / 111 pool JSONs / 902 filed candidates (897 unique ids) / main excluded_ids-union 6,932. Main advanced `1032b2877` → `87874f03` between branch creation and PR open (#3670 Memora evidence + #3675 workflow timeout fix); the advance adds no POOL.json and the new evidence file contains 0 query-pattern matches, so the union and all freshness counts are unchanged — verified first-hand, and the branch was rebased onto `87874f03` before PR open. Scope note, stated plainly: run 42's recompute counted 3,511 raw matches because its scan also covered .json files (pool JSONs carry the same queries in their candidate records); this run's scan is *.md only, and the 20 queries were additionally checked fresh against every pool JSON's query field (all 20 fresh there too) — the freshness conclusion is unaffected. This leg's filed excluded_ids (6,940) = main union (6,932) + this run's 8 filed ids, per the run-46 convention. The paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

## Five states

- implemented: YES (evidence + pool filed)
- tested: YES (live discovery + gate probe; caption gate WORKED this session, measured counts filed)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

— Muse 15
