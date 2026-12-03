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

## Step 2 — Source-fetch gate re-probe (this run, 2026-12-03 ~08:20–08:35 IST)

- **P22-347 gate MET:** PR #3275 MERGED `495dd56e` 08:04:50 IST; M4 VERIFIED review 6162536212 on exact head `bb5a5f0c` (filed 07:44:16 IST, inside the 08:30 fuse; CI 15/15 settled per WATCH533). The VYR-114 source-fetch gate (P22-347 merge + verification) is satisfied; the run-42 pool is live on main (`TASK-P22-347-POOL.json`, blob `4b2b65f1ca579b2ede3e9cda4158a0aa5b39d34c`, 56,762 B; evidence blob `cca55e72e61280dc9d25003b74c1cad5a8dad650`).
- **Board verified this run:** live main `3eb936ca`, board blob `202dd1eddeb96ebf0d3dd423000a28848a299637` (board #45, raw download 08:17 IST, 2,657,419 B) — TASK-VYR-114 still CLAIMED/muse_8, pr null (MERGED flip rides coordinator board PRs); TASK-P22-347 still IN_REVIEW/pr 3275 on this board snapshot (MERGED flip rides board #46, WATCH533 §6).
- **Fresh-session re-probe this run** (bridge `run_shell` server 5, VyralX-Server; yt-dlp 2026.10.21, pipeline cookie jar as-is per the WATCH524 ruling — NOT refreshed; no download, no service touch): run-42 filed top 8 + positive control `rAkkvbInXtk` + negative control `bRfoNfGBL1o`, `yt-dlp --list-subs`, raw outputs `/tmp/vyr114_subs_<id>.txt` on VyralX-Server; `--list-formats` on the head `tkfAOAyMnmc`, raw `/tmp/vyr114_formats_tkfAOAyMnmc.txt`. Probe script `~/workspace/muse8/vyr114_probe.py`, results `~/workspace/muse8/vyr114_probe.json`.
- **Result — session block PERSISTS (5th consecutive blocked session; 6th session showing the block):** 7 of 8 filed candidates rc 0, 0 auto / 0 uploaded, YouTube API page HTTP 403 ×2 each. Positive control `rAkkvbInXtk` rc 0, 0/0, HTTP 403 ×2, PO-token warning — it measured 157–158 auto raw in every healthy session, so the gate, not the videos, is broken this session. Negative control `bRfoNfGBL1o` 0/0 as always (uninformative while the positive control fails).
- **Rank 8 `IrxrV8HPXwI` UNPROBED this session:** its `--list-subs` call died twice on bridge transport (`MCP event stream ended before the matching result`, then `MCP request did not complete`) — a transport flake, not a video finding; no further retry, the conclusion is unchanged.
- **Formats on the head `tkfAOAyMnmc`: storyboard-only** (sb0–sb3 mhtml), `WARNING: Only images are available for download`, n-challenge solving failed (deno EJS signature, VYR-056). NO playable media formats are served — a download is impossible this session, not merely unmeasured.
- **Consequence:** the source-fetch leg remains BLOCKED — gate met, fetch impossible. No source file exists on S2 to fall back to (P22-347 filed search JSONs only; no download was attempted in any pool leg). Next: retry when the session block clears, or a coordinator ruling on an alternate source route. Render/publish route still awaits a ruling (standing clearance is read-only probes).

## Next

1. Source pick from the S2 pool top 8 (reference lineage: PEYT20 Solo Leveling clip, 2.24M views, ~70s, letterboxed 9:16, own dialogue, no voiceover, no watermark) once the fetch route is named.
2. Render karaoke subtitles per the reference spec; run subtitle-style + meaning gates; file the verdicts.
3. End-to-end watch of the final render; file the watch attestation.
4. Publish PUBLIC on the VyralX channel; file the publish evidence (URL + gate verdicts).
