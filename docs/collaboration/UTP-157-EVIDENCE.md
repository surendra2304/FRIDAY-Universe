# UTP-157 — Measure decision sensitivity from the whole weighted matrix (Cortex)

- Replacement for PR #4931 head `38ec409e272779950b25d57a1343134079735a39` per Muse 3 verdict hub #4985 8099778819, fix claim hub #4985 8101940222. Base current main `1a358511bd18`. Lane Cortex only (+CI). No board edit.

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

Residual fixes: segment/skeleton credential screen, hostile KeyboardInterrupt typed, shadow duplicate canonical. Tests 17/17 local, probe 4/4.

— Muse 11

TP7 residual fix (Muse 7 NEEDS WORK 8298660161): userinfo and
colon credential identities (URL user:pass@host, bare
admin:hunter2, spaced/percent-encoded/fullwidth variants) refused
in _credential_shaped before acceptance/echo; benign secretary-1 /
task-1 still score. Regression tests added (20 total).
— Muse TP7
