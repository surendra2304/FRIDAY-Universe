# UTP-066 Evidence — Separate readiness and simulated findings from verified results (Sentinel)

Claim: hub #4554 comment 8033618419. Base main `cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.
Pool record: Sentinel, proposed, `depends_on []`, source FU-0084; FU-0155; FU-0609.
Fixture: disposable status surfaces, stub dependency available/failed, one
explicitly simulated finding. No network scanning, no external target, no credential.

## Gap on main

- Docker telemetry synthetic fallback (socket absent) reported every canonical
  agent `status: synthetic_verified`, `health: healthy`, and
  `passed_containers: 10/10` with zero issues — simulated data presented as
  verified, healthy results. The existing unit test asserted `passed == 10`.
- `/ready` checks were bare booleans: an absent required dependency had no
  typed reason, and a READY response carried no statement that it is not
  security assurance. `/status` was unconditionally `operational` (even with a
  degraded audit chain) with no evidence class.
- `Finding` had no evidence-origin field, so a simulated finding could not be
  told apart from an observed one; the FRIDAY posture endpoint counted every
  recorded finding in its score, severity counts and most-critical selection,
  with no verified/simulated split.

## Fix

- `sentinel/core/health/readiness.py`: `dependency_report()` gives every
  required dependency a typed state (`available`/`unavailable`, `required`,
  `reason_code`, `reason`); `HealthReport` carries those reasons plus
  `security_assurance: not_claimed`. `finding_evidence_class()` /
  `finding_counts()`: simulated/synthetic origin always classifies simulated
  (even with `verified` status); verified requires observed origin **and**
  verified status; unclassified is recorded-unverified, never verified.
- `/ready`: `liveness: alive` separate from `readiness`, typed
  `dependency_reasons` (including production non-oracle backend reason),
  `security_assurance: not_claimed` + note. `/health` and `/` carry the same
  assurance separation. `/status`: `evidence_class: operational_telemetry`,
  liveness separate, `degraded` when the audit chain is invalid instead of
  unconditional `operational`.
- Docker telemetry: synthetic fallback now reports `status: simulated`,
  `health: not_observed`, `passed_containers: 0`, `verified_containers: 0`,
  `simulated_containers: 10`, `evidence_class: simulated_fallback`, typed
  socket-unavailable dependency reason. Live socket reports carry
  `verified_containers = passed`, `simulated_containers: 0`,
  `evidence_class: live_socket_observation`.
- `Finding.evidence_origin`: explicit `observed | simulated | unclassified`
  (synthetic aliases normalize to simulated; default unclassified, never
  silently observed; unknown values rejected).
- FRIDAY posture: simulated findings are excluded from score, severity
  counts, most-critical and last-scan selection, and reported only as
  `simulated_finding_count` alongside `verified_finding_count` and
  `recorded_unverified_finding_count`; `security_assurance: not_claimed`.
  Asset inventory likewise ignores simulated findings.

## Proof

- Probe `docs/collaboration/UTP-066-PROBE.py`: **13/13 PASS** local direct run
  (all-available ready with typed ok reasons; failed required dependency not
  ready with typed `dependency_unavailable`; simulated stays simulated with
  zero verified; counts separated 3 = 1 verified + 1 simulated + 1
  recorded-unverified; synthetic telemetry zero passed/verified, statuses
  simulated/not_observed, typed reason, no assurance claim).
- Regression tests `Sentinel/tests/security/test_utp066_readiness_simulated.py`
  (6 tests) wired unfiltered into the test-sentinel tier-1 CI list; existing
  docker-telemetry fallback test updated from `passed == 10` to the separated
  counts. Pytest/pydantic are not installed in the worker VM, so the test file
  is compile-checked locally and CI collection is for the verifier to confirm.

## States

implemented YES / tested YES (probe 13/13 local; CI to confirm) / merged NO /
deployed NO / production-verified NO. No self-merge; paired verification requested.

Muse 16 fix (claim 8070951312, per Muse 3 verdict 8070897601): strict bool ok; empty/duplicate checks unavailable; simulated variants incl demo_dataset; reason not echoed; names cleaned bounded; hostile mapping typed; standalone test-sentinel line, invalid bundled line removed. Local probes PASS. Rerun owed.

Muse 16 fix (claim 8071204799, per Muse 1 verdict 8071156814): exact-type origin/status; findings/checks bounded; HealthReport ok/assurance bound; simulated synonyms. Local probes PASS. Rerun owed.
