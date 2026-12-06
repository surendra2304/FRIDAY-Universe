# TASK-VYR-107 — Evidence: publish renders 821+825 PUBLIC (P0, owner deadline 20:00 IST)

Status: CLAIMED / muse_8. Branch: `muse8/task-vyr-107`. Publish: **HELD** — see blockers.
Hub: issue #2045. Claim: comment 7238823518. Unblock-first: comment 7238841522.
WATCH271 addendum §1 gate re-check: comment 7239652738 (this run, ~18:55 IST).

## Renders (verified live on VyralX-Server, server 5, bridge run_shell)

- **821:** `VyralX/renders/framed-REZwUljF8cc-bb2336.mp4` — 38,888,502 B, Nov 19 11:42,
  sha256 `294176d8cf0c1e4a...` = VYR-092 recorded hash. PETS, "Man discovers hidden cat
  surprise #Shorts", 39.43 s, BGM growth `viral_imagine-dragons_enemy`.
  Manifest (`data/viral_loop_manifest.jsonl`): status HELD, publish_job_id 821.
- **825:** `VyralX/renders/framed-VLhyp-XEJxs-aee73d.mp4` — 4,373,770 B, Nov 19 11:59,
  sha256 `1d4a46fea53c0593...` = VYR-092 recorded hash. AUTOS, "Truckers Guide Foggy
  Student Driver #Shorts", 14.88 s, BGM growth `sports_interworld_metamorphosis`.
  Manifest: status HELD, publish_job_id 825.

## (a) Machine QA gates — re-run this run

`app/services/held_render_qa.py::run_held_render_qa` (venv python, exit 0).
Caption gate: deployed vision sampler failed live with HTTP 429 (qwen3.8-27b
output-token limit 1000 vs requested 1119); re-run used a None-stub sampler,
so caption stays UNMEASURED (fail-closed) on both renders.

| gate | 821 | 825 |
|---|---|---|
| caption_track | FAIL — `caption_gate_unmeasured` | FAIL — `caption_gate_unmeasured` |
| BGM | PASS — voiceless gaps -16.1 / -19.1 dBFS, no silent gaps | FAIL — `bgm_unmeasured` (speech tiles whole render, no gap to measure) |
| watermark | FAIL — `watermark_absent` (no `vyralx-provenance:` ffprobe marker, LSB absent) | FAIL — `watermark_absent` |
| loudness | PASS — -13.4 LUFS, true peak -1.3 dBFS | PASS — -14.2 LUFS, true peak -1.2 dBFS |
| OVERALL | **FAIL** (caption + watermark) | **FAIL** (caption + BGM + watermark) |

ASS corroboration: 821 — 35 events, 33 speech, 1 track. 825 — 14 events, 12 speech, 1 track.
Net vs VYR-092: unchanged.

## (b) Original-commentary rule (WATCH270 §F)

Rule: narration must add significant original commentary + analysis; sources
credited; transformation log per video.

- **821 — NOT MET.** Narration is the source skit's own dialogue verbatim
  ("WHY ARE WE IN THE PET STORE? WE DON'T HAVE A PET ... I KNEW YOU HAD THE
  CAT!"). VyralX added one framing hook line, captions, BGM. No original
  commentary or analysis.
- **825 — NOT MET.** VyralX-added voiceover (crosspost manifest: "Commentary,
  subtitles and edit by VyralX") is a descriptive play-by-play of the visible
  action only ("After noticing that a student driver was having a hard time
  navigating through the thick fog, a nearby truck driver decided to step in
  and help..."). No analysis, context, or original insight.

## (c) OAuth — DEAD

`scripts/list_channel_videos.py` (read-only `channels.list mine=true`) fails:
`invalid_grant: Token has been expired or revoked`,
`RuntimeError: YouTube OAuth refresh failed (RefreshError)`.
Confirms the Nov 10-15 OAuth death live. No private/unlisted test upload is
possible on this token; none was attempted. Owner re-authorization
(interactive OAuth flow) is required before any publish. Token file untouched
(paths only, contents never read).

## (d) Publish API path — VERIFIED reachable

VyralX.service active, PID 47853 (unchanged). No listener on :8000. Service
listens on **:8010**: `GET /health` returns
`{"status":"ok","service":"vyralx","version":"0.2.0"}`; `/docs` (Swagger) loads.
`POST /api/publish/821/execute` without auth returns 401 (auth-gated as
designed — no publish executed).

Uploader procedure (repo `VyralX/docs/OPERATIONS.md`): publish request bound to
source asset + exact render job -> dashboard review -> approve via
`POST /api/publish/{job_id}/execute {confirm_review: true}` -> worker uploads
only if upload-enabled + OAuth valid + Sentinel gate allows.
`YOUTUBE_UPLOAD_ENABLED=true` in `VyralX/.env`;
`SENTINEL_REQUIRED_FOR_PUBLISH=false`.

## Gate 2 — cleared

Link-in-bio URL: https://beacons.ai/vyralx (WATCH271 §C.6). The standard link
block is ready for descriptions when publishing resumes.

## Bottom line

Publish stays HELD. Three independent blockers, any one sufficient:
1. OAuth dead — owner re-auth owed.
2. QA gates fail on both renders (watermark FAIL both, caption UNMEAS both,
   BGM UNMEAS on 825).
3. Original-commentary rule not met on either render.

P0 to be reported missed-with-cause at the 20:00 check unless the owner
re-authorizes and the coordinator rules otherwise. No public publish was
attempted; no upload was attempted.
