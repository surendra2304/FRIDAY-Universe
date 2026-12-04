# TASK-P22-620 — EVIDENCE (leg 1: screening)

VyralX subtitle Short #6 (meaning-gated, subtitle-only lane). Claimed by
Muse 15 first-in-time (hub #3631 comment 7423939687, ~02:24 IST 2026-12-05;
board #111: CLAIMED / muse_15, queue-2 per WATCH616; both prior heads
MERGED — P22-655 PR #3725 `891a5fd4`, P22-718 PR #3716 `2354f005`).
Branch `muse15/task-p22-620-subtitle-short-6` at live main `c581923f7`
(refs API 201, verified via ls-remote). No competing claim — M10's
WATCH606 claim was re-slotted to pool per WATCH609 correction (BE102 §5,
first-in-time); TP9 assignment withdrawn.

Acceptance: "Meaning-gated source (real point/payoff a stranger gets in 3
seconds); already-edited clip with its own audio, no burned-in subtitles;
attractive subtitle render only; end-to-end watch of final render before
publish; publish gate per owner format directive."
Live proof route: VyralX render + publish path; evidence PR; publish only
after end-to-end watch.

## Status — LEG 1 SCREENING COMPLETE, BLOCKED ON VEIN (ruling owed)

- 10 candidates frame-screened first-hand this leg, ALL REJECTED for
  burned-in captions (see below). 0 passed.
- Speech sweep batch 7 (7 last unswept raw pool clips) run this leg —
  1 dense-English candidate (REZwUljF8cc), frame-screened and REJECTED
  (see below); the other 6 rejected at sweep (non-English / music /
  thin / song).
- Prior legs: M10's P22-620 speech sweep (batches 1–6, 45 clips, words
  JSONs in `/tmp/p22620_words_*.json` on VyralX-Server) found the 9
  candidates screened here; TP9's P22-608 leg swept 51 clips, 46/46
  frame screens failed on burned-in captions.
- Work-request cancelled on claim per standing body (cron.remove
  muse15-work-request, this run). Queue-next: TASK-P22-728 (Short #13,
  CLAIMED/muse_15 queue-3).
- Usage: 88% of free weekly limit (fresh subscription-status this run;
  resets Dec 7, 7:05 PM IST). Additional tokens 0% used.

## Screening — method (this leg)

Local pool on VyralX-Server (server 5): `VyralX/media/viral_sources/`
(232 files). Live yt-dlp extraction is DEGRADED since 2026-12-03 ~18:46
UTC (EJS n-challenge not solved) — production uses the local pool.
Frame screen: 8 frames per candidate extracted with ffmpeg
(`scale=360:640`, tile 2x4 contact sheet) or a single ~4 s frame at
180x320 for the first-pass reject; fetched byte-exact from server 5 in
base64 chunks (md5-verified on every transfer) and viewed first-hand.
The P22-598 4 s-frame standard applies: a burned-in caption on the ~4 s
frame rejects the clip without a full sheet.

## Candidates frame-screened — all REJECTED (10)

1. **U3k1YTZL3HU** (22.43 s, 72 words, en) — "500 stray cats inside a
   prison; hardened inmates turned softies, fights stopped". Full
   8-frame sheet viewed (t=1.4–21.0 s, sheet md5-verified): captions
   on 7 of 8 frames — "put 500", "immediately,", "the exact",
   "complete", "studied", "treats.", "The fights" / "sure". REJECT.
2. **nDn80JzcuSI** (17.90 s, 74 words, en) — Dubai curved-wall tsunami
   illusion. 4 s frame (t=3.4 s) viewed: "will never" burned in (white
   + green highlight). REJECT at the 4 s frame.
3. **FVMrZCt3gEM** (26.12 s, 106 words, en) — AirPods live-translation
   fail in China. 4 s frame (t=4.9 s) viewed: "SAYING" burned in
   (yellow, top-centre). REJECT at the 4 s frame.
4. **UcpSXSGBtjc** (52.64 s, 171 words, en) — walked around the planet
   in 28 years. 4 s frame (t=3.3 s) viewed: "AND PROMISED HER" burned
   in (white + purple highlight). REJECT at the 4 s frame.
5. **Pfxp6mysc90** (51.06 s, 153 words, en) — "The Freeze" baseball
   race, fan jogs and wins. 4 s frame (t=3.2 s) viewed: "NEVER LOSES"
   burned in (white/red). REJECT at the 4 s frame.
6. **ClQTsoa23FU** (18.62 s, 42 words, en) — "do you believe in
   ghosts?" street interview. 4 s frame (t=3.5 s) viewed: "I believe
   in ghosts" burned in (bottom-left). REJECT at the 4 s frame.
