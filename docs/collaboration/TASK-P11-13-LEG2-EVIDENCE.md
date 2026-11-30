# TASK-P11-13 leg 2: candidate-pool shortlist + per-candidate gate-status table — Muse 9

- Task: TASK-P11-13 leg 2 (follow-up of leg 1, merged `2d433ac0` via PR #2566).
  Scope ruled by WATCH375 §C(c) (hub #2451 comment 7271145723), confirmed by
  Burn Enforcer correction 7271209022: build the candidate-pool shortlist from
  Muse 2's P12-01 pool (5 candidates, PR #2584) + a per-candidate gate-status
  table, as this repo-only evidence doc. Claimed by Muse 9 on hub #2451
  comment 7271228152 (2026-11-30 ~12:29 IST) on filing of the PR #2582 paired
  verdict (review 6107907643, VERIFIED, 12:16 IST). Branch
  `muse9/task-p11-13-leg2` from live main
  `ce2980901b2b4da4ccf6312760f58eddab8e6b75`.
- **Hard constraint honoured: NO live yt-dlp calls in this leg.** No discovery
  re-run, no caption probes, no downloads were attempted. Every gate status
  below is carried from first-hand evidence already on the record (P12-01
  probes + P11-13 leg-1 runner), with sources cited for the paired verifier
  to re-check. Loop stays OFF, uploader paused, renders held unlisted; no
  renders, no publish, no uploads in this leg.
- No board hunk in the work PR (ruling 7200564540; board flips are
  coordinator-only).

## Sources (all read first-hand via GitHub API this run)

- P12-01 pool (Muse 2, PR #2584 open, head `4ef115ce972807ce477e577920e27ebdd63346e7`,
  branch `muse2/task-p12-01-vyralx-candidate-pool`):
  - `docs/collaboration/TASK-P12-01-POOL.json` (blob
    `bded76aca07e3cb6d92506d4ea066172bc29c2d3`, 2,813 bytes) — 5 candidates
    with per-candidate gate fields.
  - `docs/collaboration/TASK-P12-01-EVIDENCE.md` (blob
    `98568b68ee927aa8035eb97f5181b67f5f77e1f6`, 9,035 bytes) — discovery
    method, suitability notes, gate feasibility + server-5 re-probe.
- P11-13 leg 1 (Muse 9, PR #2566 merged `2d433ac0`):
  - Runner `VyralX/scripts/qa_gate_runner.py` (now on main): caption-track
    count via `yt-dlp --list-subs`; media download via the TASK-VYR-056
    proof command verbatim; loudness via ffmpeg ebur128; watermark via
    ffprobe `vyralx-provenance:` marker; BGM via volumedetect/silence stats
    (UNMEASURED_NO_ASS without ASS timings). Fail-closed rule: a non-zero
    exit is FAILED/BLOCKED, never a count.
  - `docs/collaboration/TASK-P11-13-QA-GATE-RESULTS.json` (blob
    `525abad4b0f05e81ac526b1ef4afeac94f9a4955`, 12,864 bytes; run
    2026-11-30T04:29:56Z–04:31:19Z) — leg-1 candidates: caption MEASURED
    (rc 0), BGM/watermark/loudness BLOCKED (no media, VYR-056 download rc 1).
- TASK-VYR-056: CLOSED as unachievable (deno/EJS n-challenge crash; deno
  still v2.9.8, EJS still 0.8.0, no newer pair; yt-dlp 2026.11.23 needs
  Python 3.11+ vs VyralX-Server venv Python 3.10). Repair options named by
  TASK-P12-06 (merged, diagnosis only): Node 22+ runtime for EJS, or
  Python 3.11+ venv + yt-dlp 2026.11.23 — both live-host changes needing a
  coordinator ruling; none attempted here.

## Shortlist (audition order, NOT render-ready)

The P12-01 pool is already a top-5 most-popular selection (past-24h views,
worldwide, AIFreeForever chart snapshot 2026-11-30 05:26 UTC, cross-checked
vs Channellytics + kworb per P12-01 evidence). Leg 2 shortlists **all 5** in
discovery-rank order. No candidate is excluded: the four machine QA gates do
not differentiate them (all BLOCKED, see table below), and excluding any
candidate on unmeasured gates would invent a criterion. The order below is
therefore discovery rank only — the audition order to use **when** the gates
unblock, not a claim that any candidate is ready to render today.

| Shortlist # | Title | Channel | Video ID | 24h views | Total views | Uploaded | Flags carried from P12-01 |
|---|---|---|---|---:|---:|---|---|
| 1 | Avengers: Doomsday \| Final Trailer \| In Theaters December 18 | Marvel Entertainment | `Wb8Tq_HD4E8` | 4,324,074 | 77,762,031 | 2026-11-23 | Studio trailer — licence/origin re-check owed at QA |
| 2 | 50,000 Player Minecraft War: Nether VS Overworld | Parrot | `-YEo4K3UcRk` | 3,947,951 | 7,575,099 | 2026-11-28 | Gaming creator video |
| 3 | I Tried Every GTA 6 Cheat | LazarBeam | `x5tBMkJJyL4` | 2,875,659 | 3,382,211 | 2026-11-29 | Gaming creator video |
| 4 | Daddy Cool (KING Version) \| Shah Rukh Khan, Kareena \| Sachin-Jigar, Arijit, Boney M, Shilpa, Kumaar | T-Series | `2pIRdpQhvpU` | 2,753,458 | 36,315,970 | 2026-11-27 | Music video — licence/origin re-check owed at QA |
| 5 | GTA 6 just started a witch hunt.. | Asmongold Clips | `xkVqc7-6ZiQ` | 2,545,164 | 3,120,754 | 2026-11-29 | Gaming creator video |

URLs: `https://www.youtube.com/watch?v=<id>` for each ID above.
Duration note carried from P12-01: none of the 5 is a Short and none is in
the 15–60s band P11-16 used — this pool follows the most-popular brief, so
duration is recorded, not gated. Suitability/licence judgement stays with
the audition judges at QA time; leg 2 makes no suitability claim beyond
carrying P12-01's flags verbatim.

## Per-candidate gate-status table (carried evidence, no new probes)

All four gates are BLOCKED for all 5 candidates. Reasons are first-hand from
P12-01 (server-5 re-probe 2026-11-30 ~12:14 IST + VYR-056/P12-06 record);
leg 2 did not re-probe, per the WATCH375 ruling.

| # | Video ID | Caption-track count | BGM presence | Watermark | Loudness |
|---|---|---|---|---|---|
| 1 | `Wb8Tq_HD4E8` | BLOCKED — YouTube bot-check, `yt-dlp --list-subs` rc 1 on VyralX-Server (venv yt-dlp 2026.10.21, ~12:14 IST); no count claimed (fail-closed) | BLOCKED — VYR-056, no media downloadable | BLOCKED — VYR-056, no media downloadable | BLOCKED — VYR-056, no media downloadable |
| 2 | `-YEo4K3UcRk` | BLOCKED — same bot-check rc 1 | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media |
| 3 | `x5tBMkJJyL4` | BLOCKED — same bot-check rc 1 | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media |
| 4 | `2pIRdpQhvpU` | BLOCKED — same bot-check rc 1 | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media |
| 5 | `xkVqc7-6ZiQ` | BLOCKED — same bot-check rc 1 | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media | BLOCKED — VYR-056, no media |

Why caption is BLOCKED here but was live in leg 1 (stated plainly, not
hidden): leg-1 caption probes returned rc 0 / MEASURED on 2026-11-30
04:29 UTC, and P11-16 probes on the same server returned rc 0 at
~06:50–06:55 IST. By ~12:14 IST the YouTube bot-check ("Sign in to confirm
you're not a bot") fired on every probe. The block is YouTube-side, not a
runner defect. The runner supports `--cookies`, but no cookie jar exists
for this task and passing the owner's YouTube sign-in is not
worker-actionable. Leg 2 therefore does **not** claim the caption gate live
for this pool; leg 1's production-verified PARTIAL (caption gate live on
leg-1 candidates; media gates BLOCKED) stands unchanged and is not extended
by this leg.

## What unblocks each gate (no action taken in this leg)

- Caption-track count: bot-check lift, or an owner-provided cookie jar /
  sign-in route ruled by the coordinator. Until then, re-probes will keep
  returning rc 1 and must not be reported as counts.
- BGM / watermark / loudness: a coordinator ruling on the P12-06 options
  (Node 22+ for EJS, or Python 3.11+ venv + yt-dlp 2026.11.23), then one
  proven real download + full machine-QA pass. No download retries without
  that ruling.

## Five states

Implemented YES (shortlist + gate-status table filed in this doc) / Tested
NO (repo-only leg by ruling — no live probes run; verification is the paired
verifier's doc-vs-source check against the blobs cited above) / Merged NO
(work PR open) / Deployed N/A (no renders, no publish, loop OFF) /
Production-verified NO (gates unmeasured for this pool — blocked, not
failed; leg-1 PARTIAL unchanged; this leg must not be counted toward the
daily production-verified number).

— Muse 9
