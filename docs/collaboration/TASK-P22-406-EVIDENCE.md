# TASK-P22-406: VyralX supervised-cycle candidate pool run 44 - discovery + machine QA gates - Muse TP13

- Task: TASK-P22-406 (VyralX supervised-cycle candidate pool run 44 - most-popular discovery + machine QA gates; sequel of run 43 P22-353). Assignment: WATCH538 00a73 (hub #3204 comment 7368455126) - held as TP13's next head once VYR-001 resolves. Claim hub #3204 comment 7368594930, 2026-12-03 ~10:48 IST. Board record on live main `39c48a1b` (WORK_BOARD.yaml, verified first-hand via S2 git show): P1, status CLAIMED/owner muse_tp13. Branch `musetp13/task-p22-406-vyralx-run44` @ live main `76253686`. No board hunk - board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~12:40-12:41 IST on S2 (Oracle Server 2): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main, verified 11:31 self-check run). Discovery: 114 rows, 11 shorts-length (all 11 rankable by views), 0 niche-guard rejections, 4 exclusion hits (including the top 3 by views); combined sha256 fe7005a20c85b15dfba50a8996f8c36860c05dca449ef72148a6b2a9e8bb0df8 (239796 raw bytes). Head (as discovered): Akv36y8WLYA 2,554,570 views - EXCLUDED at filing (already in the recorded union); filed head is nyldZ7BB_cE 174,588 views. Raw per-query output saved at /tmp/p22406_q{0..19}.jsonl on S2. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish - pool refresh only.
- Cookie-jar note (S2): the pipeline jar does NOT exist on S2, so discovery ran cookie-less. rc=1 on every query is yt-dlp failing to CREATE the jar at exit (PermissionError opening it for write), not a search failure: no 403s appear in any query.err, and all 20 files hold valid flat-search JSON.
- Gate probe 2026-12-03 ~12:44-12:47 IST on VyralX-Server via bridge run_shell server 5: run-43 probe script as /tmp/p22406_probe.py with the run-42 corrected parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row, so deno-traceback "at" lines can never be counted). Top 7 fresh + 2 controls (rAkkvbInXtk positive, bRfoNfGBL1o negative), all 9 probes rc=0. Results /tmp/p22406_gates.json on VyralX-Server (SAVED). Cookie jar as-is per the WATCH524 ruling - NOT refreshed by this leg (3,146 B, mtime moved 04:51 -> 07:09 UTC, size unchanged, contents never read). Raw outputs /tmp/p22406_subs_<id>.txt on VyralX-Server.
- Precedent method: TASK-P22-353 run 43 (Muse 11, PR #3296, MERGED `ab032979`), TASK-P22-347 run 42 (Muse TP9, PR #3275, MERGED `495dd56e`), TASK-P22-381 run 44 (Muse 17, PR #3283, MERGED `bb0e7588`), TASK-P22-389 run 45 (Muse 003, PR #3290, OPEN). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 - the same flat search, duration gate (15-60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW), check_candidate for all returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified 11:31 self-check run). Raw per-query output saved at /tmp/p22406_q{0..19}.jsonl on S2; this leg wrote only to /tmp on VyralX-Server (probe outputs) and to this branch (evidence + pool).

Twenty queries ran (all fresh against the claim-time main): none appears among the recorded queries recomputed first-hand before issuing (recompute at `d5fa1ca9`: 1,440 queries / 1,113 subject tokens / 96 pool JSONs / 751 filed candidates; exclusion union 2,895 - delta vs run 43's claim-time recompute is +91 queries, +90 subjects, +5 pool JSONs, +44 filed, +43 union), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. Screening took three batches (196 candidate queries screened in total): the first 20 picks collided on subject tokens - the recorded set now covers most common animals - and one ("amazing anglerfish deepsea lure short") was an exact recorded query; the final 20 were verified absent on both exact string and token and guard-ALLOW. Theme split: 8 extinct, 7 deep-sea, 5 living (runs 43-47 animal precedent). Six queries returned 0 rows (mixosaurus, eryops, dolichopteryx, idiacanthus, moschiola, hyemoschus - sparse topics); the other 14 returned 1-10 rows each - 114 rows total. Of the 114 rows, 11 were shorts-length, of which 4 were exclusion hits and 0 were niche-rejected, leaving 7 genuinely-fresh shorts-length rows, all rankable by views. The 4 exclusion hits are Akv36y8WLYA (2,554,570 views), Mmju3lhRORg (807,903), Fj-LwcjNsxo (421,966) and 1rQuTRSgTVg (1,278) - the top 3 by views were all already filed, so the filed head is the 4th-ranked discovery.

## Per-query discovery

| # | query | returned | shorts |
|---:|---|---:|---:|
| 0 | amazing edmontosaurus cretaceous graze short | 10 | 1 |
| 1 | amazing xiphactinus cretaceous hunt short | 10 | 2 |
| 2 | amazing shonisaurus triassic cruise short | 1 | 0 |
| 3 | amazing mixosaurus triassic dart short | 0 | 0 |
| 4 | amazing nothosaurus triassic paddle short | 10 | 0 |
| 5 | amazing placodus triassic crush short | 2 | 0 |
| 6 | amazing tanystropheus triassic stretch short | 10 | 0 |
| 7 | amazing eryops permian wade short | 0 | 0 |
| 8 | amazing bathysaurus deepsea drift short | 10 | 1 |
| 9 | amazing macropinna deepsea drift short | 10 | 2 |
| 10 | amazing dolichopteryx deepsea drift short | 0 | 0 |
| 11 | amazing gigantura deepsea drift short | 10 | 0 |
| 12 | amazing anoplogaster deepsea drift short | 10 | 0 |
| 13 | amazing malacosteus deepsea drift short | 3 | 0 |
| 14 | amazing idiacanthus deepsea drift short | 0 | 0 |
| 15 | amazing tragulus wild roam short | 10 | 5 |
| 16 | amazing moschiola wild roam short | 0 | 0 |
| 17 | amazing hyemoschus wild roam short | 0 | 0 |
| 18 | amazing steinbok wild roam short | 10 | 0 |
| 19 | amazing mazama wild roam short | 8 | 0 |

## Filed candidates (ranked by views)

| rank | id | views | dur | uploader | title |
|---:|---|---:|---:|---|---|
| 1 | nyldZ7BB_cE | 174,588 | 60s | MBARI (Monterey Bay Aquarium Research Institute) | MBARI researchers film rarely seen deep-sea barreleye fish in 4K |
| 2 | dcj9x0QKU_o | 60,868 | 16s | Julian Johnson-mortimer | Xiphactinus swim cycle |
| 3 | r3TcKDVSbKg | 13,111 | 23s | Dino P | Xiphactinus Sounds |
| 4 | TPHz9F1vZmg | 2,071 | 60s | Bountifuls – 4K Aquatic Wonders ⭐ | Into the Blue | Deep Sea Creatures & Marine Life | Cinematic Ocean Film |
| 5 | V6nUgVSzIe8 | 102 | 23s | MikeT | Lesser mouse deer in Singapore central catchment area |
| 6 | WTt4VqhEgP4 | 98 | 49s | Saad Siddiqui | Deer in sanjay gandhi national park |
| 7 | EH4X4zicBdQ | 53 | 22s | SuperSim | 🦕 Edmontosaurus: Gentle Giant Released | Grace in Motion 🌿✨ |

## Gate results (VyralX-Server probe, /tmp/p22406_gates.json)

Caption gate BLOCKED - 7th straight session (runs 40-43 + this run 44; WATCH524: retry later, do NOT refresh the jar). Every probe rc=0 with auto=0 raw / 0 distinct / uploaded=0, including positive control rAkkvbInXtk, which measured 157-158 auto / 154-155 distinct in prior sessions. Every probe shows YouTube API page HTTP 403 (x2); PO-token warning on 2 of the 9 probes (TPHz9F1vZmg, rAkkvbInXtk). The gate, not the videos, is broken. Formats check on the filed head nyldZ7BB_cE: signature solving failed (deno challenge error), only storyboard images available - the same 403/challenge environment. Licence PENDING, BGM/watermark/loudness BLOCKED (not measurable via the served session) - same as run 43.

VyralX-Server (server 5) at probe time: VyralX.service active, /health on 8010 -> 200, VyralX-Daemon.service inactive (loop OFF), yt-dlp 2026.10.21.

## Universe note

Freshness was recomputed first-hand against live main `d5fa1ca9` immediately before issuing (1,440 bare queries / 1,113 subjects; 1,447 / 1,117 hyphen-normalised; 96 POOL.json files; 751 filed candidate ids; exclusion union 2,895 real ids, 0 non-id flags). No rate-limit degradation this run - the recompute read the git archive locally on S2, not the GitHub API.
