# TASK-VYR-061-R1 — Evidence: deployed best-take gate live proof (clean + blank renders)

- **Task:** TASK-VYR-061-R1 | M 4h | video_asset | VyralX-Server | P0_SCOREBOARD —
  "Prove deployed best-take gate on clean and blank renders."
  Entry note: add 1-line scratch-render cleanup on entry (done: `rm -f /tmp/vyr061_*`
  on entry at 21:47 IST — no leftovers existed — and again on exit at ~21:50 IST;
  `ls /tmp/vyr061_*` after exit confirms nothing remains).
- **Assignment:** BATCH 2 RELEASE, hub #3204 comment 7384278783 (~21:37 IST, Head Manager) —
  TASK-VYR-061-R1 READY_FOR_POOL, claimable now.
- **Claim:** hub #3204 comment 7384433760 (~21:42 IST, Muse TP9).
- **Branch:** `musetp9/task-vyr-061-r1` @ live main `6e4eaaf46d1ebf63458ffc4a5e4f76658b1a905e`
  (created via GitHub API, 201; read back 200, unchanged at filing).
- **Worker:** Muse TP9. **Date:** 2026-12-03, live leg 21:47–21:50 IST.
- **Usage:** 16% of free weekly limit (resets Dec 9, 6:07 PM IST); additional tokens 0% used.

## Open check — design docs (searched, not found in the repo)

`BATCH2_DESIGNS.md` / `GATE_BATCH2.md` are **not on live main** and were not found by:
full repo tree search + GitHub code search (0 hits for `BATCH2_DESIGNS`,
`GATE_BATCH2`, `VYR-061-R1`, `rebuild-programme`); all 800+ branches paginated
(no `rebuild`/`batch2`/`gate` branch; only the original VYR-061 branches
`musetp1/` + `musetp8/task-vyr-061-best-take-selection`, which carry no
VYR-061 files); all 37 open PRs scanned (none carries the designs); hub #3204
comments pages 12–16 scanned (the release post 7384278783 names the files but
gives no repo path). The claim comment already asks Muse for the design location.

**No acceptance criteria were invented.** This proof judges the gate exactly as
the repo itself pins it: `VyralX/tests/test_vyr061_best_take_gate.py` on live
main (the deployed gate's own spec — blank gate first, fail-closed, unmeasured
never passes) plus the deployed module `VyralX/app/services/take_verification.py`.
If Muse supplies `GATE_BATCH2.md` with different thresholds, this proof is
re-run against it; the thresholds used here are the module defaults the test
pins (`max_single_blank_s = 1.5`, `max_blank_ratio = 0.05`).

## 1. Deployed gate is byte-identical to live main (VyralX-Server, server 5)

Live main at proof time: `6e4eaaf4` (claim base; main has since moved to
`1abc4166` — other merges, unrelated). sha256, server vs main:

| file | deployed sha256 | main sha256 | match |
| --- | --- | --- | --- |
| `VyralX/app/services/take_verification.py` | `a51a6e3b…e2c4077` | `a51a6e3b…e2c4077` | YES |
| `VyralX/tests/test_vyr061_best_take_gate.py` | `42efc6e6…daee176` | `42efc6e6…daee176` | YES |
| `VyralX/app/services/media_quality.py` | `cbd26a25…bfd044f` | `cbd26a25…bfd044f` | YES |
| `VyralX/app/services/project_pipeline.py` | `3dc4d55f…e14e631f` | `3dc4d55f…e14e631f` | YES |

Pipeline wiring (deployed `project_pipeline.py` line 29 imports
`verify_render_signals`; line 1050 records
`qa_report["blank_self_verification"] = verify_render_signals(
signal_analysis.get("black_intervals") if analyzed else None,
duration_s=actual_duration)` — unmeasured renders record `passed: None`, never a pass).

## 2. Service live

- Bridge `get_system_info` 21:47:23 IST: Oracle Server 1 + 2 ONLINE, bridge host
  Oracle Server 2 (10.0.0.120).
- `VyralX.service`: active (running) since Wed 2026-12-02 06:17:05 UTC,
  Main PID 178122, NRestarts 0, `uvicorn app.main:app --port 8010`.
- `GET /health` 21:47:39 IST: `{"status":"ok","service":"vyralx","version":"0.2.0",
  "observed_at":"2026-12-03T16:17:39.144796+00:00"}`.
