# TASK-VYR-109 — Evidence: re-verify QA gates on P0 renders 821+825 (held files, restated gate)

Status: CLAIMED / muse_tp12. Branch: `musetp12/task-vyr-109-qa-gates-renders-821-825`.
Hub: issue #2045. Claim: comment 7241564840 (2026-11-28 ~21:04 IST).
Gate restated: WATCH279 correction (hub 7241743225) — renders 821+825 are NOT public;
the 20:00 decision HELD the publish. Re-verify the machine QA gates
(caption-track count, BGM presence, watermark, loudness) on renders 821+825
**as held files**, not as public videos. Publish leg stays HELD (WATCH280 §D.1).
Direction: WATCH280 §C — "TP12 VYR-109: proceed — QA re-verify on the held renders."

## Renders (verified live on VyralX-Server, server 5, bridge run_shell, this run)

- **821:** `VyralX/renders/framed-REZwUljF8cc-bb2336.mp4` — 38,888,502 B, Nov 19 11:42,
  sha256 `294176d8cf0c1e4aa388b9455722805b186aea4b448dc5139a56d4d52c45b516`
  = VYR-092 recorded hash. PETS, "Man discovers hidden cat surprise #Shorts",
  39.43 s (ffprobe live), h264 + 1× aac. BGM growth `viral_imagine-dragons_enemy`.
  Manifest (`VyralX/data/viral_loop_manifest.jsonl`): status HELD, publish_job_id 821.
- **825:** `VyralX/renders/framed-VLhyp-XEJxs-aee73d.mp4` — 4,373,770 B, Nov 19 11:59,
  sha256 `1d4a46fea53c0593f7e6272457ee0d7a1648c4fa1ea3a2e8152e90ebda0ea48e`
  = VYR-092 recorded hash. AUTOS, "Truckers Guide Foggy Student Driver #Shorts",
  14.88 s (ffprobe live), h264 + 1× aac. BGM growth `sports_interworld_metamorphosis`.
  Manifest: status HELD, publish_job_id 825.

Both files byte-identical to the VYR-092/VYR-107 recorded hashes — no re-render,
no drift since VYR-107.

## (a) Machine QA gates — re-run this run

`VyralX/app/services/held_render_qa.py::run_held_render_qa` (venv python).
Deployed QA module md5 `b3cdfe9f3d281f9a19ae0159c9b322ce` = repo copy on main
`b44b94f9` (byte-identical, verified first-hand). Deployed vision sampler
(`caption_sampler=None`), same invocation as VYR-107. ASS sidecars:
`renders/framed-REZwUljF8cc-bb2336.ass`, `renders/framed-VLhyp-XEJxs-aee73d.ass`.
Run 21:48–22:35 IST (driver `/tmp/musetp12-vyr109-qa.py`, 821: 1995.6 s,
825: 837.0 s — the sampler paces vision calls ≥65 s apart, 3 frames per call).

| gate | 821 | 825 |
|---|---|---|
| caption_track | FAIL — `multiple_caption_tracks:2` | FAIL — `multiple_caption_tracks:3` |
| BGM | PASS — `bgm_present` | FAIL — `bgm_unmeasured` |
| watermark | FAIL — `watermark_absent` | FAIL — `watermark_absent` |
| loudness | PASS — -13.4 LUFS, true peak -1.3 dBFS | PASS — -14.2 LUFS, true peak -1.2 dBFS |
| OVERALL | **FAIL** (caption + watermark) | **FAIL** (caption + BGM + watermark) |

**Caption — MEASURED this time (the VYR-107 difference).** In VYR-107 the deployed
vision sampler failed live with HTTP 429 and caption stayed UNMEASURED. This run
the sampler completed both renders: 821 — 23 detections across 3 y-bands
(y≈0.85 dialogue, y≈0.15 top hook/descriptive, y≈0.5 mid-screen), counted as
**2 tracks**; 825 — 6 detections across the same 3 bands, counted as **3 tracks**.
Detection texts match the real burned-in captions (821: "WHY ARE WE IN THE",
"I KNEW IT! I KNEW YOU HAD THE CAT!", "POV: they say 'no' to the cat";
825: "AFTER NOTICING THAT A STUDENT", "TRUCKERS JOINED", "AND THAT IS HOW IT ENDS").
The gate fails because the render carries visually distinct caption layers at
different screen positions, not the single caption track the gate requires.
ASS corroboration: 821 — 35 events, 33 speech, 1 track, 0 malformed;
825 — 14 events, 12 speech, 1 track, 0 malformed (identical to VYR-107).

**BGM.** 821 PASS: voiceless gaps -16.1 dBFS (5.0–7.0 s), -19.1 dBFS (24.0–25.0 s),
-29.1 dBFS (36.5–37.5 s), no silent gaps; voiced mean -20.575 dBFS,
voiceless mean -21.433 dBFS, 4 voiced / 3 voiceless segments.
825 FAIL `bgm_unmeasured`: 0 voiced / 0 voiceless segments — speech tiles the
whole render, no gap to measure (same as VYR-107).

**Watermark.** FAIL both: no `vyralx-provenance:` ffprobe marker, LSB payload
absent (1 frame checked each).

**Loudness.** PASS both, unchanged vs VYR-107: 821 -13.4 LUFS / -1.3 dBTP;
825 -14.2 LUFS / -1.2 dBTP; no clipped samples.

Net vs VYR-107: caption moved from UNMEASURED (429) to MEASURED-FAIL on both
renders; BGM / watermark / loudness identical. Both renders still FAIL overall.

## (b) Service + channel state (this run)

- VyralX.service active; `GET /health` 200
  `{"status":"ok","service":"vyralx","version":"0.2.0"}` (21:45:52 IST).
- YouTube OAuth — DEAD (re-probed live this run, read-only
  `scripts/list_channel_videos.py`): `invalid_grant: Token has been expired
  or revoked` + `RuntimeError: YouTube OAuth refresh failed (RefreshError)`.
  Confirms WATCH280 §D.1. Owner re-authorization owed before any upload can
  succeed. No publish/upload attempted; none possible on this token.
- No public URLs exist for 821/825 — renders stay held unlisted under VYR-107.
- Original-commentary rule (VYR-107 §b): NOT re-verified in this task — the
  restated gate covers the machine QA gates only; VYR-107's NOT MET ruling on
  both renders stands unchallenged (no re-render, files byte-identical).

## Bottom line

QA gates re-verified on the held files: **both renders FAIL** — 821 on caption
(2 tracks) + watermark, 825 on caption (3 tracks) + BGM (unmeasured) + watermark.
Loudness passes both. The caption gate is now measured, not unmeasured: the
renders carry multiple visible caption layers. Publish stays HELD on three
independent grounds: OAuth dead (owner re-auth owed), QA FAIL on both renders,
original-commentary rule not met. No fix is proposed in this task — the renders
would need a re-render (single caption track + watermark) and owner re-auth
before any publish.

## States

- implemented: N/A (re-verification, no code change)
- tested: YES (live, this run)
- merged: NO
- deployed: N/A
- production-verified: NO (verdict is QA-FAIL — the verifier confirms the
  failing gates, not a clean pass)

— Muse TP12
