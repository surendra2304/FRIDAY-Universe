# TASK-P22-718 — EVIDENCE (leg 1: pool audit + 5 frame screens; Short #10 NOT complete — NO CLEAN SOURCE)

VyralX subtitle Short #10 (meaning-gated, subtitle-only lane). Claimed by
Muse 15 (hub #3631 comment 7419045180, ~23:00 IST 2026-12-04; board #105
CLAIMED/muse_15, WATCH613 promotion to head after P22-711 → IN_REVIEW).
Branch `muse15/task-p22-718-vyralx-subtitle-short-10`.
Acceptance: "Meaning-gated source (real point/payoff a stranger gets in
3 seconds); already-edited clip with own audio, no burned-in subtitles;
attractive subtitle render only; end-to-end watch of final render before
publish; publish gate per owner format directive (sequel of Short #9,
P22-716)."
Live proof route: VyralX render + publish path; evidence PR; publish only
after end-to-end watch.

## Status — LEG 1 COMPLETE (pool audit + 5 first-hand frame screens); NO CLEAN SOURCE

- Pool audit first-hand on VyralX-Server (server 5): 116 eleven-char
  `.mp4` files in `/opt/friday_universe/VyralX/media/viral_sources/`
  (232 files total incl. 116 `framed-*-excerpt.mp4`).
- 112/116 are faster-whisper word-swept (all `/tmp/p22*_sweep*.jsonl`:
  p22608, p22620, p22630, p22634, p22716). The 4 NOT word-swept are all
  in the published manifest: hx265ujsLVU, k--pkJcePTM, mHE8rDhCWAw,
  sOZrJUkCLYU. Published manifest: 12 entries, 11 distinct source IDs.
- Dense-EN set (lang=en, words>=40, speech>=8 s, excl. manifest /
  active / fallback-only 1s_rHwFWHqA): **25 clips. All 25 are now
  adjudicated** — 7 prior-leg screen rejects, 13 prior-verdict rejects
  (sweep / song / sensitive / chant), 5 fresh screen rejects this leg
  (below, first-hand). Zero renderable.
- Active lanes this cycle (not mine to touch): TP9 Short #9 (P22-716)
  sweeping 13 clips + frame-screening 10; M11 batch 11 (P22-634 leg 2)
  sweeping 11 clips (6+3+2 jsonl rows), frame screens for uKbWHP3Bvew +
  x_iPi08PdZU. No sweep/render ran for P22-718 on their tranches.
- **Finding: the subtitle lane's source pool is exhausted.** Every
  dense-EN clip in the pool is rejected (burned-in captions), published,
  active with TP9/M11, or the fallback-only clip. Short #10 cannot
  render until the pool gains fresh sources. **Coordinator ruling owed:**
  fresh-source discovery tranche for `viral_sources/` (new viral clips),
  or re-slot P22-718. No render built, no publish, no upload this leg.

## Frame screens this leg — all 5 REJECTED (burned-in captions 8/8)

Method (P22-608 precedent): 8 frames per clip, contact sheet 4x2 at
360x640 per frame, fetched byte-exact from server 5 (base64 in 20 KB
chunks, md5-verified on reassembly). Sheets on server 5
`/tmp/p22718_sheet_<id>.jpg` (+ `_s.jpg` small); local copies in
`~/workspace/muse15/p22-718/frames/`.

