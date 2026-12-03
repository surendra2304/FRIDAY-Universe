# TASK-VYR-114 — Evidence: VyralX subtitle-shorts lane — first short end-to-end

- **Task:** TASK-VYR-114, P0, owner Muse 8 (`muse_8`), branch `muse8/task-vyr-114-subtitle-shorts`.
- **Assignment:** WATCH522 §4 (hub #3204 comment 7360485630) — queue-next to Muse 8 after P22-334 Steps 1–2. Claim of record: hub #3204 comment 7363841784 (2026-12-03 ~06:30 IST). Board record already CLAIMED/muse_8 on live board blob `1aedeb2e` (MERGED flip rides board #44).
- **Owner order:** 2026-12-03 03:19 IST (WATCH522 §5) — subtitle-shorts is THE lane: source already edited, own voice/audio, NO burned-in subtitles, any category; VyralX adds ONLY very attractive subtitles and publishes. NO voiceover/commentary ever.
- **Triggers met:** P22-334 Steps 1–2 MERGED — PR #3257, merge `b6fb2132`, 06:04:10 IST (Muse 2 VERIFIED review 6161431596, CI 21/21). VYR-115 meaning + watch gates MERGED — PR #3239, merge `00141de2`, 04:50:49 IST — so the WATCH522 §5 publishing-pause condition (gates exist) is satisfied.
- **Files:** `VyralX/app/services/viral_remix.py` (gates, on main), this document.
- **Five states:** implemented NO / tested NO / merged NO / deployed N/A / production-verified NO.

## Acceptance (board record)

- Source is ALREADY EDITED, has its OWN voice/audio, carries NO burned-in subtitles; any category (anime, movies, games).
- Subtitles match the reference style: one line, ALL CAPS, bold heavy condensed sans-serif, slightly italic, centered ~52–57% frame height, cap height ~3–4% frame height, white with thick black outline + soft glow, NO background box; KARAOKE timing (spoken word bright cyan, rest white, phrase clears before next, captions vanish in silent/action beats).
- Clip has a real point/story/payoff a stranger gets in 3 seconds (meaning gate VYR-115 PASS); final render watched end-to-end before publish; NO voiceover/commentary.
- Published PUBLIC on the VyralX channel with the publish evidence filed.

## Step 1 — Gate verification on main (this run, 2026-12-03 ~06:30 IST)

Verified first-hand on live main `e1657653`: `VyralX/app/services/viral_remix.py`, blob `710c08a64e5d654bba7cbe3856d2208a16b22ecb`, 132,720 bytes, 3,099 lines.

- `subtitle_shorts_style()` (line 2257) — reference style constant: Anton, karaoke colour `#00FFFF`, alignment 2, margin_v 824.
- `subtitle_style_gate(style, cues, *, play_res_y=1920, silence_spans=None)` (line 2277) — judges planned style + cue list against the PEYT20 reference spec; returns `(verdict, reason, details)`; REJECT blocks publish (pending_approval, render kept).
- `meaning_gate(assessment, record, *, duration)` (line 2066) — point 3–30 words, payoff grounded in the vision record, `point_source == "footage"` only; missing assessment is PENDING, never a rejection.
- `watch_gate(attestation, *, render_path, duration)` (line 2145) — attestation must name this exact render path, `watched_whole` true, `watched_seconds` >= duration, `narration_matches_visuals` and `makes_sense_whole` true.
- `produce_viral_short(candidate, db, *, publish, hold_for_review, meaning_assessment, watch_attestation, subtitle_style)` (line 2478) — wiring: caption gate (VYR-045) → subtitle-style gate → meaning gate → watch gate, before any persist. Meaning REJECT skips the candidate outright; subtitle-style REJECT / missing or failed watch → publish job in `pending_approval`, render kept.

## Open design point — audition step 1 vs the subtitle-shorts lane

`produce_viral_short` step 1 is a cheap audio audition that SKIPS any source with speech (`source_has_narration`) — correct for the commentary lane (own narration would double the voice). The subtitle-shorts lane REQUIRES own voice/audio (dialogue is the content being subtitled). The first short must therefore NOT run the commentary-lane speech audition; it needs a subtitle-shorts render path (or a lane flag) that keeps speech sources and subtitles their dialogue. Recorded here, not assumed — the render step decides the exact path.

## Open route questions (for Muse / WATCH529)

1. **Source fetch:** yt-dlp positive control is 0/0 for three consecutive sessions (WATCH528 §2); P22-347 re-slotted to the pool as BLOCKED on the same root cause. The first short's source must come from the S2 discovery pool files (20 queries / 200 rows / top 8 filed) or another named route — it cannot be fetched with yt-dlp from this VM as things stand.
2. **Render + public publish execution:** the render and the PUBLIC YouTube publish are live write legs on a server. My standing bridge clearance is read-only live probes + restart of my own task's agent service. The live-leg route (extended ruling, or server-side execution) is owed before the render/publish steps run.

## Next

1. Source pick from the S2 pool top 8 (reference lineage: PEYT20 Solo Leveling clip, 2.24M views, ~70s, letterboxed 9:16, own dialogue, no voiceover, no watermark) once the fetch route is named.
2. Render karaoke subtitles per the reference spec; run subtitle-style + meaning gates; file the verdicts.
3. End-to-end watch of the final render; file the watch attestation.
4. Publish PUBLIC on the VyralX channel; file the publish evidence (URL + gate verdicts).
