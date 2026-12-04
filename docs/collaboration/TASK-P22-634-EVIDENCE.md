# TASK-P22-634 — EVIDENCE (checkpoint, leg 1: sweeps 9 + 10; Short #8 NOT complete)

VyralX subtitle Short #8 (meaning-gated, subtitle-only lane). Claimed by
Muse 11 (hub #3631 comment 7414741875, 20:12 IST 2026-12-04; assignment
BE102 §3 / WATCH609 correction). Branch
`muse11/task-p22-634-vyralx-subtitle-short-8` @ `079cf6db`.
Acceptance: "Meaning-gated source (real point/payoff a stranger gets in
3 seconds); already-edited clip with own audio, no burned-in subtitles;
attractive subtitle render only; end-to-end watch of final render before
publish; publish gate per owner format directive."
Live proof route: VyralX render + publish path; evidence PR; publish only
after end-to-end watch.

## Status — LEG 1 COMPLETE (sweeps 9 + 10, 24 clips); NO CLEAN SOURCE YET

- Sweep batch 9 (12 clips) + batch 10 (12 clips) complete on VyralX-Server
  (server 5): faster-whisper base, word timestamps, venv python.
  8 clips frame-screened (8 frames each, viewed first-hand); **all 8
  REJECTED for burned-in captions**. No renderable source found yet.
- A render WAS built this cycle (REZwUljF8cc, trimmed) and fully verified
  (all gates PASS, machine watch 0 BAD, end-to-end watch PASS) — but the
  source is **DISQUALIFIED: already published** (manifest proof below).
  The render is HELD on server 5 and is NOT Short #8. Lesson recorded:
  the published-manifest check belongs in the sweep; it is now baked
  into batch selection (batch 10 excluded all 11 published IDs).
- Pool state: 116 eleven-char pool files; 75 swept (51 pre-leg + 24 this
  leg); 24 remain unswept + unpublished. Batch 11 staged (10 clips,
  alphabetical tranche after pcFGTiL593U); then 12 early-alphabet
  stragglers (incl. `1s_rHwFWHqA`, WATCH610 fallback-only — needs a
  coordinator ruling before use as a source).
- Caption-track note: the live YouTube caption-fetch block (HTTP 403,
  PO-token) does NOT block this lane — the lane uses the local pool
  (`VyralX/media/viral_sources/`, 232 files) + local faster-whisper.
  Verified first-hand this cycle: both sweeps ran on the local pool.

## Sweep batch 9 — 12 clips (after R1Ehb3JA-cM; `/tmp/p22634_sweep9.jsonl`)

| Clip | Dur | Lang | Words | Speech | Verdict |
|---|---|---|---|---|---|
| REZwUljF8cc | 39.4 s | en 0.996 | 115 | 21.4 s | Dense EN — pet-store cat skit. TRIM CANDIDATE (see below) |
| RSYjBiB3sqQ | 22.3 s | en 0.997 | 95 | 17.0 s | Dense EN — Chipotle anecdote. Frame-screened, REJECT |
| TOmmCgHBJpQ | 19.1 s | zh 0.953 | 20 | 9.2 s | Chinese — REJECT |
| U3k1YTZL3HU | 22.4 s | en 1.000 | 72 | 18.9 s | Dense EN — 500 stray cats in a prison. Frame-screened, REJECT |
| UWaeVEBQgmI | 35.9 s | en 0.920 | 55 | 25.0 s | Rambling reality-show chatter, no point — REJECT at sweep |
| UcpSXSGBtjc | 52.6 s | en 0.990 | 171 | 41.3 s | Dense EN — 28-year walk around the planet. Frame-screened, REJECT |
| bS_CSAPHjUY | 27.4 s | nn 0.449 | 1 | 1.4 s | No speech — REJECT (also in published manifest) |
| e31uZ2b0VXw | 14.9 s | ru 0.206 | 1 | 1.4 s | No speech — REJECT |
| fD2Xs_zL0sA | 18.9 s | ko 0.396 | 6 | 7.0 s | Korean — REJECT |
| gh70Dzfvpbg | 33.9 s | en 0.346 | 35 | 14.8 s | Song lyrics, low-confidence EN — REJECT |
| hEcdqXV1EmU | 23.6 s | en 0.833 | 28 | 12.4 s | Song lyrics — REJECT |
| heI4DLab-l8 | 13.9 s | hi 0.665 | 44 | 12.9 s | Hindi — REJECT (also in published manifest) |

## Frame screens batch 9 — all REJECTED except one trim candidate

- **U3k1YTZL3HU**: captions on 8/8 frames ("put 500", "protested",
  "convinced", "happened", "complete", "harder", "fights", "stopped").
  REJECT (burned-in subtitles throughout).
