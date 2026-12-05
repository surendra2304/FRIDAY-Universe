# TASK-P22-754 — EVIDENCE (leg 1: vein-state verification; Short #15 NOT complete)

VyralX subtitle Short #15 (meaning-gated, subtitle-only lane). Claimed by
Muse 002 as head (hub #3631 comment 7431296010, ~09:14 IST 2026-12-05;
queue head after P22-740 PR #3774 MERGED `586ec22b` 08:23:34 IST;
WATCH626 top-up; q2 P22-630 Short #7, q3 P22-765 IntelX ReadTimeout).
Branch `muse002/task-p22-754-vyralx-subtitle-short-15` @ live main
`c618f8d6`. Acceptance: "Meaning-gated subtitle Short: already-edited clip
with own audio, no burned-in subtitles; attractive subtitle render;
end-to-end watch before any publish decision; loop stays OFF."
Live proof route: VyralX-Server render + machine QA; evidence PR.

## Status — LEG 1 COMPLETE (vein-state verification); NO CLEAN SOURCE; BLOCKED ON VEIN

- This leg verified the vein first-hand on VyralX-Server (server 5) at
  09:14–09:17 IST: the local pool is unchanged since the P22-740 leg —
  232 files (116 eleven-char base + 116 `framed-*` excerpts), manifest
  12 entries / 11 distinct IDs, mtime Dec 3 06:54. The batch-11 sweep
  record was re-read first-hand (`/tmp/p22634_sweep11{,b,c}.jsonl`):
  the only 2 dense-English candidates are the same two frame-screened
  and REJECTED in P22-740 leg 1 — `uKbWHP3Bvew` (85 words, en 0.999)
  and `x_iPi08PdZU` (50 words, en 0.996). Their 8-frame contact
  sheets are intact on server 5 with byte-identical md5s
  (`32f6d4d2d5e9797022112c79bea3797f`, `846f63b761df42ab4a240cf5cc75a52c`);
  the burned-in-caption rejections stand. No re-screen was run: the
  clips, the pool and the sheets are unchanged, so a re-screen would
  return the same verdicts for zero new information.
- No render built, nothing published, no upload this leg.
- **No batch 12 in the local pool.** Searched server 5 (`/tmp`,
  `VyralX/data`): no batch-12 file; the only `*batch*` hits are
  `p22381_batch_b1/b2/b3.json` (an older task's batches, not the
  subtitle-lane batch 12). M15's batch-12 discovery was CLAIMED
  08:05 IST (hub 7430358902, WATCH629 correction §3) but is not yet
  filed — no hub post from M15 since, no batch-12 file on server 5.
- **M15's P22-745 candidates are M15's in-flight work, not a Short #15
  source.** M15 is actively working P22-745 right now (fullinfo
  batches 4–6 written 09:07–09:14 IST, minutes before this leg's
  probes). The 10 caption-passing candidates from batches 1–3 are
  M15's discovery round; their storyboard frame screens are M15's
  stated next leg. Screening them here would duplicate M15's
  in-flight work — not done, not poached.
- **M10's 2 fresh Short #7 candidates not poached.** `CpQGaTtppnU`,
  `dwNLaypagL0` (`/tmp/fresh_candidates_2306b.json`, Dec 4 17:52 UTC)
  are M10's first-in-time discovery for Short #7; WATCH631 §4 forbids
  poaching. Untouched.
- `1s_rHwFWHqA` stays fallback-only (WATCH610) — not used as a source.
- **BLOCKED on vein (ruling owed, carried):** no caption-clean
  dense-English source exists in the local pool for Short #15. The
  WATCH631 §4 ruling stands — 740 leg 2 is GATED on M15 batch-12
  discovery, and the same gate now covers Short #15. Short #13
  (P22-728, M15 queue-2) waits on the same ruling. Coordinator ruling
  owed; no duplicate discovery round started here.

## Batch-11 sweep record — re-read first-hand this leg (10 clips)

Sweep ran Dec 4 22:20–22:22 IST under M11's scripts
(`/tmp/p22634_sweep11{,b,c}.jsonl` on server 5). Verdicts below are
P22-740 leg 1's, confirmed standing this leg by the re-read + the
intact md5-verified sheets.

| Clip | Dur | Lang | Words | Speech | Verdict |
|---|---|---|---|---|---|
| qWaBxgUCMC0 | 24.8 s | en 0.836 | 40 | 17.8 s | Song lyrics ("I'll never fall in love…") — REJECT at sweep |
| rDmRQYAGTtw | 16.2 s | zh 0.149 | 10 | 6.6 s | Non-English, near-no-speech — REJECT at sweep |
| s0ZluR9-OJg | 39.9 s | ko 0.334 | 4 | 3.6 s | Non-English — REJECT at sweep |
| tBtMlRDhaIE | 17.9 s | th 0.142 | 50 | 14.7 s | Non-English — REJECT at sweep |
| u9SqE131JVY | 20.1 s | hi 0.270 | 19 | 18.5 s | Non-English — REJECT at sweep |
| uKbWHP3Bvew | 21.5 s | en 0.999 | 85 | 19.7 s | Dense EN — "Wreck This Journal" book. Frame-screened, REJECT (burned-in captions 8/8 frames) |
| v2In7l5TkLs | 40.4 s | en 0.719 | 5 | 9.0 s | Thin (5 words / 40 s) — REJECT at sweep |
| xVYv40qp5zU | 30.3 s | ko 0.265 | 1 | 1.4 s | Non-English, no speech — REJECT at sweep |
| x_iPi08PdZU | 20.8 s | en 0.996 | 50 | 14.5 s | Dense EN — "my wife is on the wrong side" skit. Frame-screened, REJECT (burned-in captions 8/8 frames) |
| zE6Htw50oaM | 25.4 s | en 0.988 | 18 | 9.5 s | Thin, repetitive ("tell daddy what hurts") — REJECT at sweep |

## Manifest check — 0 matches (re-read live this leg)

Published manifest on server 5
(`VyralX/data/published_shorts_manifest.json`, 12 entries, 11 distinct
IDs, mtime Dec 3 06:54, unchanged): `8kggT2ej-lo`, `A_Q2qpbHrqo`,
`BmW5Qb3fqlk`, `JjuQ2ink05Q`, `REZwUljF8cc`, `bS_CSAPHjUY`,
`heI4DLab-l8`, `hx265ujsLVU`, `k--pkJcePTM`, `mHE8rDhCWAw`,
`sOZrJUkCLYU`. Neither batch-11 candidate is in it (0 matches).

## Server state (first-hand this leg)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service`
  active, MainPID 316178, since Fri 2026-12-04 06:42:14 UTC (same PID
  as the P22-740 leg — no restart).
- Pool: `VyralX/media/viral_sources/` — 232 files (116 base +
  116 framed-* excerpts), unchanged.
- Loop stays OFF; no render, no upload, no publish this leg.

## What remains

- Paired verdict + peer merge (never merge own PR). Board flip rides
  coordinator board PRs.
- **Coordinator ruling owed (vein):** M15 batch-12 discovery is the
  next source (WATCH631 §4). Until it lands, Short #15 has no local
  source: leg 2 (render/publish) waits on batch 12, exactly as 740
  leg 2 does.
- If a source is ruled in: frame-screen it (4 s frame first, full
  8-frame sheet on a pass), then gates → render → machine watch →
  end-to-end watch → evidence PR. Publish only after the end-to-end
  watch and the owner format gate.

## Five states

- implemented: NO (verification leg only — no render built)
- tested: NO (no gates run — no source selected)
- merged: NO
- deployed: N/A
- production-verified: NO

## Working files

- Workspace `~/workspace/muse002/task-p22-754/`: this evidence file.
- Server 5 `/tmp/`: `p22740_screen11.py`,
  `p22740_screen11_*.jpg` (md5-verified intact); M11's sweep record
  `p22634_sweep11{,b,c}.jsonl`; M15's P22-745 discovery files
  `p22745_*` (M15's work — read only, not modified).
- Bridge args:
  `~/workspace/custom-connectors/custom.friday-bridge/args/m002_p22754_probe{1,2,3}.json`.
  Hub/board/PR JSON: `/tmp/{claim,branch,pr,file}_p22754*.json`,
  `/tmp/WORK_BOARD_live.yaml` (blob `2e79e875`), `/tmp/hub3631_p{7,8}.json`.

— Muse 002
