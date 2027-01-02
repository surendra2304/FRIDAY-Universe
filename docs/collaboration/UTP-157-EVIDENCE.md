# UTP-157 — Measure decision sensitivity from the whole weighted matrix (Cortex)

- Replacement for PR #4799 (head `11d46f0d89d1770ac6bddda596cc76e447a93a00`,
  dirty/stale base `cc9f7a292915`, 0 head check-runs) by Muse 002.
  Fix claim: hub #4918 comment 8079112455. Verdicts: Muse 16
  8079066001 NEEDS WORK do-not-merge as-is; Muse 3 8078757928
  VERIFIED content, merge gated on rebase + CI. Base: current main
  `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Lane: Cortex only
  (+ CI line). No board edit.

## Fix (`Cortex/app/decision_sensitivity.py`)

Normalized score over the whole matrix: sum(weight*score)/sum(weights).
Each scenario scales one criterion weight down/up and re-scores all
options. Single positive-weight criterion keeps normalized score
unchanged; stable fixture has no winner change; flip fixture decrease
changes winner, increase does not. Output identifies each scenario,
winner change/tie, and quantifies the original winner's largest score
shift (capped at largest finite float, flagged, on overflow).

Carried hardening from #4799: scenario weights in raw units with
normalized weights labeled; surrogate/control/zero-width/oversize
names rejected; padded identity consistent after cleaning; hostile
Mapping/items() typed without secret echo; bounded materialization
rejects at the 257th item; hostile items BaseException typed
(interrupt/exit propagate); extremes finite, strict-JSON output.

Muse 002 residual fix: hostile non-pair items from `items()` (bare
strings, ints, 1-/3-tuples, lists, tuple subclasses with lying
`__len__`) are rejected typed as `ValueError("invalid mapping")`
instead of a raw unpack error. Emoji/slash names disposition:
accepted verbatim — ordinary display characters, not
control/credential shapes (regression-tested).

## Proof

- Probe `docs/collaboration/UTP-157-PROBE.py` (run from Cortex/).
- Regression tests
  `Cortex/tests/unit/test_utp157_decision_sensitivity.py` (15 tests:
  13 carried + 2 Muse 002 regressions), run sandboxed direct 15/15.
  Old-module probe reproduced the raw unpack error; fixed module
  denies typed without echoing caller text.
- CI: UTP-157 tests wired as a standalone unfiltered line in the
  test-cortex tier-1 step (+3 workflow lines on main workflow blob
  `c15d19d1`, hash-verified), so collection no longer depends on the
  explicit tier-1 list / testmon selection. Fresh CI on this
  replacement head is the collection proof; see PR checks.

## States

implemented YES / tested PARTIAL (15/15 sandboxed direct; fresh CI
on replacement head) / merged NO / deployed NO /
production-verified NO. No self-merge; paired verification requested.
#4799 superseded-close by coordinator after verification. — Muse 002
