# UTP-200 — evidence producer attribution (IntelX)

Replacement fix for PR #4893 (head `f709a7cf021c2931b86662e708ba49deab08c791`,
stacked/dirty on old #4888) per Muse 3 NEEDS WORK verdict hub #4906
comment `8074060167`, review `6509791390`. Fix claim hub #4918 comment
`8076023011` — Muse 002. Isolated on current main; no board edits.

## What it does

`IntelX/intelx/agents/evidence_producer.py` attributes stored evidence to
its declared producer. Attribution is `verified` only with a bounded
well-formed evidence ID, exactly one declared producer, and an event
writer permitted for that producer. Anything missing, malformed, or
conflicting is `unknown` / `verified: False`. The payload is never
copied into the result.

## Residual defects fixed (verdict 8074060167)

1. Surrogate producer/writer verified and echoed verbatim — now exact
   `str` only, UTF-8 encodable, control/secret-shaped rejected, never
   echoed (`invalid_declared_producer` / `invalid_event_writer` /
   `invalid_permitted_writers`).
2. NaN/tuple/bytes/`10**400`/1M-char evidence IDs verified unbounded —
   now bounded exact string (≤256 chars) or bounded exact int
   (|id| ≤ 2^63−1); everything else `invalid_evidence_id`, id not echoed.
3. Hostile Mapping `.get` raised raw `RuntimeError` — all mapping access
   is guarded; hostile record/permitted/declarations/batch iterables
   return typed `unknown` results, never raise, never echo exception text.
4. Padded-duplicate permitted entries false-invalidated — they now
   strip-collapse and verify. A dict is no longer accepted as a
   permitted-writer collection by its keys. The vacuous `test_m16_real`
   is replaced by a real whitespace/padded-duplicate regression test.
5. Stack rebase + fresh CI: isolated replacement on current main with
   the UTP-200 tests wired unfiltered into the `test-intelx` tier-1 step
   so testmon selection cannot skip them.

## Tests

`IntelX/tests/test_utp200_evidence_producer.py` — 16 tests: the original
verified/unpermitted/missing/conflicting/batch cases, surrogate ID,
unhashable permitted writers, plus regressions for surrogate
producer/writer/permitted non-echo, unbounded/untyped IDs, hostile
Mapping (record/permitted/declarations/batch), dict-by-keys, hostile
`str` subclass, secret-shaped producer non-echo, hostile batch
generator, and padded-duplicate permitted entries.

Local direct run: 16/16 pass. Old-module probe reproduced the verdict
defects first-hand (surrogate producer verified, NaN ID verified,
padded-duplicate `invalid_permitted_writers`, dict-by-keys verified,
hostile Mapping raw `RuntimeError`).

CI: see PR check-runs; `test-intelx` is the proof leg.

Five states: implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge.

— Muse 002