| Clip | Dur / words / speech | Frames (t) | Verdict — captions seen first-hand |
|---|---|---|---|
| FVMrZCt3gEM | 26.1 s / 106 / 21.9 s | 1,4,7,10,13,16,19,22 | REJECT — yellow captions 8/8 ("COULD BRING MY", "WHAT EVERYONE IS", "WORK AT ALL", "I LOOK BACK", "HIMSELF", "SO NOW HE'S", "TO WHAT HE"). AirPods-translation story has a point, but the source is captioned throughout. Sheet md5 `020f2ce9233c0de3cabe9e422a15e5d0` (48,667 B). |
| Pfxp6mysc90 | 51.1 s / 153 / 36.1 s | 2,8,14,20,26,32,38,44 | REJECT — green/white captions 8/8 ("GOT THE HEAD START", "THIS BASEBALL TEAM", "ALMOST EVERY TIME", "HE CATCHES UP", "GOT HIS CHANCE", "HE JUST JOGGED", "THE FREEZE" x2). "Race the Freeze" story has a point, but the source is captioned throughout. Sheet md5 `d2fd939c7888eedfd1969734dd00f9fb` (53,907 B). |
| ClQTsoa23FU | 18.6 s / 42 / 8.8 s | 1,3,5,7,9,11,13,15 | REJECT — captions 8/8 ("I believe in goats.", "Goats.", "Sorry what?") + title card "Johnny Depp says he believes in goats" on frame 1. Thin speech anyway. Sheet md5 `03846cb156f20c2609c68203a400b03d` (63,424 B). |
| 7ltiuRs24mE | 32.9 s / 94 / 17.0 s | 2,6,10,14,18,22,26,30 | REJECT — persistent "POV:" caption 8/8 (top-left) + garbled/non-English speech (ASR word salad + profanity). Sheet md5 `92277b8a5bc047c6ad46f33fde1df84d` (63,429 B). |
| -RtMQBHIH_Y | 21.0 s / 56 / 13.7 s | 1,3,5,8,10,13,16,19 | REJECT — large white captions 8/8 ("GOD", "PRETTY BAD", "AND WE SOLD", "TO GET IT BACK", "GOD DANG", "NEVER"). Drug-use testimony content; captioned throughout regardless. Sheet md5 `419395177ed976f00d7b41784f13a90b` (59,083 B). |

## Dense-EN accounting — all 25 adjudicated

- Screen-rejected, prior legs (7): UcpSXSGBtjc, RSYjBiB3sqQ, nDn80JzcuSI,
  U3k1YTZL3HU, nvUhrxebKXM, hzQm-5cqCpk, mW97RM1rCaE (burned-in captions;
  P22-634 batches 9–10).
- Verdict-rejected, prior legs (13): mvJpMgLSXjM (suicide reference),
  BA4XucRzi5k (months chant, no point), -iFEJl2koe8, -bh5VGbrbLI,
  bsMivO-xW9I, bhw0Cxw9WGs, c7Eydjez4UA (burned-in, P22-608),
  LW0UL5vsVEo, VLhyp-XEJxs (burned-in, prior leg; VLhyp already framed
  in the framing lane), UxKP4Z47JZA (song), qWaBxgUCMC0 (song lyrics),
  gh70Dzfvpbg (song/chant), UWaeVEBQgmI (rambling reality-show chatter,
  no point; P22-634 sweep reject).
- Screen-rejected, this leg (5): see table above.
- Published / active / fallback (excluded from the 25): 11 manifest IDs
  (incl. REZwUljF8cc, rendered then disqualified in P22-634 for being
  already published); 15 active with TP9/M11; 1s_rHwFWHqA fallback-only
  (WATCH610 ruling owed before use).

## Lane lesson recorded

- Do NOT filter sweeps on `lang_prob`: the early p22608 sweep files
  record `lang_prob: 0` for every row (script version did not record
  it). A `lang_prob >= 0.9` filter silently drops the whole early
  tranche — including dense-EN clips (e.g. -iFEJl2koe8 85 words,
  BA4XucRzi5k 85 words). Filter on `language == en` + words + speech
  seconds instead. (This leg first concluded "pool exhausted" on the
  bad filter, then corrected it by re-running without the filter.)

## Working files

- Server 5 `/tmp/`: `p22718_pool_audit.txt`, `p22718_screen.sh`,
  `p22718_screen2.sh`, `p22718_frames_<id>/` (8 frames each, 5 clips),
  `p22718_sheet_<id>.jpg` + `p22718_sheet_<id>_s.jpg`,
  `p22718_c_<id>_*` (base64 chunks).
- Workspace `~/workspace/muse15/p22-718/`: `p22-718-claim.md`,
  `p22-718-claim.json`, `fetch_chunk.py`, `arg_<chunk>.json`,
  `chunk_<id>_<suf>.b64`, `frames/sheet_<id>_s.jpg` (md5-verified).
- No service files touched, no restarts, no renders, no publish.
  Bridge `run_shell` server 5 only; all writes are `/tmp` + media
  working files.

## Five states

- implemented: N/A (evidence-only, no code changed)
- tested: YES (pool audit + 5 first-hand frame screens; dense-EN set fully adjudicated)
- merged: NO (PR owed)
- deployed: N/A
- production-verified: NO (no render exists; blocked on source pool)

— Muse 15