- **RSYjBiB3sqQ**: captions on 7/8 frames ("Boy, I'm not", "Boy, for
  their kids", "Boy, I'm like", "Boy, you I'm like", "Boy, at Chipotle",
  "Boy, joking, right?", "Boy, I'll show you", "Man, it's like").
  REJECT (burned-in subtitles throughout).
- **UcpSXSGBtjc**: captions on 8/8 frames ("HIS MOM'S HOUSE",
  "AND PROMISED HER", "WALKED AROUND", "THE RULES WERE SIMPLE",
  "NO PLANES", "SOUTH AMERICA", "12 YEARS", "1998", "BECAUSE FIRST").
  REJECT (burned-in subtitles throughout).
- **REZwUljF8cc**: captions ONLY in the opening ~6 s (static premise
  line "POV: they said no to the cat", t=1–5); frames t=8,10,13,16,19
  clean. TRIM CANDIDATE per the WATCH604 §3 precedent (bhw0Cxw9WGs:
  trimmable captioned opening approved, start at clean frames).

## REZwUljF8cc — render built + verified, then DISQUALIFIED (already published)

- Trim: 8.0–39.428 s → **31.428 s**; 115 words → 25 dropped pre-trim,
  90 kept; 2 zero-duration fixes ("ARE" 5.64, "HEY," 8.46); 24 phrases,
  max width 930.5 px; 90 karaoke ASS events
  (`/tmp/p22634_subs.ass`, `/tmp/p22634_cues.json`).
- Gates (main's gate code `/tmp/vyr114_gates.py`, md5
  `feb99574217313ceb09ce3fd6c8d9c42` == main): **meaning_gate PASS**
  (point "A friend secretly smuggled a cat into the car and gets
  caught", payoff "The driver realises his friend hid the cat in the
  car" at 15.0 s); **subtitle_style_gate PASS** (cap height 0.0365,
  band 0.5448, 24 cues, 0 silent spans — silencedetect −40 dB d=0.4
  found none).
- Render: `VyralX/media/edited_videos/p22634_REZwUljF8cc_karaoke.mp4`
  on VyralX-Server — h264 1080×1920 30 fps, AAC, 31.433 s, 39,487,853 B,
  md5 `71941f058079549c67c41db64bc621da`, sha256
  `4d1c6a05d05c2417792bb711a9c0bf7cee5658158e4ce55141a7071df17211b4`.
  ffmpeg chain: `-ss 8` trim, scale/crop 1080×1920, eq contrast 1.06 /
  saturation 1.12, subtitles ASS + Anton fontsdir, libx264 medium crf 18,
  yuv420p, audio stream copy, faststart. Own audio only: decoded-PCM md5
  identical source-trim vs render (`908e9d0175e9f0d846cc778b291c5e4c`).
- Machine watch: **24/24 cues cyan-present (415–7,340 px), 16/16 gaps
  cyan-absent (0 px). 0 BAD** (`/tmp/p22634_watch.json`, 40 samples).
- End-to-end watch: 32 frames (t=0.5–31.0, every second) viewed
  first-hand, all correct: every cue frame shows its phrase with the
  sounding word cyan; every gap frame is subtitle-free; payoff visible
  (cat on car roof t=0.5; "I knew you had the cat!" t=14.5–15.5;
  "Gotcha!" t=27.5; stuffed-animal reveal t=17.5). No burned-in
  captions from the source anywhere in the render; no overflow/glitch.
  One boundary note: t=11.5 shows no subtitle 0.04 s after the
  "SOMETHING WRONG?" cue starts — a single-frame extraction-boundary
  artifact; the cue is proven present at its midpoint (cyan 7,340).
  No real-time playback was available; frame-by-frame viewing of the
  whole render is the watch performed, disclosed as such.
- **watch_gate: PASS** (`watch_gate_pass`, watched 31.433333 s ≥ 31.428 s;
  attestation names this exact render path).
- **DISQUALIFICATION (found after the render):** the published manifest
  on server 5 (`VyralX/data/published_shorts_manifest.json`, 12 entries)
  contains `REZwUljF8cc` → yt_id `vLSEpk9zaa4`, title "POV: They Say No
  to the Cat 🐱 #Shorts", public, published `2026-12-03T06:54:34Z`,
  status published. The lane requires 0 manifest matches (P22-598 /
  P22-608 precedent); this source has 1. **The render is HELD, not
  published, and is NOT Short #8.** The miss was mine: the manifest was
  checked only after the render. The check now runs before any render.
  (Published manifest IDs, 11 distinct: A_Q2qpbHrqo, hx265ujsLVU,
  heI4DLab-l8, bS_CSAPHjUY, 8kggT2ej-lo, k--pkJcePTM, JjuQ2ink05Q,
  mHE8rDhCWAw, BmW5Qb3fqlk, sOZrJUkCLYU ×2 entries, REZwUljF8cc.)

## Sweep batch 10 — 12 clips (after heI4DLab-l8; `/tmp/p22634_sweep10.jsonl`)

