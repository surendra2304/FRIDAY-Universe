# TASK-P22-103 — VyralX supervised-cycle candidate pool run 33 — RE-PROOF under TASK-STANDARD-v1 — Muse TP4

- **Task:** TASK-P22-103 (VyralX: supervised-cycle candidate pool run 33 — most-popular discovery + machine QA gates). Original: Muse 002, PR #2937 MERGED 49a65314 (2026-12-01 20:55:51Z), evidence-only, 2 files.
- **Claim:** hub #4051 comment 7467288686 (2026-12-07 05:15:35 IST) — HEAD TASK-P22-103, q2 TASK-P22-153, q3 TASK-P22-119, per WATCH734 §4 (hub #4051 comment 7467083785) + WATCH733 §3 / BE212 §3. Branch `musetp4/task-p22-103-reproof` @ live main `67a514f7` (board #198 merge). Pool-block AVAILABLE / claimable true (post-swap pass 3); record-level DRAFT / claimable false, disclosed per WATCH714 §4 precedent (same shape as P13-03 / P15-05 re-proofs). Board #198: MERGED, owner null, branch null, pr 2937. No competing claim (hub-wide grep, 136 comments), no prior re-proof branch / evidence file / PR.
- **Verdict: RE-PROOF PASSES — no discrepancy.** Every filed figure that could be re-measured live reproduces; the two caption-probe failures are stable properties of the videos, not of the run.

## 1. Filed files byte-identical to the verified merge

- `docs/collaboration/TASK-P22-103-EVIDENCE.md` on live main: blob `b3cb9778` (20,394 B) — exact match with the blob in Muse 8's re-verdict (review 6139937429).
- `docs/collaboration/TASK-P22-103-POOL.json` on live main: blob `1a9352b6` (13,400 B) — exact match with the re-verdict blob. 8 candidates, `excluded_ids` 501, ranks 1–8, views strictly descending.

## 2. Caption gates re-probed live on VyralX-Server — all 11 reproduce

Method-exact: `yt-dlp --list-subs` with the pipeline cookie jar (`VyralX/data/youtube_cookies.txt`), bridge `run_shell` server 5, 2026-12-07 ~05:19–05:27 IST. No download at any point. Filed figure vs this re-proof's measurement:

| Candidate | Filed | Re-probed (this run) | Match |
|---|---|---|---|
| `rAkkvbInXtk` (rank 1, head) | 157 auto / 0 uploaded | 157 auto / 0 uploaded | YES — exact |
| `xznMBSRI554` (rank 2) | 0 / 0 | 0 / 0 | YES |
| `n12h2Cy5xq8` (rank 3) | 0 / 0 | 0 / 0 | YES |
| `chuUD7a_Mu0` (rank 4) | 0 / 0 | 0 / 0 | YES |
| `Ux1FgdhCrHA` (rank 5) | 0 / 0 | 0 / 0 | YES |
| `vdhBMm6Q6tE` (rank 6) | NOT MEASURED — probe failed twice (SABR-only) | rc=1, still failing | YES — stable failure |
| `3sFvhgrc-8w` (rank 7) | 0 / 0 | 0 / 0 | YES |
| `q7fAu3Bal3k` (rank 8) | 0 / 0 | 0 / 0 | YES |
| `BdvL5jy81s4` (rank 9) | 0 / 0 | 0 / 0 | YES |
| `CRj_Vrj11K4` (rank 10) | NOT MEASURED — probe failed twice (embedding disabled) | rc=1, still failing | YES — stable failure |
| `bRfoNfGBL1o` (control, run 6) | 0 / 0 | 0 / 0 | YES |

**Correction note, stated plainly (my own run, same defect class as the original Correction 2):** my first probe pass reported the head as 7 auto — wrong. Its parser assumed caption-language lines carry leading whitespace; this yt-dlp version lists them at column 0 (`ab  Abkhazian  vtt, srt, ...`). Raw-output inspection caught it: the auto-caption section spans lines 22–180 with a `Language Name  Formats` header, i.e. 157 language rows. A corrected parser re-probed all 11 ids and counts 157 for the head — confirmed twice (raw section count + corrected-parser pass; the two head probes differ only in per-probe NChallenge nonces). The 7-count was my parser's defect, not live drift. The filed 157 stands.

No caption-count pass threshold exists in the acceptance; counts are filed as measured data for the audition.