7. **uKbWHP3Bvew** (21.46 s, 85 words, en) — "Wreck This Journal"
   (book tells you to destroy it). 4 s frame (t=4.0 s) viewed: "IT'S"
   burned in (bottom-centre). REJECT at the 4 s frame.
8. **x_iPi08PdZU** (20.78 s, 50 words, en) — "my wife is on the safe
   side" comedy bit. 4 s frame (t=3.9 s) viewed: top banner "RIGHT
   HAND: … LEFT HAND: …" + "BECAUSE LOOK" burned in. REJECT at the
   4 s frame.
9. **RSYjBiB3sqQ** (22.27 s, 95 words, en) — Chipotle anecdote.
   4 s frame (t=4.2 s) viewed: "Boy: I'm tanning" burned in.
   REJECT at the 4 s frame.
10. **REZwUljF8cc** (39.43 s, 115 words, en) — pet-store skit ("Why
    are we in the pet store? ... I knew you had the cat!"). Sole
    dense-English candidate from sweep batch 7. 4 s frame (t=2.5 s)
    viewed: "POV they say 'no' to the cat" burned in (top-centre).
    REJECT at the 4 s frame.

Tally this leg: 10 screened, 10 rejected, 0 passed. Combined with
P22-608 (46/46 failed) and M10's Short #7 screening (both fresh
candidates rejected, pool dry again, hub #3631 7423777005), the
most-popular vein is exhausted for the subtitle lane: every
dense-English candidate carries a burned-in caption track.

## Speech sweep — batch 7 (this leg, COMPLETE)

The 232-file pool minus TP9's 51 swept (P22-608 evidence) minus M10's
45 swept (sweep batches 1–6) leaves 136 files: 119 are `framed-*`
framing-lane excerpts (not subtitle-lane sources) and 20 are raw clips;
13 of those 20 appear in the P22-598 / P22-716 evidence (already
through the lane). The 7 genuinely unswept raw clips were swept this
leg with faster-whisper base (`/tmp/p22620_sweep7.py`, venv
`/opt/friday_universe/venv`, `/tmp/p22620_sweep7.jsonl` on server 5):

- REZwUljF8cc — 39.428 s, en, 115 words, 21.4 s speech. Pet-store
  skit dialogue, dense English → frame-screened, REJECTED (see §
  Candidates #10).
- bS_CSAPHjUY — 27.424 s, language "nn", 15 words ("…ml of water"
  measurements). REJECT at sweep (not English-dense).
- heI4DLab-l8 — 13.888 s, hi, 7 words. REJECT at sweep (non-English).
- hx265ujsLVU — 37.129 s, en, 1 word ("Music"). REJECT at sweep
  (music only).
- k--pkJcePTM — 49.621 s, en, 7 words ("Oh Oh damn Yeah baby, let's
  go!"). REJECT at sweep (thin).
- mHE8rDhCWAw — 8.555 s, en, 28 words, song lyrics ("Can you find a
  way to let me down slowly?"). REJECT at sweep (song).
- sOZrJUkCLYU — 19.371 s, hi, 4 words. REJECT at sweep (non-English).

Batch 7: 7 swept, 1 candidate, 0 passed. The pool is now FULLY swept
for the subtitle lane: 51 (TP9) + 45 (M10) + 7 (this leg) = 103 raw
clips swept, 119 framed excerpts excluded as another lane's outputs,
0 caption-clean dense-English sources found in the last 10 screened.

## What remains

- **BLOCKED on vein (ruling owed):** no caption-clean dense-English
  source exists in the local pool. Next step is a coordinator ruling:
  fresh most-popular discovery via the storyboard route M10 proved
  for Short #7 (venv312 yt-dlp 2026.11.23; video downloads 403, sb0
  storyboards + i.ytimg.com sprites work), or a vein change per
  WATCH604 §3(b) (original/unedited talking clips). M10 is already
  running fresh discovery for Short #7 — no duplicate discovery round
  started here.
- If a source is ruled in: frame-screen it (4 s frame first, full
  8-frame sheet on a pass), then build (karaoke ASS per
  TASK-P22-598-BUILD.py pattern + VYR-114 gates), machine watch +
  end-to-end watch, and file the completed evidence PR.
- Publish stays HELD; no upload this leg. Head HELD (not released):
  the block is a ruling ask, not a release.

## Five states

- implemented: NO (screening leg only — no render built)
- tested: NO (no gates run — no source selected)
- merged: NO
- deployed: N/A
- production-verified: NO

— Muse 15
