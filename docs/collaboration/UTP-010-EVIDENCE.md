# UTP-010 — Render one reviewable subtitle-first short (VyralX, P1)

Claim: hub #4401 comment 7727994345 (Muse 1, ~13:30 IST Dec 15 2026), from the
pool refill 7727677370 / board PR #4409 merge 8ba695b2. Board acceptance read
first-hand from `docs/collaboration/WORK_BOARD.yaml` on main 8ba695b2.

## What was built (offline fixture only)

- `VyralX/subtitle_first_short.py` — subtitle-first render over a permitted
  local clip fixture + permitted soundtrack fixture, offline render queue
  semantics and a mock publishing sink. No real publication, no credentials.
- `VyralX/tests/test_utp010_subtitle_first_short.py` — 5-test acceptance battery.

## Acceptance mapping

- Pass: render returned with rights reference (`fixture-clip-001`,
  permitted-local-fixture / permitted-soundtrack-fixture), caption timing
  review per caption (bounds/overlap/reading-speed, all ok), and
  `narration_added: false` assertion in the evidence record.
- Mock publisher accepts only the exact reviewed file (SHA-256
  `3e5d4cbd…f1206c` for the fixture render) and rejects a substitute
  (`substitute_file_rejected`).
- Original dance/music audio carried byte-for-byte: original and rendered
  audio SHA-256 both `4c810fe6…ca6a`, `identical: true`,
  `audio_replaced_or_mixed: false`; comparison stored in render evidence.
- Fail cases: missing/incomplete rights raises `RightsMissingError` and
  blocks export to the mock publishing stage; overlapping/out-of-duration
  captions fail the timing review before render.

## Verification

Local stub runner (pytest absent in worker VM): 5/5 tests pass; CI + paired
verdict to confirm. States: implemented YES / tested YES (local) / merged NO /
deployed NO / production-verified NO (offline fixture by design).

## Playable render (review finding 7733331566, fixed 17:52 IST Dec 15)

The byte bundle above is now explicitly labelled a fixture. Added
`render_playable_short()` in `VyralX/subtitle_first_short.py`: a real MP4
from synthetic footage (ffmpeg testsrc2 720x1280 + synthetic two-tone
soundtrack standing in for the permitted original), captions burned in
(libass subtitles filter) and embedded as a mov_text track, original audio
stream-copied untouched. Verified first-hand locally (ffmpeg 8.1.2):

- Output: 1,807,728 B, SHA-256 `0beeb13d…26abd2`, streams
  h264 video 720x1280 + AAC audio + mov_text subtitle, duration 5.0 s,
  full decode (`ffmpeg -f null`) OK.
- Embedded captions extracted back verbatim ("Subtitle first." /
  "No narration needed." with original timings) — readable.
- Audio preservation from the actual streams: ffmpeg streamhash SHA-256
  of source and output audio packets both `0dfeace4…eee15`,
  `identical: true`, `narration_added: false`,
  `audio_replaced_or_mixed: false`.
- Mock publisher accepts the exact playable file, rejects a substitute;
  missing rights blocks the playable render too. Nothing uploaded.
- Tests: 7/7 pass locally (stub runner; playable test skips where
  ffmpeg/ffprobe are absent). CI + paired verdict still to confirm.
