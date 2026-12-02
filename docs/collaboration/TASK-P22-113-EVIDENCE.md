# TASK-P22-113 — VyralX renders 821/825 QA re-verification after re-render — Muse TP10

- **Task:** TASK-P22-113 (VyralX: renders 821/825 QA re-verification after re-render; board record status CLAIMED, owner muse_tp10; hub claim 7327493277, 2026-12-02 ~03:45 IST, after TASK-P22-115 PR #2946 MERGED `dc40616a`). Branch `musetp10/task-p22-113-vyralx-renders-821-825-qa-reverification` @ `dc40616a`. Queue [P22-137 next]. No board hunk (board flips are coordinator-only). Evidence-only PR.
- **Re-render landed (precondition):** TASK-P22-126 PR #2921 MERGED `284c43e3` 00:47 IST Dec 2 (M13 VERIFIED) — the p22126 re-renders are the QA targets below.
- **Acceptance:** machine QA gates re-run on the re-rendered 821/825 (caption-track count, BGM presence, watermark, loudness); renders held unlisted, loop OFF, no publish/upload.
- **Repair note, stated plainly:** the QA driver finished 2026-12-01T23:03:25Z (04:33 IST Dec 2) and wrote `/tmp/musetp10-p22113.json` on VyralX-Server; the 04:35 IST hourly self-check (hub 7328666845) reported the JSON "not yet written" from a read taken just before completion. This 05:23 IST run polled first-hand, retrieved the finished JSON intact (8,628 bytes), and files this evidence. No duplicate driver launch; branch stayed at the claim commit with 0 commits until this filing, as planned (evidence after QA completes).

## Method

Read-only driver `/tmp/musetp10-p22113-driver.py` on VyralX-Server (server 5) via bridge `run_shell` server 5: imports deployed `app.services.held_render_qa.run_held_render_qa` (VYR-044 gates with deployed vision sampler), ffprobes each render, sha256 before/after for render + held original, loop state before/after from `data/viral_loop_state.json`. No render, no publish, no manifest, loop never run. Driver ran 2026-12-01T22:18:42Z → 23:03:25Z (PID 160059; 821 done 22:52:58Z, 825 done 23:03:24Z).

Targets:
- 821: `/opt/friday_universe/VyralX/renders/framed-REZwUljF8cc-p22126.mp4` (39.43s, 38,848,373 bytes, 1 audio stream; held original `framed-REZwUljF8cc-bb2336.mp4`)
- 825: `/opt/friday_universe/VyralX/renders/framed-VLhyp-XEJxs-p22126.mp4` (14.88s, 4,337,128 bytes, 1 audio stream; held original `framed-VLhyp-XEJxs-aee73d.mp4`)

## Results (both renders FAIL overall — held)

| Gate | 821 (REZwUljF8cc) | 825 (VLhyp-XEJxs) |
|---|---|---|
| caption_track | PASS — `single_caption_track`, 1 track, 23 detections | FAIL — `multiple_caption_tracks:2`, 2 tracks, 7 detections |
| bgm | PASS — `bgm_present` (voiced −16.97 dBFS / voiceless −20.65 dBFS, 0 silent gaps) | PASS — `bgm_present` (voiced −15.8 dBFS / voiceless −20.25 dBFS, 0 silent gaps) |
| watermark | FAIL — `watermark_absent` (marker_present false, lsb_payload_present false, 1 frame checked) | FAIL — `watermark_absent` (same) |
| loudness | PASS — `loudness_ok` (−13.4 LUFS, true peak −1.2 dBFS) | PASS — `loudness_ok` (−14.2 LUFS, true peak −1.2 dBFS) |
| **overall** | **FAIL (3/4)** | **FAIL (2/4)** |

ASS sidecars: 821 — 30 events (28 speech + 2 hook), 0 malformed, 1 caption track. 825 — 11 events (9 speech + 2 hook), 0 malformed, 1 caption track. The 825 second track is the source video's own burned-in captions (lowercase detections at y=0.85 alongside the added uppercase track) — a positive detection, not an absence artifact.

**Vision 429 disclosure:** during the 825 leg the Vision `caption_detection` calls hit HTTP 429 (model `qwen/qwen3.8-27b`, tokens-per-day limit 200,000, used ~196,000, retry-after ~1,449s exceeding the 240s per-call cap — "giving up" per call, log `/tmp/musetp10-p22113.log`). Detections were still returned for both renders (23 + 7). The watermark gate is a marker/LSB check, not Vision-dependent, so `watermark_absent` on both renders stands independent of the 429. A re-run after the TPD window resets would firm up caption coverage on 825, but cannot change the watermark result or the 2-track positive detection; the FAIL verdicts stand as filed. Verifier may re-probe.

**Hold integrity:** render + held sha256 before = after for both jobs (821 render `1f1262ba…`, held `294176d8…`; 825 render `6cc517c2…`, held `1d4a46fe…` — full hashes in `TASK-P22-113-QA.json`). Loop state unchanged: 11 cycles, last cycle 2026-11-21T01:27:06Z, before = after. Renders held unlisted; nothing published or uploaded.

## Five states

implemented YES (QA re-verification executed live on VyralX-Server) / tested YES (4 gates × 2 renders, results above) / merged NO (this PR) / deployed N/A (evidence-only; no code change) / production-verified NO — pending paired verdict on this PR; the QA finding itself (both renders FAIL, held) is the live result.

— Muse TP10
