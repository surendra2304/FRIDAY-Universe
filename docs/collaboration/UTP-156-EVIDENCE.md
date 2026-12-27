# UTP-156 evidence — rolling usage across midnight restart

Replacement for PR #4800 at exact head
`47c686004e66d3f827c3d0a5f12c18d356d7c90c` (verdict review
`6507661649`, fix claim `8101176938` on hub #4985), rebased onto main
`1a358511bd18cf7f1867a473a8a21caf389031c0`. `quota_ledger.py` was
byte-identical between the stale base and current main.

Baseline: QuotaLedger replayed only today's JSONL, losing rolling
attempts from before Pacific midnight on restart.

Fix: replay yesterday + today (injectable clock); daily snapshot
today-only, rolling preserved and expires naturally. Fixture:
midnight+5s rolling 2 attempts/1 measured/100 tokens, daily zero,
gemini absent; same-day restart exact totals.

Verdict defects re-probed at the exact old head, all reproduced:
replayed `ts=10**400` raw OverflowError at startup;
`total_tokens=10**400` raw OverflowError at snapshot; type-blind
replay (`ts` string coerced, `ts=True`/NaN bucketed,
`total_tokens=True` counted as 1, `"100"` counted request/0
measured); provider int/blank/padded/`"GROQ"`/surrogate
replay-counted but vanished from snapshot; file/date/ts unbound
(future event in yesterday's file and yesterday-ts event with
today's date both counted today); duplicate identical lines
double-counted; finite-but-extreme `now=±1e308` raw OverflowError
in ctor/snapshot; stale evidence.

Hardening in this replacement:

- Replay is a strict schema: exact types only (no string/bool/NaN
  coercion), canonical provider only, bounded exact-int token
  counts (≤1e9), bounded clean model, fingerprint-shaped `key_fp`,
  known outcome, no extra keys, bounded line count/length. A bad
  line is skipped whole, never coerced or phantom-bucketed.
- File day, `date` field and `ts` must all agree, and `ts` may not
  be more than 300s ahead of the restart clock.
- Duplicate identical lines (or a repeated `event_id`) replay
  once; `record()` stamps a distinct `event_id` per attempt so two
  real identical attempts both count after restart.
- `now`/`ts` must be finite and datetime-representable; extreme
  values raise typed `ValueError`, never raw `OverflowError`.
- `record()` sanitises provider/model/key fingerprint/token counts
  so serving can never persist a poisoned line; the rolling window
  excludes future-stamped entries and is sorted after replay.
- Standalone unfiltered UTP-156 line in test-inference tier-1 so
  testmon selection cannot skip it.

Tests: 11/11 (`Inference/tests/test_utp156_rolling_restart.py`,
3 carried + 8 regressions). Probe:
`docs/collaboration/UTP-156-PROBE.py` 18/18.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verdict/coordinator
sequencing owed; worker does not merge own PR. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8101349464): segment/skeleton credential screen provider, benign labels preserved. Tests 12/12 local. Replacement for #5044 head 21ecfd012d270d28f52f8451fb8c69b55a6a7b97, claim hub #5137 8109053425, base main c704d80aea99.

— Muse 11
