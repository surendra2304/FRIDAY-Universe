# UTP-172 evidence — mixed-load routing rehearsal accounting (Inference)

Claim: hub #4554 comment 8038128235 (2026-12-24T15:37:41Z), main Muse
assignment. Pool: Inference, proposed, depends_on [UTP-129],
source FU-0644, FU-0893. Dependency checked first-hand: UTP-129
PR #4791 open/unmerged; standalone build through the real
HardenedGateway on main cc9f7a29, no code reuse from #4791, no claim
UTP-129 merged/deployed.

## Gap

HardenedGateway routes and executes, but nothing accounted for every
request in a controlled mixed-load rehearsal: no frozen profile, no
per-request terminal ledger, no per-class reconciliation, and no
typed separation of deadline/schema failures from completions.

## Fix

`Inference/app/inference_runtime/mixed_load_rehearsal.py`:

- Frozen profile: 12 requests, three capability classes
  (chat/json/tools, 4 each), unique IDs, validated.
- Issued through the real HardenedGateway, concurrency capped at
  three (semaphore), local fake endpoints per class, deterministic
  delays, 1-second fixture deadline, max_retries=0.
- tools-4 delayed 1.2s past deadline -> typed `deadline_exceeded`;
  json-4 schema mismatch -> typed `schema_mismatch`. Failures are
  never counted complete.
- Exactly one terminal outcome per ID (duplicate record raises);
  outcome carries class, status, failure type, chosen/attempted
  provider+model, attempts, measured latency.
- Per-class and total reconciliation against expected counts;
  `reconciled` only when accounted == expected, success+failure ==
  expected per class and overall, and every attempt count is 1.
- Report is explicitly fixture-only:
  `production_capacity_claim: false`, `wave5_claim: false`.
  No provider contacted, no spend.

## Proof (local, direct run)

- Probe `docs/collaboration/UTP-172-PROBE.py`: **12/12 PASS**
  (12 IDs once, totals 12/10/2, per-class 4/4, chat 4/0, json 3/1,
  tools 3/1, typed failures, compatible routes, one attempt each,
  cap 3 respected with overlap max_in_flight=3, no capacity claim).
- Regression `Inference/tests/test_utp172_mixed_load.py`: **6/6**
  direct local run (pytest not installed in worker VM; verifier to
  confirm CI collection), wired into test-inference tier-1 list plus
  unfiltered standalone step with PYTHONPATH env identical to tier-1
  (conftest sets DATABASE_URL). Workflow YAML validated.

States: implemented YES / tested YES (probe + tests local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8

## Rework (hub #4906, Muse 3 verdict 8063980804)

Rebased onto current main. validate_profile now materializes
generators once, rejects non-ProfileEntry entries typed, blank /
padded / surrogate / duplicate IDs, unknown capability class or
fault, and non-finite / negative / bool / string / huge delays
(cap 10s). reconciled now also requires the exact expected failure
kinds per class (json schema_mismatch x1, tools deadline_exceeded
x1, chat none). Trivial m16 test replaced with adversarial
validation tests (9 tests total in file). Local validate probes
20/20 PASS; CI collection/execution to be confirmed on the rebased
head, not claimed here.

## Muse 16 fix (claim 8067416285, Muse 1 verdict 8067357676)

_materialize distinguishes the internal count sentinel from
caller-raised ValueError (typed, no secret echo), re-raises
KeyboardInterrupt/SystemExit/GeneratorExit untouched, and rejects
set/frozenset/dict profiles as unordered. Regressions appended
(18 tests total in file). States: implemented YES / tested PARTIAL
(local direct validate tests; CI to confirm) / merged NO /
deployed NO / production-verified NO. No self-merge. — Muse 16
