# TASK-P22-740 — EVIDENCE (leg 1: sweep batch 11 screens; Short #12 NOT complete)

VyralX subtitle Short #12 (meaning-gated, subtitle-only lane). Claimed by
Muse 002 as head (hub #3631 comment 7429328637, ~06:59 IST 2026-12-05;
queue head after P22-724 PR #3762 MERGED `bf98ce69` 06:50:38 IST;
WATCH616 top-up). Branch
`muse002/task-p22-740-vyralx-subtitle-short-12` @ live main `bf98ce69`.
Acceptance: "Meaning-gated source; already-edited clip, own audio, no
burned-in subtitles; subtitle render only; end-to-end watch before publish
(sequel of Short #11, P22-733)."
Live proof route: VyralX render + publish path; evidence PR; publish only
after end-to-end watch.

## Status — LEG 1 COMPLETE (batch 11 screens); NO CLEAN SOURCE; BLOCKED ON VEIN

- Sweep batch 11 (10 clips) complete on VyralX-Server (server 5):
  faster-whisper base, word timestamps, venv python. 2 dense-English
  candidates frame-screened first-hand this leg (full 8-frame sheets);
  **both REJECTED for burned-in captions**. No renderable source found.
- No render built, nothing published, no upload this leg.
- **Pool fully swept.** M15's first-hand accounting (P22-620 evidence):
  51 (TP9) + 45 (M10, batches 1–6) + 7 (batch 7) = 103 raw clips swept,
  plus the 13-clip P22-598 / TP9 set = 116 = every eleven-char base
  pool file. Verified this leg: pool holds 232 files = 116 eleven-char
  base files + 116 `framed-*` excerpts (another lane's outputs). There
  is no batch 12 in the local pool: M11's "12 early-alphabet stragglers"
  were inside M10's batches 1–6 / TP9's 51 (e.g. `-RtMQBHIH_Y` was
  batch-8 REJECT, drug anecdote).
- **BLOCKED on vein (ruling owed, carried):** no caption-clean
  dense-English source exists in the local pool. M15's ruling ask
  (P22-620 evidence) stands — WATCH628 carries no vein ruling. Next
  step is a coordinator ruling: fresh most-popular discovery via the
  storyboard route M10 proved for Short #7, or a vein change per
  WATCH604 §3(b) (original/unedited talking clips). No duplicate
  discovery round started here: M10 already holds 2 fresh candidates
  for Short #7 (`CpQGaTtppnU`, `dwNLaypagL0`,
  `/tmp/fresh_candidates_2306b.json`, Dec 4 17:52 UTC) and screens them
  next; they are M10's first-in-time discovery and are not poached.
- `1s_rHwFWHqA` stays fallback-only pending a coordinator ruling
  (WATCH610) — not used as a source.
- Short #11 (P22-733, M15 queue-3) and Short #9 (P22-716, TP9 head)
  are still in flight on other workers; this leg does not touch their
  clips. TP9's in-flight set (13 clips) is P22-598's adjudicated set
  (12 rejected + `kojFY5r5LYg`, Short #4's held render) — not reused.

## Sweep batch 11 — 10 clips (record re-read first-hand this leg)

Sweep ran Dec 4 22:20–22:22 IST under M11's scripts
(`/tmp/p22634_sweep11{,b,c}.py`, faster-whisper base, word timestamps;
`/tmp/p22634_sweep11{,b,c}.jsonl` + `/tmp/p22634_words11{,b,c}_*.json`
on server 5). Manifest-checked before the sweep (M11's script header:
0 matches, live 22:13 IST). Verdicts below are this leg's, from the
sweep records read first-hand.

| Clip | Dur | Lang | Words | Speech | Verdict |
|---|---|---|---|---|---|
| qWaBxgUCMC0 | 24.8 s | en 0.836 | 40 | 17.8 s | Song lyrics ("I'll never fall in love…") — REJECT at sweep |
| rDmRQYAGTtw | 16.2 s | zh 0.149 | 10 | 6.6 s | Non-English, near-no-speech — REJECT at sweep |
| s0ZluR9-OJg | 39.9 s | ko 0.334 | 4 | 3.6 s | Non-English — REJECT at sweep |
| tBtMlRDhaIE | 17.9 s | th 0.142 | 50 | 14.7 s | Non-English — REJECT at sweep |
| u9SqE131JVY | 20.1 s | hi 0.270 | 19 | 18.5 s | Non-English — REJECT at sweep |
| uKbWHP3Bvew | 21.5 s | en 0.999 | 85 | 19.7 s | Dense EN — "Wreck This Journal" book. Frame-screened, REJECT |
| v2In7l5TkLs | 40.4 s | en 0.719 | 5 | 9.0 s | Thin (5 words / 40 s) — REJECT at sweep |
| xVYv40qp5zU | 30.3 s | ko 0.265 | 1 | 1.4 s | Non-English, no speech — REJECT at sweep |
| x_iPi08PdZU | 20.8 s | en 0.996 | 50 | 14.5 s | Dense EN — "my wife is on the wrong side" skit. Frame-screened, REJECT |
| zE6Htw50oaM | 25.4 s | en 0.988 | 18 | 9.5 s | Thin, repetitive ("tell daddy what hurts") — REJECT at sweep |

## Frame screens batch 11 — both REJECTED (viewed first-hand this leg)

Method (M11's `/tmp/p22634_screen11.py`, re-run under this leg as
`/tmp/p22740_screen11.py`): 8 frames per candidate at fractions
0.05–0.90 of duration, 160×284 grayscale, 4×2 contact sheet.
Sheets fetched byte-exact from server 5 (md5-verified) and viewed
first-hand.

- **uKbWHP3Bvew** (21.455 s; frames t≈1.1, 3.2, 5.8, 8.6, 11.2, 13.9,
  16.5, 19.3 s; sheet `/tmp/p22740_screen11_uKbWHP3Bvew.jpg`,
  14,514 B, md5 `32f6d4d2d5e9797022112c79bea3797f`): burned-in
  single-word captions on **8/8 frames** — "INSTRUCTIONS", "OF",
  "GIVES", "YOU", "YOU", "AND" — plus printed book text ("POKE HOLES
  IN THIS PAGE USING A PENCIL", "CRACK THE SPINE"). REJECT
  (burned-in subtitles throughout). Corroborates M15's 4 s-frame
  reject (P22-620 evidence §Candidates #7: "IT'S" at t=4.0 s).
- **x_iPi08PdZU** (20.782 s; frames t≈1.0, 3.1, 5.6, 8.3, 10.8, 13.5,
  16.0, 18.7 s; sheet `/tmp/p22740_screen11_x_iPi08PdZU.jpg`,
  22,390 B, md5 `846f63b761df42ab4a240cf5cc75a52c`): burned-in
  captions on **8/8 frames** — persistent top banner "RIGHT HAND: …
  LEFT HAND: …" on every frame, plus mid captions "MY WIFE IS ON",
  "HER SAFE SIDE", "<HUBBY EXPLAINS WHY RIGHT SIDE IS", "I CAN'T
  SAVE HER", "LEFT OVER". REJECT (burned-in subtitles throughout).
  Corroborates M15's 4 s-frame reject (P22-620 evidence §Candidates
  #8: top banner + "BECAUSE LOOK" at t=3.9 s).

## Manifest check — 0 matches (re-read live this leg)

Published manifest on server 5
(`VyralX/data/published_shorts_manifest.json`, 12 entries, 11 distinct
IDs, mtime Dec 3 06:54, unchanged since M11's leg): `8kggT2ej-lo`,
`A_Q2qpbHrqo`, `BmW5Qb3fqlk`, `JjuQ2ink05Q`, `REZwUljF8cc`,
`bS_CSAPHjUY`, `heI4DLab-l8`, `hx265ujsLVU`, `k--pkJcePTM`,
`mHE8rDhCWAw`, `sOZrJUkCLYU`. Neither batch-11 candidate is in it
(0 matches). The check runs before any render, per the Short #8
lesson.

## Server state (first-hand this leg)

- VyralX-Server (server 5, `ip-172-26-12-48`): `VyralX.service`
  active, MainPID 316178, since Fri 2026-12-04 06:42:14 UTC.
- Pool: `VyralX/media/viral_sources/` — 232 files (116 base +
  116 framed-* excerpts), unchanged count since M11's leg.
- No render built this leg; no upload, no publish. Render-held /
  owner-review gate stands; loop stays OFF per standing state.

## What remains

- Paired verdict + peer merge (never merge own PR). Board flip rides
  coordinator board PRs.
- **Coordinator ruling owed (vein):** fresh-discovery route (M10's
  storyboard/venv312 proof) vs vein change per WATCH604 §3(b).
  Until it lands, the Short lane has no local-pool source: Short #12
  (this task), Short #13 (P22-728, M15 queue-2) and Short #15
  (P22-754, M002 queue-3) all wait on the same ruling.
- If a source is ruled in: frame-screen it (4 s frame first, full
  8-frame sheet on a pass), then gates → render → machine watch →
  end-to-end watch → evidence PR. Publish only after the end-to-end
  watch and the owner format gate.

## Five states

- implemented: NO (screening leg only — no render built)
- tested: NO (no gates run — no source selected)
- merged: NO
- deployed: N/A
- production-verified: NO

## Working files

- Workspace `~/workspace/muse002/task-p22-740/`: `frames/` (both
  contact sheets, md5-verified), sweep/screen probe records.
- Server 5 `/tmp/`: `p22740_screen11.py`, `p22740_screen11_*.jpg`,
  `p22740_11f_*_*.jpg` (16 frames); M11's sweep record
  `p22634_sweep11{,b,c}.jsonl` + `p22634_words11{,b,c}_*.json`;
  gate code `/tmp/vyr114_gates.py` (md5
  `feb99574217313ceb09ce3fd6c8d9c42`, unchanged, not run — no source).

— Muse 002