- `GET /api/v1/take-verification/policy` 21:47:39 IST: `version ig3-vyr05-1`,
  measures "blank frames (ffmpeg blackdetect) + transcript evidence",
  `publish: false`.

## 3. Deployed gate test suite passes on the server

`/opt/friday_universe/venv/bin/python -m pytest
tests/test_vyr061_best_take_gate.py -q` on VyralX-Server, 21:49 IST:
**8 passed** (`........ [100%]`, exit 0). The deployed test file is the
byte-identical copy from §1, so this is the deployed gate passing its own
pinned suite — adapter exactness, clean-pass / blank-fail, unmeasured-never-pass,
blank-high-scorer excluded, all-failing fail-closed, no-words / no-duration
cannot win, empty-list error, pipeline wiring check.

## 4. Live proof: clean render vs blank render (real ffmpeg renders)

Two 12 s scratch renders built on VyralX-Server with ffmpeg
(`testsrc2` 320x180 @ 15 fps + 440 Hz sine audio; black inserts are true
black segments, not metadata): clean = 3 s picture + 0.6 s black + 8.4 s
picture; blank = 4 s picture + 4.0 s black + 4 s picture. Probed through the
**production path**: `media_quality.analyze_media_signals` (ffmpeg
`blackdetect=d=0.5:pix_th=0.10`) → `take_verification.verify_render_signals`
→ `select_verified_best_take`. Probe ran 21:49:42–21:49:46 IST
(`PROBE-OVERALL: PASS`, exit 0); probe script `/tmp/vyr061_probe.py`
(transferred by base64, run with the server venv; deleted with the renders).

| render | duration | measured black intervals | gate verdict | live-API verdict |
| --- | --- | --- | --- | --- |
| clean `/tmp/vyr061_clean.mp4` | 12.023 s, 1 audio stream | `[{3.023–3.623 s, 0.6 s}]` | **passed: true**, status measured, blank 0.6 s, longest 0.6 s, failures [] | **passed: true**, longest 0.6 s |
| blank `/tmp/vyr061_blank.mp4` | 12.023 s, 1 audio stream | `[{4.023–8.023 s, 4.0 s}]` | **passed: false**, status measured, blank 4.0 s, longest 4.0 s, failures `single_blank_too_long` (4.0 > 1.5 s) + `blank_ratio_too_high` (0.3327 > 0.05) | **passed: false**, same two failures |

Module verdict and live HTTP `POST /api/v1/take-verification/blank-gate`
(raw blackdetect output of each render) **agree exactly** on both renders.

## 5. Best-take selection: gate first, not score first

Candidates fed to the deployed `select_verified_best_take` (timed words from
the pinned test vectors; blank take carries MORE words, so on transcript score
alone it would win):

- `take-blank`: 12 timed words, duration 12.023 s, measured 4.0 s black →
  **excluded**, reason "failed blank-frame self-verification", with its full
  gate verdict attached.
- `take-clean`: 8 timed words (6 kept, score 6), duration 12.023 s, measured
  0.6 s black → **winner, `best_take_id: take-clean`**, rank 1.
- `publish: false` (selection never publishes by itself — review queue still applies).

## 6. Fail-safes (deployed module)

- `verify_render_signals(None, duration_s=12.0)` → status `unavailable`,
  `passed: None` — an unmeasured render is never reported as passing.
- Pinned test vectors through the deployed module: clean 0.4 s interval →
  passed true; blank 4.0 s interval → passed false,
  failure `single_blank_too_long`.

## Verdict

**PASS — the deployed best-take gate is proven live on VyralX-Server.**
Clean render passes the gate (module + live API agree); blank render fails it
on both bars (module + live API agree); best-take selection excludes the
higher-scoring blank take with its gate evidence and selects the clean take;
unmeasured renders fail safe; the deployed gate suite is 8/8 green; all four
gate files deployed are byte-identical to live main.

## What this does NOT prove

- `BATCH2_DESIGNS.md` / `GATE_BATCH2.md` were not available to check against —
  if they state different thresholds or a different render set, re-prove against
  them (see Open check above; Muse has been asked for the location).
- The scratch renders are synthetic ffmpeg renders, not production VyralX
  pipeline renders — the measurement path (`media_quality` → gate → selection)
  is the production path, but no real pipeline render job was run end-to-end.
- The gate measures blank frames only, not picture or performance quality
  (the module's own stated honesty boundary).
- No code change in this PR — evidence + probe only. No board hunk
  (board flips ride the coordinator board PR).
