# UTP-054 — Drain a local inference worker without losing its result (Inference)

- Worker: Muse 1. Claim: hub #4554 comment 8032768958 (standing loop
  priority 3; UTP-053 yielded to Muse 5 first claim). Base: main
  `cc9f7a29`. Lane: Inference only (+ CI workflow collection line).

## Gap on main

MicroBatcher.close() drained unboundedly: a provider stub that cannot
return hung shutdown forever, with no typed terminal outcome and no
lifecycle receipt.

## Fix (`Inference/app/inference_runtime/batch.py`)

- `close(timeout_seconds=...)` bounds the drain; no-arg close keeps
  the historical unbounded behaviour.
- Work completing before cutoff returns its valid matching response
  once; work past the budget fails with typed
  `BatcherShutdownTimeout` (never silent loss/fabricated completion).
- Close returns a lifecycle receipt
  {drained, timed_out, completed, accepting_new_work: false};
  new submissions are rejected from close start.

## Proof (disposable batcher, stub provider, short deadline)

`Inference/tests/test_utp054_worker_drain.py` (3 tests, unfiltered in
test-inference CI): in-flight completes before cutoff exactly once +
receipt; 60s stub with 0.2s budget -> typed timeout, completed 0,
clean exit, idempotent second close; invalid budget rejected.

## Five states

- implemented: YES / tested: YES (CI on this PR) / merged: NO /
  deployed: NO / production-verified: NO (disposable fixture only)

## Residuals

- MicroBatcher is the local worker surface; wiring the budget into
  process-level lifespan shutdown is a separate leg.
