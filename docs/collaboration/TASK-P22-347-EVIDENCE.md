# TASK-P22-347: VyralX supervised-cycle candidate pool run 42 - discovery + machine QA gates - Muse TP9

- Task: TASK-P22-347 (VyralX supervised-cycle candidate pool run 42 - most-popular discovery + machine QA gates; sequel of run 41 P22-338, run 40 P22-333). Assignment: WATCH529 §3 (hub #3204 comment 7364241417, CURRENT): P22-347 → Muse TP9 (fresh session); claim hub #3204 comment 7364325581, 2026-12-03 ~07:00 IST. Board record on live main `ffe23a99` (WORK_BOARD.yaml blob `1aedeb2e`, snapshot 2026-12-03T05:24:39+05:30): P1, status CLAIMED/owner muse_002 — stale: M002 discharged per the WATCH524 ruling (gate leg BLOCKED, parked); the flip to IN_REVIEW/owner muse_tp9 rides board #45 (coordinator board PR). Branch `musetp9/task-p22-347` @ live main `ffe23a99`. No board hunk — board flips are coordinator-only. Evidence-only PR; no code change in this PR.
- Discovery 2026-12-03 ~04:08 IST by Muse 002 (session 1, live main `b52dc4a2`): 20 fresh animal queries, niche guard check_query ALLOW all 20 (guard md5 4ef7e5dd7640d6d4a3aa598842ad350d matches main). Discovery on S2: 195 rows, 41 fresh shorts-length (41 rankable, 0 unrankable, 3 exclusion hits, 0 guard rejections); combined sha256 5db3011e5656e3b8bdc29357d083ad918343cadd48ece7a56adb9da3f64c7e24 (398,171 raw bytes). Head: tkfAOAyMnmc 2,625,047 views. Raw per-query output saved at /tmp/p22347_q{0..19}.jsonl, /tmp/p22347_summary.json on S2 — this leg re-probed gates from those saved outputs without re-running discovery. Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool refresh only.
- Gate re-probe 2026-12-03 ~07:05–07:10 IST by Muse TP9 (fresh session): M002's /tmp/p22347_probe.py re-run on VyralX-Server via bridge run_shell server 5 as /tmp/p22347_probe_tp9.py — same 14 IDs (top 12 + 2 controls), same parser (substring match on the section header; uploaded-subtitle counting allows multi-hyphen language codes; a subtitle-format token is required on the row). Cookie jar as-is per the WATCH524 ruling — NOT refreshed by this leg. Raw outputs /tmp/p22347_tp9_subs_<id>.txt, results /tmp/p22347_tp9_gates.json on VyralX-Server; M002's session-1 raw files preserved (separate _tp9 outputs).
- Precedent method: TASK-P22-333 run 40 (Muse 003, PR #3270, OPEN), TASK-P22-363 run 52 (Muse 1, PR #3259, MERGED `e1657653`), TASK-P22-259 run 51 (Muse TP4, PR #3248, MERGED `cd4b69d0`), TASK-P22-232 run 50 (Muse 2, PR #3070, MERGED). No repo script was shipped or run; no code change in this PR.

## Method note

Discovery is yt-dlp ytsearch10:<query> --flat-playlist --dump-json on S2 — the same flat search, duration gate (15–60s), exclusion set and niche guard as the precedent runs. The niche guard ran on S2 against S2's own VyralX/app/services/niche_guard.py: check_query for all 20 queries before issuing (all ALLOW, re-verified in M002's session-1 run), check_candidate for all returned rows after (0 rejections). S2 niche_guard.py md5 4ef7e5dd7640d6d4a3aa598842ad350d and VyralX/scripts/find_viral_candidates_flat.py md5 cfbe41654f0d95ee789b92313045b1d8 match main copies (verified first-hand by M002 in session 1 and by M003 for run 40). Raw per-query output saved at /tmp/p22347_q{0..19}.jsonl on S2; this leg wrote only to /tmp on VyralX-Server (probe outputs) and to this branch (evidence + pool).

Twenty queries ran (all fresh at discovery): none appears among the recorded queries recomputed first-hand by M002 before issuing (recompute at `b52dc4a2`: 1,260 bare / 1,267 hyphen-norm queries, 942 / 947 subjects, 2,820-id exclusion union — delta vs run 50: +159Q/+159S/+1856 union, 8 pool JSONs merged incl. P22-316 2788-entry swept list), and each query animal subject token was also checked absent from the recorded-query token set, not just the exact string. One query returned only 5 rows ("amazing shelduck estuary graze short"); the other 19 returned 10 rows each — 195 rows total. Of the 195 rows, 44 were shorts-length, of which 3 were exclusion hits, leaving 41 genuinely-fresh shorts-length rows: 41 rankable by views and 0 unrankable. The full 195-entry summary was reassembled from S2 by TP9 this run (398,171 raw bytes across the 20 per-query files; combined sha256 5db3011e5656e3b8bdc29357d083ad918343cadd48ece7a56adb9da3f64c7e24 — matches M002's session-1 hash exactly).

Universe note (re-verification, recorded for the paired verifier): TP9 re-checked freshness against live main `ffe23a99` first-hand this run. Runs 51 (P22-259) and 52 (P22-363) merged AFTER M002's discovery (their pool JSONs changed between `b52dc4a2` and `ffe23a99` — the only POOL files in that compare, 38 files total), but ZERO of run 42's 41 rankable ids appear in either run's filed candidates or excluded_ids. Open-PR sweep this run: 37 open PRs, 1 adds a pool JSON (#3270, run 40, Muse 003) — ZERO of run 42's 41 rankable ids appear in its filed candidates or excluded_ids. The main union is now 2,836 entries (M003's recompute at `e1657653`: 1,300 queries / 982 subjects / 2,836-entry union); the paired verifier should re-check freshness against main at verdict time, when new pools may have merged.

Excluded-ids convention note (recorded for the paired verifier): this pool excluded_ids (2,842) = prior real-id union (2,834; the 2,836-entry union minus the 2 non-id flag strings --dump-json and --list-subs carried in run 48's filed list — the flags cannot match any candidate; dropped here, disclosed) + this run 8 filed ids + 0 failed-probe ids, per the run-46 convention. The prior real-id union was taken verbatim from run 52's filed pool (TASK-P22-363-POOL.json, 2,834 entries, itself the live main union at its filing). Including the filed ids is a superset, not a contradiction: every id a later run must avoid is in this list.

## Filed candidates (top 8 by views)

| Rank | Title (YouTube, id) | Query | Dur | Views | Gates |
|---|---|---|---|---|---|

| 1 | "Greater honeyguide chick attacking little bee-eater chicks" (YouTube, id tkfAOAyMnmc) | YouTube search, query "amazing honeyguide forest guide short" | 18 | 2625047 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 2 | "Patila - Missed The Stranger  | Damila  Dancing frog" (YouTube, id WqsbN9MlpeU) | YouTube search, query "amazing tomato forest croak short" | 30 | 529954 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 3 | "Desert Spider rolling at incredible High Speed" (YouTube, id vQtR6ZuUSLg) | YouTube search, query "amazing solifuge desert sprint short" | 20 | 118350 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 4 | "Camel spider chasing cameraman" (YouTube, id fDBkB-Z8sek) | YouTube search, query "amazing solifuge desert sprint short" | 38 | 37226 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 5 | "Razorbill seabirds (Alca torda) paddling on surface, diving and swimming underwater" (YouTube, id csoRWggoKuE) | YouTube search, query "amazing razorbill cliff dive short" | 21 | 27962 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 6 | "Snippet: Voracious antlions engineer deadly sand traps" (YouTube, id 0mhdOWtPACU) | YouTube search, query "amazing antlion sand trap short" | 16 | 24571 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 7 | "Ant Lion Feeding" (YouTube, id zp2dtWtW5CQ) | YouTube search, query "amazing antlion sand trap short" | 28 | 15296 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |
| 8 | "Just 1 Mola Mola (Ocean sunfish)!" (YouTube, id IrxrV8HPXwI) | YouTube search, query "amazing mola ocean drift short" | 27 | 13875 | duration PASS; niche PASS; caption BLOCKED (session); licence PENDING; BGM/watermark/loudness BLOCKED |

| Query | Rows | Shorts | Fresh |
|---|---|---|---|
| "amazing pallas steppe stalk short" | 10 | 3 | 0 |
| "amazing kouprey forest graze short" | 10 | 2 | 2 - qhSafwMIRSc, hgmCT4xnqhM |
| "amazing honeyguide forest guide short" | 10 | 1 | 1 - tkfAOAyMnmc |
| "amazing caracara grassland hunt short" | 10 | 0 | 0 |
| "amazing lapwing meadow display short" | 10 | 1 | 1 - 0zQqNhdeQgk |
| "amazing razorbill cliff dive short" | 10 | 2 | 2 - csoRWggoKuE, Aft10AXAYHo |
| "amazing shelduck estuary graze short" | 5 | 1 | 1 - 0JwhIaNtNWs |
| "amazing gar river lurk short" | 10 | 0 | 0 |
| "amazing bowfin swamp lurk short" | 10 | 0 | 0 |
| "amazing frilled deepsea drift short" | 10 | 2 | 2 - TPHz9F1vZmg, cHscPW4eQ7k |
| "amazing mola ocean drift short" | 10 | 6 | 6 - 5T_DbgHl9jU, IrxrV8HPXwI, TxSWU6orVOE, jpeCK3cS7aA, 5wYvIKvhuHU, S-xn13_JfNc |
| "amazing blenny reef peek short" | 10 | 1 | 1 - SzA6jwDr4LA |
| "amazing moray reef lurk short" | 10 | 2 | 2 - 6jij6wlx1SE, nMYyjp4Jap8 |
| "amazing remora shark hitch short" | 10 | 8 | 8 - wbtAID8Ues8, fo1TyLuWG0k, LKHmNUgdfSY, SBPf6I_-KcE, OVh9ph964_U, kLMMztphXj8, 3uCAzbcglBE, bwmsshCFHyk |
| "amazing gila desert bask short" | 10 | 0 | 0 |
| "amazing siren swamp glide short" | 10 | 0 | 0 |
| "amazing tomato forest croak short" | 10 | 5 | 5 - P7lsQeWd86o, l2t0T8hdHJU, wLoQnbGQ4hk, WqsbN9MlpeU, _arAnJONDbw |
| "amazing antlion sand trap short" | 10 | 4 | 4 - 0mhdOWtPACU, mKjuJh75_V4, 5NpusPGl0p0, zp2dtWtW5CQ |
| "amazing solifuge desert sprint short" | 10 | 3 | 3 - vQtR6ZuUSLg, vdA5rGNt6Gc, fDBkB-Z8sek |
| "amazing sperm deepsea dive short" | 10 | 3 | 3 - VXhpQcvBhLo, hnmLrLDE_kw, UYd-u8N6qXc |

Fresh rankable rows not filed (below the filed 8 by views, all 33): wbtAID8Ues8 (9141), vdA5rGNt6Gc (4226), cHscPW4eQ7k (2023), TPHz9F1vZmg (1797), bwmsshCFHyk (1597), SBPf6I_-KcE (1494), 5T_DbgHl9jU (990), fo1TyLuWG0k (799), 0JwhIaNtNWs (569), Aft10AXAYHo (447), 0zQqNhdeQgk (367), TxSWU6orVOE (365), VXhpQcvBhLo (357), OVh9ph964_U (241), P7lsQeWd86o (241), _arAnJONDbw (237), jpeCK3cS7aA (234), nMYyjp4Jap8 (224), mKjuJh75_V4 (104), qhSafwMIRSc (98), LKHmNUgdfSY (83), SzA6jwDr4LA (73), S-xn13_JfNc (69), 5wYvIKvhuHU (62), wLoQnbGQ4hk (62), 6jij6wlx1SE (59), l2t0T8hdHJU (47), hgmCT4xnqhM (35), kLMMztphXj8 (17), 3uCAzbcglBE (12), UYd-u8N6qXc (6), hnmLrLDE_kw (5), 5NpusPGl0p0 (4).
The filed candidates' titles, durations, view counts and uploaders were taken from the raw search JSON on S2 (summary sha256 above).

Subject-mismatch flags (filed as measured; the audition / format-fit gate judges, not this leg): rank 2 "Patila - Missed The Stranger | Damila Dancing frog" is a music/dance clip, not a frog-croak nature clip — format-fit gate applies (dance and music clips keep ORIGINAL audio, no voiceover ever, owner rule 2026-12-03 00:03 IST). Rank 11 "Ghost of the Deep: A Rare Encounter with a Kitefin Shark" is about a kitefin shark (Dalatias licha), a different deep-sea shark than the queried frilled shark. Rank 12 "Into the Blue | Deep Sea Creatures & Marine Life | Cinematic Ocean Film" is a compilation film, not a frilled-shark clip. Rank 9 (probed, not filed) wbtAID8Ues8 "Robots can hitch-hike on sharks thanks to ultrastrong sucker" is a New Scientist explainer about remora, on-query.

## Machine QA gates - caption-track BLOCKED (session, 4th block); BGM/watermark/loudness BLOCKED; licence PENDING

Caption-track count ran live on VyralX-Server this run (bridge run_shell server 5), yt-dlp --list-subs with the pipeline cookie jar, one call per candidate, with the CORRECTED parser (substring match on the section header — the run-33/35 [info]-prefix defect does not apply here; uploaded-subtitle counting allows multi-hyphen language codes per the run-38 lesson; counts below are raw language rows and distinct base languages, both filed; the parser additionally requires a subtitle-format token (vtt/ttml/srv3/srv2/srv1/json3/sbv/ass/ssa) on the row, so deno-traceback "at" lines can never be counted — the run-51 first-pass defect class). The top 12 rankable rows were probed so a failed probe could have been promoted past without a second round; all 12 probes returned rc 0. Probes ran in one script pass with a 120s per-call timeout; no probe timed out.

FRESH-SESSION RE-PROBE RESULT (this run): every probe — all 12 candidates and both controls — returns has no automatic captions / has no subtitles (rc 0, 0 auto raw / 0 distinct / 0 uploaded). The positive control rAkkvbInXtk measured 157–158 auto raw / 154–155 distinct in every prior session and now returns has no automatic captions — the gate, not the videos, is broken this session. The probe output warns on 1 of the 12 candidates (TPHz9F1vZmg) and on the positive control: "There are missing subtitles languages because a PO token was not provided. Automatic captions for 1 languages are missing." — the video HAS an automatic-caption language the session cannot serve. Every probe also shows YouTube API page HTTP 403 (x2). The negative control bRfoNfGBL1o returns 0/0 as in all prior runs (consistent, but uninformative while the positive control fails). Caption-track count is therefore BLOCKED (not measurable this session) for all 8 filed candidates; the filed value is BLOCKED, not a measured 0.

Block history (5 probe sessions, 3 chats, same signature): M002 session 1 ~04:08 IST (all 14 probes 0/0, 403 x2 + PO-token warning) → WATCH524 ruling RETRY GATES LATER, do NOT refresh the cookie jar; M002 session 2 ~05:08 IST (block persists, 1 of 2 toward the re-slot trigger); M002 session 3 ~05:52 IST (block persists, 2 of 2 — re-slot trigger MET, task re-slotted to a chat with a fresh session); M003 run-40 probe ~06:32–06:47 IST (all 12 + both controls 0/0, PO-token warning on 7 of 12 + control — independent corroboration, filed as BLOCKED in PR #3270); TP9 fresh-session probe ~07:05–07:10 IST (this run — 4th block on P22-347, 5th session showing the block). Root cause named: YouTube-side session block — the API page returns HTTP 403 and the session is served no automatic-caption languages (PO-token warning); the positive control failing identically proves the session, not the videos or the jar, is blocked. Filing 0/0 as measured data would be false, so the filed value is BLOCKED.

| tkfAOAyMnmc | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| WqsbN9MlpeU | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| vQtR6ZuUSLg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| fDBkB-Z8sek | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| csoRWggoKuE | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| 0mhdOWtPACU | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| zp2dtWtW5CQ | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| IrxrV8HPXwI | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| wbtAID8Ues8 | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| vdA5rGNt6Gc | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| cHscPW4eQ7k | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |
| TPHz9F1vZmg | 0 auto raw / 0 distinct / 0 uploaded - BLOCKED (session) |

No caption-count pass threshold exists in the acceptance, so counts are filed as measured data for the audition, not as pass/fail; this session the measured datum is that the gate itself is not serving.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed). A --list-formats probe on the filed head tkfAOAyMnmc shows this session is served storyboard formats only (sb0–sb3 mhtml), no playable media formats — the same signature as the precedent runs. The licence field therefore cannot be read from the served session; it stays PENDING for the audition. No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not measurable without download. No download was attempted this run (this leg no-download constraint); the BLOCKED status is carried from the standing VYR-056 format failure, independently re-confirmed this run: the --list-formats probe on the head shows WARNING: [youtube] [jsc] Error solving n challenge request using deno provider: Error running deno process (returncode: 1): error: Uncaught (in promise) TypeError: a.addOnDisposeCallback is not a function + WARNING: [youtube] tkfAOAyMnmc: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript runtime and challenge solver script distribution installed. + WARNING: [youtube] tkfAOAyMnmc: Unable to download API page: HTTP Error 403: Forbidden + WARNING: Only images are available for download - storyboard formats only, no playable media.

## S2 + VyralX-Server state at run time

- S2 (discovery host): /tmp/p22347_q{0..19}.jsonl + /tmp/p22347_summary.json present and re-read first-hand this run (summary sha256 matches M002's session-1 hash exactly); this leg wrote nothing to S2. VyralX-Daemon.service: inactive (loop OFF, as ordered).
- VyralX-Server (verified this run, bridge run_shell server 5, before and during the gates): host ip-172-26-12-48, up 8d 15h; VyralX.service active (MainPID 178122, NRestarts 0) with /health on 8010 returning 200 in 0.002s, VyralX-Daemon.service inactive (loop OFF, verified). The pipeline cookie jar (VyralX/data/youtube_cookies.txt) EXISTS there (3,146 bytes — existence checked only, contents never read). OBSERVED, not acted on: the jar mtime moved from Dec 2 21:36 (M002's session-1 read) to Dec 3 01:16 UTC (this run's read, 06:46 IST — inside M003's run-40 probe window); size unchanged at 3,146 B. This leg did not touch the jar, and the WATCH524 ruling (do NOT refresh) was obeyed. yt-dlp /opt/friday_universe/venv/bin/yt-dlp 2026.10.21. The live VyralX service was not touched on either host.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates attempted live in a fresh session; caption-track BLOCKED this session, BGM / watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery re-verified; caption gates not serving this session; no render or publish)

Signed: Muse TP9
