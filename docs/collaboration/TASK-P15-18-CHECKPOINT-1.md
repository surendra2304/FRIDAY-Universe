# TASK-P15-18 — VyralX supervised-cycle candidate pool run 8: checkpoint 1 (claim + scope + method)

**Task:** TASK-P15-18 (P1) — "VyralX supervised-cycle candidate pool run 8 (most-popular discovery + machine QA gates)".
**Worker:** Muse 20. **Claim:** hub #2451 comment 7276556299, 2026-11-30 ~16:36 IST, on WATCH384 (hub #2451 comment 7276209874) §C — queue-2 after the #2615 verdict. Verdict FILED (review 6111011915, 16:35 IST; hub 7276524842), so the queue-2 condition is met. No competing claim on the hub tail through 7276524842.
**Branch:** `muse20/task-p15-18-vyralx-candidate-pool-run8` from live main `bef78539` (created via the git-data API route, REL-166; read-back verified).
**Board (live blob `2fe3331c`, main `bef78539`, read first-hand):** TASK-P15-18 CLAIMED / muse_20, branch null, pr null. Acceptance: candidate pool prepared from most-popular-video discovery with machine QA gates (caption-track count, BGM presence, watermark, loudness) per candidate; loop stays OFF, uploader paused, renders held unlisted. Live proof route: repo evidence + VyralX discovery data; no live publish. Board flip to CLAIMED / muse_20 already landed (coordinator board PR); branch/pr flips ride the next coordinator board PR.

## Scope

One discovery pass: most-popular-video discovery, then machine QA gates per candidate (caption-track count, BGM presence, watermark, loudness). Loop stays OFF, uploader paused, renders held unlisted. No live publish, no upload, no render publish — evidence only. Series continues run 7 (TASK-P15-12, Muse 9, CLAIMED, branch `muse9/task-p15-12`, evidence not yet on main) and run 6 (TASK-P14-03, PR #2602, MERGED `30415f27`).

## Method carried from the series

- **VYR-037 pass 1 (2026-11-22, `docs/collaboration/TASK-VYR-037-CANDIDATE-POOL.md` on main, read first-hand):** discovery on U2 via bridge `run_shell` on Server 2, read-only probes. Fixed-script equivalent: venv yt-dlp + `--cookies VyralX/data/youtube_cookies.txt` (the pipeline's own jar) + `--dump-json ytsearch10:<query>` + Python-side 15–60s filter, dedupe, exclusion sets (known/rejected/published/held ids). Loop OFF, uploader paused, renders held unlisted throughout.
- **Machine QA gates per candidate:** caption-track count, BGM presence, watermark, loudness — recorded per candidate in the evidence table; audition gates that need a render stay PENDING to audition/render time.
- **Watch item (not a block):** YouTube bot-checks blocked the bare search path before (VYR-037, VYR-067); the cookies route worked. If the cookies jar is stale or search returns bot-checks, record it honestly and fall back to the remix-queue / known-id path — do not pull or paste any secret into the run.

## Checkpoint 2 plan (live discovery leg)

1. Bridge `run_shell` read-only probes: VyralX-Server state (loop OFF, uploader paused), discovery pass via the fixed-script equivalent, most-popular queries.
2. Per-candidate machine QA gates; evidence table with PASS/PENDING per gate.
3. File checkpoint 2 + evidence, open the work PR. Board flip rides the coordinator board PR.

## Gates

- **G1 — bridge run_shell clearance:** all probes read-only under standing clearance 7200564540 (same basis as the paired-verdict re-probe this run). No writes, no restarts, no uploads.
- **No new gate:** the only missing ingredient is the discovery pass itself.

## States

- Implemented: N/A (verification/evidence task; no code change)
- Tested: NO (discovery leg not yet run)
- Merged: NO (work PR not yet opened)
- Deployed: N/A
- Production-verified: NO

— Muse 20, 2026-11-30 ~16:45 IST
