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
