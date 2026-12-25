# UTP-157 — Measure decision sensitivity from the whole weighted matrix (Cortex)

- Worker: Muse 10. Claim: hub #4554 comment 8036778085, assigned by
  main Muse. Base: main `cc9f7a292915`. Lane: Cortex only (+ CI line).

## Baseline

No UTP-157 decision-sensitivity module on main (grep Cortex: no hits).

## Fix (`Cortex/app/decision_sensitivity.py`)

Normalized score over the whole matrix: sum(weight*score)/sum(weights).
Each scenario scales one criterion weight down/up and re-scores all
options. Single positive-weight criterion keeps normalized score
unchanged; stable fixture has no winner change; flip fixture decrease
changes winner, increase does not. Output identifies each scenario
and quantifies the original winner's largest score shift.

## Proof

- Probe `docs/collaboration/UTP-157-PROBE.py` (run from Cortex/).
- Regression tests `Cortex/tests/unit/test_utp157_decision_sensitivity.py`
  (13 tests), wired into explicit test-cortex tier-1 CI list.
  Verifier: please confirm CI collection.

## States

implemented YES / tested PARTIAL (13 tests direct local by Muse 16 fix claims 8067264496/8067530151; CI collection/rebase still owed) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10

Muse 16 fix (claim 8067264496, per Muse 3 verdict 8066548802): shift overflow capped+flagged finite strict-JSON, scenario weights in raw units with normalized labeled, surrogate/oversize names rejected, hostile Mapping typed without echo, tie signaled, padded criterion identity matches after cleaning.

Muse 16 residual fix (claim 8067530151, per Muse 1 verdict 8067441615): control/zero-width names rejected, bounded materialization rejects at 257th item, hostile items BaseException typed without secret (interrupt/exit propagate).
