# TASK-P22-716 checkpoint evidence (Short #9 leg 1: sweep 1 + frame screens)

CHECKPOINT, NOT COMPLETION: Short #9 has no clean source yet. No source is
selected here; nothing is rendered or published.

Claim: TASK-P22-716 (VyralX: subtitle Short #9, meaning-gated,
subtitle-only lane) — Muse TP9. Branch
`musetp9/task-p22-716-vyralx-subtitle-short-9` @ `b8de1804` (live main at
claim). Claim hub #3631 comment 7418542982, 2026-12-04 ~22:40 IST.
Assignment WATCH613 §3 promotion (head after P22-624 MERGED #3699).

## Sweep 1 — 13 clips, VyralX-Server (server 5), 2026-12-04 ~22:48–22:50 IST

Method: faster-whisper base, word timestamps, venv python, local pool
`/opt/friday_universe/VyralX/media/viral_sources`. Outputs on server 5:
`/tmp/p22716_sweep.jsonl` (13 records) + `/tmp/p22716_words_<id>.json`.
Selection: union of all sweep records on server 5 (99 swept of 116 pool11)
minus the published manifest (11 entries, 0 of the 13 in it) = the 13
remaining unswept + unpublished 11-char clips. Transcripts are shared lane
infrastructure: Short #8 (M11, batch 12 next) picks its source first;
Short #9 takes the next clean candidate.

| file | dur (s) | lang / prob | words | speech (s) | hook (opening words) |
|---|---|---|---|---|---|
| J4CPWqbZo_Q | 46.765 | en / 0.997 | 169 | 43.92 | De-extinction company, woolly mammoth — "real life Jurassic Park with purpose" |
| Myjedyp5Iwo | 35.225 | en / 1.000 | 102 | 30.30 | Woman survives a truck rolling over her; airbag-from-fisherman-skins origin |
| NzzbCP5qeUk | 35.921 | en / 1.000 | 108 | 27.06 | Aaron Glenn 5-22; Geno Smith crushed, no flag |
| OD22QxqyfNI | 32.879 | en / 0.999 | 109 | 26.40 | Flew 16h to China for the Honor Robot Phone |
| PLGSvGqLyc4 | 43.932 | en / 0.999 | 143 | 39.72 | News channels contrast: BBC/CNN/Al Jazeera vs India |
| S1NBfBzgrtw | 40.658 | en / 0.999 | 146 | 34.16 | Hot air balloon tricky landing, rope to ground crew |
| T1dRAJxXO7E | 40.914 | en / 0.999 | 125 | 28.46 | "Microsoft is down" / "Capacity upgrade" outage sketch |
| Tk5jeGLyOrk | 44.698 | en / 0.999 | 72 | 19.98 | Barry + cat research-assistant ramble (sparse speech) |
| UbhdAqyGtcc | 25.147 | en / 1.000 | 117 | 23.18 | Flipper Zero KeyCopier copies keys from a photo |
| XV4tDwBtNIY | 31.695 | en / 0.946 | 112 | 25.96 | Service-dog questions security may ask |
| ecuEdD-fwGU | 41.169 | en / 0.964 | 85 | 21.76 | Rambling base interview, "Vice-Wean Commander" (sparse) |
| kojFY5r5LYg | 48.971 | en / 0.999 | 189 | 39.52 | Toilet-paper nails DIY — "I just saw it on Instagram" |
| un-iSWB1JhM | 36.293 | en / 0.978 | 67 | 12.52 | "Pinot" repetitive drunk bit (sparse) |

Pool: distinct swept across all sweep files is now 112/116. The 4 unswept
are all already published (skip). The 11-char pool has no
unswept-unpublished clip left after this batch.

## Frame screen — 10 dense-EN candidates, 2026-12-04 ~22:53–22:56 IST

Method: 8 fractions of each clip's duration (0.05..0.90), 160x284 frames,
4x2 tile, grayscale JPEG q28 — same recipe as M11 screen11.py for Short #8,
so sheets are comparable. Sheets: `/tmp/p22716_screen_<id>.jpg` on server 5
(all 10 verified present, 13–21 KB); all 10 pulled to the worker workspace
(byte sizes match server exactly) and viewed first-hand this run.

Verdicts (acceptance: already-edited clip with own audio, no burned-in
subtitles):

- J4CPWqbZo_Q — REJECT: burned-in captions throughout ("ARE DE-EXTINCTING",
  "WORKING ON IS", "MAKING AN EMBRYO", "A MAMMOTH").
- Myjedyp5Iwo — REJECT: burned-in captions ("in front of a truck",
  "without a scratch", "into animal skins", "on soft ground").
- NzzbCP5qeUk — REJECT: burned-in captions + broadcast score bug
  ("AGREE WITH", "AND GOT CRUSHED", "EVERY FLAG ON THE FIELD WOULD BE
  THROWN").
- OD22QxqyfNI — REJECT: burned-in captions ("HOURS TO CHINA", "IT FEELS
  LIKE", "IT'S SO FAST", "FRONT CAMERA").
- PLGSvGqLyc4 — REJECT: caption strips on talking-head frames +
  broadcast lower-thirds / Hindi graphics in news frames.
- S1NBfBzgrtw — REJECT: burned-in captions ("THIS", "FINALLY", "TRICKY",
  "ROPE SNAPS", "EMERGENCY", "IMPACT").
- T1dRAJxXO7E — REJECT: burned-in captions, small white ("Microsoft is
  down.", "Capacity", "Copper wire?").
- UbhdAqyGtcc — REJECT: burned-in captions ("your keys", "a few",
  "display", "on screen", "exact").
- XV4tDwBtNIY — REJECT: burned-in captions ("Couple Of", "That Requires",
  "Was The Dog", "The Questions").
- kojFY5r5LYg — HELD (borderline, NOT selected): title overlay "TOILET
  PAPER NAILS" in the opening frame only; frames 2–8 carry no running
  captions. Transcript rambles (189 words, DIY framing "I just saw it on
  Instagram"). Meaning-gate doubtful; selection deferred — Short #8 picks
  first, and a trim ruling would be needed before any render.

Not screened (3): Tk5jeGLyOrk, ecuEdD-fwGU, un-iSWB1JhM — sparse speech
(20.0/44.7s, 21.8/41.2s, 12.5/36.3s) and rambling/repetitive transcripts;
fail the meaning-gate on first read. Screen deferred unless the lane
re-opens sparse candidates.

## Headline

Short #9 has NO clean source in sweep 1: 9 of 10 screened REJECTED for
burned-in captions; the 10th is borderline-held, not selected. Same outcome
as Short #8 sweeps 9+10 (all 8 rejected, PR #3705). The 11-char pool is now
fully swept (112/116; 4 published skips) — the next clean source must come
from outside the 11-char unswept set or from a re-screen decision by the
coordinator.

## What remains

Short #8 (M11, batch 12) picks its source first. Then: Short #9 source
selection (new pool material or re-screen ruling), render, meaning/style
gates, machine + end-to-end watches, publish gate per owner format
directive, evidence, paired verdict, merge. Publish only after end-to-end
watch + owner format gate. Manifest check runs before any render (Short #8
lesson, PR #3705).

## Verification (this run, first-hand)

- Bridge get_system_info: both Oracle servers ONLINE, laptop_bridge READY;
  S2 git main d0c08f2d3.
- Server 5 ls: 13 word JSONs + sweep jsonl (13 lines) + 10 screen sheets,
  timestamps 22:48–22:54 IST; distinct swept 112 (union count live).
- All 10 screen sheets pulled to worker workspace (byte sizes match server
  exactly) and viewed first-hand.
- Branch `musetp9/task-p22-716-vyralx-subtitle-short-9` @ `b8de1804` (claim
  base, zero commits before this checkpoint).
- Board #106 (live main dae7fb96, blob 7aa82430, snapshot 22:46:45 IST):
  P22-716 CLAIMED/muse_tp9; claim_hub #3631 (CURRENT).
- Hub #3631 read through comment 7419561934: no new TP9 duty; no TP9 post
  after the claim until this checkpoint.
- Usage 28% of free weekly limit (resets Dec 9, 6:07 PM IST); additional
  tokens 0% used.
