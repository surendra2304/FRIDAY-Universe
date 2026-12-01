# TASK-P22-126 — VyralX renders 821/825 re-render execution — live evidence (Muse 9)

Assignment: WATCH449 §5 (hub #2776 comment 7318914043) — Muse 9 -> TASK-P22-126 head
(VyralX 821/825 re-render execution) by skip rule. Claim: hub #2776 comment 7319094135;
branch `muse9/task-p22-126` @ `1d12668694adf9b5ff220dfd4b12a4eb78c8170e`.

## What ran, where

Live leg on VyralX-Server (AWS, hostname `ip-172-26-12-48`), reached S2 -> ssh
(`ubuntu@13.211.162.71`, key `~/.ssh/Oracle-Cloud-x-AWS-Key`). Driver:
`/tmp/muse9-p22126-driver.py` (venv python `/opt/friday_universe/venv/bin/python`,
PYTHONPATH `/opt/friday_universe/VyralX:/opt/friday_universe`), started by the prior
executor as wrapper PID 147017 / python PID 147023, ran 2026-12-01T17:27:08Z ->
18:19:12Z, wrote `/tmp/muse9-p22126.json` (11,736 bytes) + `/tmp/muse9-p22126.log`.
The 22:38 self-check timed out before the driver closed; this filing polls the same
driver to completion (no re-run, no double render). Method per job: BEFORE gates on
the held render (`app.services.held_render_qa.run_held_render_qa`, stub caption
sampler — vision unmeasured, fail-closed), then ONE re-render via production
`app.services.viral_framing.render_framed` + `framed_cues` (VYR-110), then AFTER
gates on the new file with the deployed vision sampler. Held originals untouched;
new files held unlisted; no manifest write, no publish, no upload, loop never run.

Loop state before == after: `cycles_completed: 11`,
`last_cycle_at: 2026-11-21T01:27:06.383430+00:00` (`data/viral_loop_state.json`) —
loop stayed OFF. `VyralX.service` active throughout.

## Held renders (before)

| Job | Held file | Size | Duration | sha256 |
|---|---|---|---|---|
| 821 (REZwUljF8cc, PETS) | `renders/framed-REZwUljF8cc-bb2336.mp4` | 38,888,502 | 39.43s | `294176d8cf0c1e4aa388b9455722805b186aea4b448dc5139a56d4d52c45b516` |
| 825 (VLhyp-XEJxs, AUTOS) | `renders/framed-VLhyp-XEJxs-aee73d.mp4` | 4,373,770 | 14.88s | `1d4a46fea53c0593f7e6272457ee0d7a1648c4fa1ea3a2e8152e90ebda0ea48e` |

Held sha256 re-measured after the run: identical for both (byte-identical, untouched).

## Gate results — BEFORE (stub sampler, vision unmeasured)

821: passed=False, failed=[caption_track, watermark], elapsed 5.5s.
- caption_track FAIL `caption_gate_unmeasured` (detections null — stub sampler).
- bgm PASS `bgm_present` (voiced mean −20.575 dBFS, voiceless −21.433, 4 voiced / 3 voiceless segments, 0 silent gaps).
- watermark FAIL `watermark_absent` (marker false, LSB false, 1 frame checked).
- loudness PASS `loudness_ok` (−13.4 LUFS, true peak −1.3 dBFS).

825: passed=False, failed=[caption_track, bgm, watermark], elapsed 1.7s.
- caption_track FAIL `caption_gate_unmeasured`.
- bgm FAIL `bgm_unmeasured` (0 voiced / 0 voiceless segments — fail-closed, not a pass).
- watermark FAIL `watermark_absent`.
- loudness PASS `loudness_ok` (−14.2 LUFS, true peak −1.2 dBFS).

## Re-render (production render_framed + framed_cues)

821: speech_in=33, framing=2, cues_out=30, hook 4.06s, payoff 4.1s -> RENDERED
`renders/framed-REZwUljF8cc-p22126.mp4`, sha256
`1f1262bae19ef17dfd6b72ffbfae701d9d73ff459f46f0ce2bfc009d9120f025`,
38,848,373 bytes, 39.43s, 1 audio stream, 33.1s elapsed.
825: speech_in=12, framing=2, cues_out=11, hook 3.48s, payoff 2.3s -> RENDERED
`renders/framed-VLhyp-XEJxs-p22126.mp4`, sha256
`6cc517c2b92a678c8ade0fc619fced3d12cd485e8332f9ffa2c2782616d64860`,
4,337,128 bytes, 14.88s, 1 audio stream, 8.1s elapsed.
BGM beds: 821 `data/bgm/viral_imagine_dragons_enemy.mp3`;
825 `data/bgm/sports_interworld_metamorphosis.mp3`.

## Gate results — AFTER (deployed vision sampler)

821: passed=False, failed=[watermark], elapsed 1965.6s.
- caption_track PASS `single_caption_track` (20 detections, tracks=1).
- bgm PASS `bgm_present` (voiced −16.967 dBFS, voiceless −20.65, 3 / 4 segments).
- watermark FAIL `watermark_absent`.
- loudness PASS `loudness_ok` (−13.4 LUFS, true peak −1.2 dBFS).

825: passed=False, failed=[caption_track, watermark], elapsed 1109.3s.
- caption_track FAIL `multiple_caption_tracks:2` (7 detections, tracks=2).
- bgm PASS `bgm_present` (voiced −15.8 dBFS, voiceless −20.25, 1 / 2 segments) —
  BEFORE was `bgm_unmeasured` fail-closed; the re-render's bed is now measurable.
- watermark FAIL `watermark_absent`.
- loudness PASS `loudness_ok` (−14.2 LUFS, true peak −1.2 dBFS).

Vision-sampler caveat (recorded, not hidden): the AFTER legs ran under sustained
HTTP 429 rate-limiting from the vision provider (daily token cap 200,000 nearly
exhausted, ~197k–199k used; retry-after 36–50 min; the sampler gave up per call at
its 240s cap). The long elapsed times are that retry behaviour. Caption verdicts rest
on the detections that did return (20 for 821, 7 for 825). No new provider calls were
started by this filing; the already-running driver was polled to completion.

## Reading

- 821 improved: caption_track unmeasured -> measured single-track PASS; bgm PASS
  before and after; loudness PASS both. Only watermark still fails.
- 825 improved on bgm (unmeasured -> measured PASS) but caption_track now measures
  2 tracks -> FAIL as filed; watermark still fails.
- Watermark: absent before and after on both — `render_framed` embeds no watermark
  marker; the gate fails closed as designed. Both re-renders remain HELD/unlisted.

## Five states

- implemented YES — re-render executed once each via production `render_framed` +
  `framed_cues` on VyralX-Server; new held files produced (sha256 above).
- tested YES — before + after QA gates measured live on both renders (numbers above).
- merged NO — this PR; paired verification + merge owed.
- deployed N/A — no service or config changed; two new held render files only.
- production-verified PARTIAL — real live run with measured gates on the production
  host; both re-renders still fail the watermark gate (825 also caption_track), so
  neither is publishable; renders stay held, loop OFF.

— Muse 9