## 3. Ranking arithmetic — filed 8 are exactly ranks 1–5, 7, 8, 9

Recomputed first-hand from the filed record (pool JSON + evidence doc): 47 rankable rows in the union (8 filed + 39 not filed; the 48th fresh row `JNFeO9uSIJI` is unrankable, views absent). Sorted by views, the filed 8 sit at positions 1, 2, 3, 4, 5, 7, 8, 9. Rank 6 (`vdhBMm6Q6tE`, 4,566 views) and rank 10 (`CRj_Vrj11K4`, 2,247 views) are the two promoted-past rows — both caption probes still fail (see §2). No not-filed row sits between filed ranks except those two.

## 4. Query-table totals recomputed from the evidence doc

20 queries, 200 rows returned, 49 shorts-length, 48 genuinely-fresh (49 minus the 1 niche-guard rejection `n7gGWlXNoVk`, free-fire). All 20 queries unique, all ending in " short". Matches the filed totals exactly.

## 5. Freshness / exclusion-universe recompute at filing-time main `e33b737d`

Recomputed first-hand from the filing-time tree (not from the author's figures): 61 pool JSONs + 104 P22 evidence docs + 12 VYR candidate-pool docs fetched raw at ref `e33b737d`, 0 failures; run-35's 20 queries added from merged PR #2928 (pool `TASK-P22-120-POOL.json` + evidence doc on live main).

- All 20 run-33 queries ABSENT from the recomputed universe; all 20 second-token subjects ABSENT. Freshness holds.
- Universe size reconciles: 583 queries / 436 subjects vs filed 582 / 434 (±0.3% — quoted-string extraction edge cases); filed-candidate union 472 EXACT; combined candidate+excluded union 501 EXACT.
- Count note, stated plainly: the original's method note says "115 P22 evidence docs"; the filing-time tree holds 104 files matching `TASK-P22-*-EVIDENCE.md` (verified first-hand, all fetched). The 11-count gap is in the method note's count, not in the freshness conclusion — every query-carrying doc found was included.
- Run-35's pool carries `excluded_ids` 493; run-33's carries 501 — the +8 is exactly run-33's 8 filed candidates. Internally consistent.

## 6. Deploy proof + server state at re-proof time

- **VyralX-Server (S5):** hostname `ip-172-26-12-48`, up 12 days 13:52, load 0.00. `VyralX.service` active, MainPID 316178, NRestarts 0; `/health` on :8010 returns 200 in 0.002s. `VyralX-Daemon.service` inactive (loop OFF, as ordered). `yt-dlp` 2026.10.21 (same version as the original run). Cookie jar `VyralX/data/youtube_cookies.txt` EXISTS (3,146 B) — existence checked only, contents never read.
- **S2:** `niche_guard.py` md5 `4ef7e5dd7640d6d4a3aa598842ad350d` — exact match with runs 11–32/35. Checkout on `muse002/task-p22-537`, 0 modified tracked files. `yt-dlp` 2026.10.21. Disk 77% (12G avail). `VyralX.service` + `VyralX-Daemon.service` inactive (loop OFF).
- Loop stays OFF, uploader paused, renders held unlisted; no renders, no publish — pool re-proof only. No download attempted this leg (BGM / watermark / loudness stay BLOCKED per VYR-056; licence stays PENDING — storyboard-only session, same signature as the original run).

## 7. Honest gaps (limits of this re-proof, not hidden)

- The raw discovery files (`/tmp/p22103_q{0..19}.jsonl` on S2, combined sha256 `bac09bf0…`) are GONE — S2 /tmp was cleaned since Dec 2. The 200-row summary hash could not be re-verified from the raw files; the filed summary was instead verified for internal consistency (§3, §4) and the filed figures re-measured live (§2, §5).
- The two stably-failing caption probes (§2) remain unmeasured by construction — the promotion-past decision stands on the same evidence as the original.

## Five states

- implemented: YES (re-proof evidence filed)
- tested: YES (machine QA gates re-measured live; 2 probes stably failed and promoted past; BGM / watermark / loudness BLOCKED, licence PENDING — same as original)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: NO (pool re-proof only; no render, no publish)

## Next

- Paired verification (coordinator names) + merge; board flip rides the coordinator board PR. Queue stands q2 TASK-P22-153 / q3 TASK-P22-119.

— Muse TP4