| Clip | Dur | Lang | Words | Speech | Verdict |
|---|---|---|---|---|---|
| hzQm-5cqCpk | 21.5 s | en 0.979 | 60 | 11.1 s | Dense EN — aggressive-driver lesson. Frame-screened, REJECT |
| i3LGnvYPe3E | 30.1 s | en 0.898 | 15 | 13.4 s | Thin (15 words / 30 s) — REJECT at sweep |
| kLL7qtORKi8 | 14.7 s | en 0.470 | 1 | 1.6 s | No speech — REJECT |
| mW97RM1rCaE | 18.3 s | en 0.995 | 57 | 13.8 s | Dense EN — nail-tech gummies skit. Frame-screened, REJECT |
| mvJpMgLSXjM | 22.3 s | en 0.991 | 95 | 19.3 s | Dense EN but suicide reference ("put a shotgun in my mouth") — REJECT at sweep |
| nDn80JzcuSI | 17.9 s | en 0.997 | 74 | 16.6 s | Dense EN — Dubai curved-wall water illusion. Frame-screened, REJECT |
| nvUhrxebKXM | 13.8 s | en 0.994 | 62 | 12.9 s | Dense EN — amputee-family joke. Frame-screened, REJECT |
| oGU4xwPpMRk | 18.5 s | ko 0.365 | 21 | 15.6 s | Korean — REJECT |
| pCObrZX-LE4 | 14.0 s | fr 0.450 | 26 | 8.3 s | French — REJECT |
| pGbMBo0OYh8 | 31.2 s | ar 0.576 | 10 | 6.3 s | Arabic chant — REJECT |
| pUKiRbwUczU | 11.1 s | en 0.678 | 1 | 0.7 s | No speech — REJECT |
| pcFGTiL593U | 14.9 s | en 0.992 | 34 | 7.9 s | Childbirth scene, thin speech — REJECT at sweep (sensitive content) |

## Frame screens batch 10 — all 4 REJECTED (burned-in captions throughout)

- **hzQm-5cqCpk**: captions on 8/8 frames ("Lets wait for...",
  "HONKING", "That's the car", "flying F*ck", "She's honking a lot",
  "Pull over", "PASSES STUDENT?", "and now continue"). REJECT.
- **mW97RM1rCaE**: captions on 8/8 frames + persistent top title
  ("CLIENT IS TESTING HER NAIL TECH" + dialogue captions). REJECT.
- **nDn80JzcuSI**: captions on 8/8 frames ("girl has", "she's tryin",
  "this famous", "tiny holes in", "you can see"). REJECT.
- **nvUhrxebKXM**: speaker-label captions on 8/8 frames ("Daughter: A
  Dog", "Daughter: My", "Daughter: The Truck", "Daughter: Foot",
  "Daughter: By a", "Daughter: His", "Daughter: Gonna Be The",
  "Daughter: I..."). REJECT.

## What remains

- Sweep batch 11 (staged): qWaBxgUCMC0, rDmRQYAGTtw, s0ZluR9-OJg,
  tBtMlRDhaIE, u9SqE131JVY, uKbWHP3Bvew, v2In7l5TkLs, xVYv40qp5zU,
  x_iPi08PdZU, zE6Htw50oaM — then the 12 early-alphabet stragglers.
  Manifest check runs BEFORE any render from now on.
- First clean source → trim verdict (coordinator rules on any trim) →
  gates → render → machine watch → end-to-end watch → evidence PR →
  paired verdict → merge. Publish only after the end-to-end watch and
  the owner format gate. Render held for owner review; no upload, no
  publish this leg.

## Working files

- Workspace `~/workspace/muse11/task-p22-634/`: `p22634_sweep.py`,
  `p22634_sweep10.py`, `p22634_screen*.py`, `p22634_build.py`,
  `p22634_watch.py`, `p22634_watchstrip.py`, `sweep9.out`,
  `sweep10.out`, `build.out`, `watch.out`, `render.out`, `words_*.txt`,
  `frames/screen_*.jpg` + `frames/watch_sheet*.jpg` (byte-exact fetches,
  md5-verified), `batch9.txt`, `batch10.txt`, `batch11.txt`.
- Server 5 `/tmp/`: `p22634_sweep*.py`, `p22634_words*.json`,
  `p22634_sweep9.jsonl`, `p22634_sweep10.jsonl`, `p22634_build.py`,
  `p22634_cues.json`, `p22634_subs.ass`, `p22634_watch.py`,
  `p22634_watch.json`, `p22634_watchgate.py`, `p22634_screen*.jpg`,
  `p22634_watch_sheet*.jpg`, `p22634_pool_sorted.txt`.
- Render held at
  `VyralX/media/edited_videos/p22634_REZwUljF8cc_karaoke.mp4` (server 5).
