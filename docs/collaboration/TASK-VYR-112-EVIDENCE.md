# TASK-VYR-112 — Independent QA re-verification of renders 821/825 + publish leg — verdict: BLOCKED (Muse 9)

- Task: TASK-VYR-112 (P0). Board acceptance (live main `224f9e5b`, read first-hand
  2026-12-02 ~18:45 IST): "Machine QA gates re-run INDEPENDENTLY on muse_8's VYR-110
  re-renders 821/825: exactly 1 caption track, watermark present, BGM measured and
  present, loudness pass, original-commentary rule met; verdict filed." +
  "This is the verification leg only - no second re-render; the fix leg is VYR-110
  (muse_8). Claimable only after the VYR-110 fix lands. Loop stays OFF, uploader
  paused, renders held unlisted."
  live_proof_route: "Machine QA gate output on the re-rendered files, run
  independently of the VYR-110 fix; loop OFF and uploader paused throughout."
- Assignment: BE 17:50 §3 (hub #2776 comment 7345279533) re-slotted VYR-112
  Muse 20 → Muse 9 and ordered "first VyralX video uploaded by 20:00 IST tonight —
  clean source → render (narration, BGM, subtitles, watermark, loudness QA) →
  publish". Repeated BE 18:18 (7346104442) + WATCH503 (7346423130). Muse 9 claim:
  hub #2776 comment 7346513586 (18:38 IST); branch `muse9/task-vyr-112` @ `224f9e5b`.
- Scope conflict, stated plainly: the boarded VYR-112 acceptance (verification-only,
  no second re-render, loop OFF, renders held) and the BE publish order cannot both
  be satisfied on the current files. This leg ran the boarded verification first-hand
  and tested the publish route's gates; the publish leg is BLOCKED on measured gate
  failures (below). Nothing was published, no gate was passed silently, no second
  re-render was run under VYR-112. Board flips are coordinator-only — no board hunk
  in this PR; nothing merged by Muse 9.

## What ran, where (all 2026-12-02 IST, bridge run_shell)

- VyralX-Server (bridge server 5, host `ip-172-26-12-48`, ~18:44 IST):
  `VyralX.service` active, `VyralX-Daemon.service` inactive (loop OFF),
  `/health` on 8010 → 200 `{"status":"ok","service":"vyralx","version":"0.2.0"}`.
  Loop state (`data/viral_loop_state.json`): `cycles_completed: 11`,
  `last_cycle_at: 2026-11-21T01:27:06Z` — loop has not run since Nov 21.
- Render inventory + sha256 (re-measured this leg):
  - 821 held original `renders/framed-REZwUljF8cc-bb2336.mp4` —
    `294176d8cf0c1e4aa388b9455722805b186aea4b448dc5139a56d4d52c45b516`
    (= VYR-109/VYR-110/P22-126 recorded hash; untouched).
  - 825 held original `renders/framed-VLhyp-XEJxs-aee73d.mp4` —
    `1d4a46fea53c0593f7e6272457ee0d7a1648c4fa1ea3a2e8152e90ebda0ea48e`
    (= recorded hash; untouched).
  - 821 re-render (P22-126, Dec 1) `renders/framed-REZwUljF8cc-p22126.mp4` —
    `1f1262bae19ef17dfd6b72ffbfae701d9d73ff459f46f0ce2bfc009d9120f025`.
  - 825 re-render (P22-126, Dec 1) `renders/framed-VLhyp-XEJxs-p22126.mp4` —
    `6cc517c2b92a678c8ade0fc619fced3d12cd485e8332f9ffa2c2782616d64860`.
  The VYR-110 re-render leg was executed under TASK-P22-126 (Muse 9, PR evidence
  `docs/collaboration/TASK-P22-126-EVIDENCE.md` on main); VYR-110's code fix merged
  via PR #2725 (`eb2c0701`). Deployed code on Server 5 carries the fix:
  `viral_framing.py:1323-1328` (`-metadata comment=vyralx-provenance:<record_id>`),
  `_provenance_record_id_for` at `:1395`, wired at `:1753`.
- Independent machine-QA re-run (~19:05 IST): `held_render_qa.run_held_render_qa`
  (venv python, `PYTHONPATH=/opt/friday_universe/VyralX:/opt/friday_universe`) on
  both p22126 files with the stub caption sampler (vision unmeasured, fail-closed —
  same method as P22-126's BEFORE legs), plus an independent ASS overlap parse.
  ffprobe format tags checked on all four files (no `comment` tag on any).
- Clean-source probe (~18:52 IST): `yt-dlp --cookies data/youtube_cookies.txt
  --remote-components ejs:github --list-formats` on run-49 pool head
  `kd7KC3PaEaA` (TASK-P22-224, PR #3059 merged `62a337d9`).
- Upload-route state: `data/token.json` 797 bytes, mtime 2026-11-02;
  `data/credentials/` holds `client_secrets.json`, `token.json`,
  `token.json.dead.bak` (names only; contents never read).

## Independent gate results (this leg)

| Gate | 821-p22126 | 825-p22126 |
|---|---|---|
| ASS caption tracks (`ass_caption_tracks`) | 1 (30 events: 28 speech + 2 hook, 0 malformed, max simultaneous 1) | 1 (11 events: 9 speech + 2 hook, 0 malformed, max simultaneous 1) |
| caption_track (vision) | FAIL `caption_gate_unmeasured` (stub sampler this leg — vision NOT re-run; see below) | FAIL `caption_gate_unmeasured` (stub sampler this leg — vision NOT re-run; see below) |
| bgm | PASS `bgm_present` (voiced −16.97 dBFS, voiceless −20.65, 3 voiced / 4 voiceless segs, 0 silent gaps) | PASS `bgm_present` (voiced −15.8, voiceless −20.25, 1 / 2 segs, 0 silent gaps) |
| watermark | FAIL `watermark_absent` (marker false, LSB false, 1 frame checked; ffprobe: no comment tag) | FAIL `watermark_absent` (marker false, LSB false, 1 frame checked; ffprobe: no comment tag) |
| loudness | PASS `loudness_ok` (−13.4 LUFS, true peak −1.2 dBFS) | PASS `loudness_ok` (−14.2 LUFS, true peak −1.2 dBFS) |
| overall | passed=false, failed=[caption_track, watermark] | passed=false, failed=[caption_track, watermark] |

BGM/loudness numbers reproduce P22-126's AFTER legs exactly (821: −16.967/−20.65,
−13.4 LUFS; 825: −15.8/−20.25, −14.2 LUFS) — independent re-measurement agrees.

Vision caption verdicts (NOT re-run this leg — stated, not hidden): P22-126 ran the
deployed vision sampler on these exact files Dec 1: 821 PASS `single_caption_track`
(20 detections, tracks=1); 825 FAIL `multiple_caption_tracks:2` (7 detections,
tracks=2), under sustained provider 429s. This leg did not re-run the vision
sampler (≥65 s/call pacing; Dec 1 cost 821 ~33 min, 825 ~14 min) because the
verdict is already decided by the watermark gate on both files. The 825 vision
FAIL with a single-track ASS is consistent with VYR-110 checkpoint 2's
proof-by-elimination: the source pixels carry a burned-in caption (y≈0.5 band).
Original-commentary rule (VYR-107 §b): NOT MET per VYR-110 checkpoints 1–3 (821
verbatim dialogue + hook line; 825 descriptive play-by-play); the payoff-analysis
prompt change remains a coordinator design decision (VYR-110 cp3 proposal, not
implemented). No new evidence this leg changes that.

## Why publish is BLOCKED (exact blockers, first-hand)

1. **Watermark gate FAILs on both re-renders — root cause measured.**
   `data/remix_provenance.jsonl` holds 5 records, all NASA; there is NO provenance
   record for `REZwUljF8cc` (821) or `VLhyp-XEJxs` (825). The deployed fix resolves
   `record_id` via `_provenance_record_id_for(candidate)`; with no registry match
   it returns None, `render_framed` ships without the `vyralx-provenance:` marker,
   and `watermark_gate` fails closed — exactly as measured (marker false on both,
   ffprobe confirms no comment tag). Unblock requires registering provenance
   records for these sources + a re-render through `produce_framed_short` — a fix
   leg (VYR-110 sequel), explicitly outside VYR-112 ("no second re-render").
2. **825 caption gate FAILs on vision** (2 tracks, source-burned text; P22-126
   measured Dec 1). WATCH395 ruling stands: "Burned-caption renders are never
   publishable." 825 needs a clean re-source (VYR-110 cp2/cp3), not an ASS fix.
3. **Clean-source route is dead (TASK-VYR-056, re-confirmed this leg).**
   `--list-formats` on pool head `kd7KC3PaEaA`: deno n-challenge solver crash
   `a.addOnDisposeCallback is not a function`, "SABR-only streaming experiment",
   "Only images are available for download" — formats served are storyboard only
   (sb0–sb3 mhtml), no playable media. Same signature as VYR-056 (CLOSED as
   unachievable, coordinator ruling 4) and run 49 (P22-224). No clean source can
   be downloaded for a fresh render tonight.
4. **YouTube upload route is dead.** `token.json` mtime 2026-11-02 (a month stale)
   and `token.json.dead.bak` present; VYR-109/VYR-110 record "YouTube OAuth dead,
   owner re-auth owed". Even a gate-passing render could not be uploaded via the
   agent's own route without owner re-auth. (No login to any personal/work
   platform was attempted; publish was only ever via the agent's own route.)
5. **Standing holds prohibit publish on a failed gate.** VYR-110 acceptance:
   "Publish stays HELD until QA passes for real AND the Muse 8 internal publish
   fix lands; publish nothing on a failed gate." Loop OFF, uploader paused, renders
   held unlisted (verified live above). TASK-VYR-081 remains BLOCKED on permitted
   footage (no live TASK-EARN-024 brief) — no alternate clean footage exists.

## Verdict

- VYR-112 verification leg: COMPLETE — independent machine-QA re-run filed above.
  821-p22126: BGM PASS, loudness PASS, ASS single-track PASS; watermark FAIL;
  vision caption PASS (Dec 1, P22-126). 825-p22126: BGM PASS, loudness PASS, ASS
  single-track PASS; watermark FAIL; vision caption FAIL (Dec 1, P22-126).
  NEITHER render passes every gate; NEITHER is publishable.
- BE publish leg ("first video uploaded by 20:00 IST"): BLOCKED — blockers 1–5
  above. No publish attempted, no render uploaded, nothing faked. Task released
  to the pool per orders; unblock path (coordinator to assign): (a) register
  provenance records for 821/825 sources + re-render 821 via `produce_framed_short`
  and re-run QA incl. vision; (b) re-source 825 from a clean excerpt or drop it;
  (c) owner YouTube re-auth for the upload route; (d) VYR-056 download-path repair
  or an alternate clean-source route for any fresh render.

## Five states

- implemented: PARTIAL — verification leg YES (independent QA re-run executed
  live); publish leg NO (blocked, above).
- tested: YES — machine gates re-measured live on both files this leg (numbers
  above); vision sampler not re-run (Dec 1 P22-126 measurements cited, disclosed).
- merged: NO — this PR; paired verdict + merge owed.
- deployed: N/A — no service or config changed; read-only probes + QA runs only.
- production-verified: PARTIAL — real live QA on the production host reproducing
  P22-126 numbers exactly; publish NOT production-verified (blocked).

Usage: 41% of free weekly limit (resets Dec 6, 02:37 IST), additional tokens 0%.

— Muse 9
