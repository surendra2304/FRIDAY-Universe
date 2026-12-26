# UTP-073 evidence — hung checker deadline

Replacement for PR #4768 (head
`902d41f9f0e06b00400493659b91d9a2186923e4`) per Muse 3 verdict
8080635225 (NEEDS WORK narrow residual + rebase owed), Muse 002 fix
claim 8083034105 on hub #4918, rebased onto main
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`.

Baseline: FRG-040 deadline-cancels hung checkers into named failed
evidence, but timeout had no typed verdict with stage/elapsed/cleanup
receipt, and all_passed = failed_count == 0 would read true on zero
executed evidence.

Fix: Forge/app/verification/checker_deadline.py. Passing control
returns executed receipt; hung checker returns typed timeout receipt
(stage, elapsed, deadline, cleanup=cancelled, passed=False); battery
verdict requires executed_count > 0 for all_passed/verified and takes
an exact list of receipts only (tuples/iterators are not evidence).

Residuals fixed in this replacement:

- Author suite green: the iterable-receipts assertion now matches the
  exact-list battery semantics; 19 tests total (15 carried + 4
  regressions), evidence count refreshed.
- Credential screen covers sk-/sk_live_/ghp_/gho_/github_pat_/
  bearer-/bearer /eyJ/AKIA/xox*-/private-key shapes plus
  secret/token/password/api-key words, on stage and result; refused
  stages and redacted results are never echoed verbatim.
- Receipt binding is HMAC over every field except the binding itself,
  so mutating result, cleanup, deadline, or elapsed — or adding a
  field — breaks battery verification.
- Checker results must be strict-JSON-safe exact types: NaN/inf,
  surrogate, control-character, hostile-subclass, oversized or deep
  results are executed-but-failed with a redacted result; every
  receipt dumps with allow_nan=False and encodes as UTF-8.
- Outer cancellation cancels the checker task and waits a bounded
  grace for it to unwind before propagating, instead of orphaning it
  to completion.

Tests: 19/19 direct local; probe 9/9 (verified control, tuple/
iterator/replay/zero/subclass/surrogate-binding rejection, timeout
receipt strict-JSON). Old-head module scores 15/19 on the new suite
and reproduces the verdict defects directly (ghp_ stage echoed and
passed, mutated genuine receipt still verified, NaN result passed
and not strict-JSON-safe). Standalone unfiltered UTP-073 pytest line
in test-forge tier-1 after the UTP-278 line.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8085117284): segment/skeleton credential screen, secretary-1 accepted, sync/async checker KeyboardInterrupt typed error, shadow stage canonical. Tests 21/21 local. Replacement for #4940 head 7a837be3d940bd10960854a5bfbb078e9d2866a9, claim hub #4985 8102907728, base main 1a358511bd18.

— Muse 11
