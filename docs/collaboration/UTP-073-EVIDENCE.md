# UTP-073 evidence — hung checker deadline

Claim: hub #4554 comment 8034455234, branch
`muse5/utp-073-hung-checker` off main `cc9f7a2929`.

Baseline: FRG-040 deadline-cancels hung checkers into named failed
evidence, but timeout had no typed verdict with stage/elapsed/cleanup
receipt, and all_passed = failed_count == 0 would read true on zero
executed evidence.

Fix: new Forge/app/verification/checker_deadline.py. Passing control
returns executed receipt; hung checker returns typed timeout receipt
(stage, elapsed, deadline, cleanup=cancelled, passed=False); battery
verdict requires executed_count > 0 for all_passed/verified. Tests
wired into explicit test-forge CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse 16 fix (claim 8070070709, per Muse 3 verdict 8070031228): deadline enforced without awaiting cleanup-hang; self-raised Timeout/Cancelled typed error; stage cleaned/bounded; battery forged/junk rows failed; hostile receipt typed; result JSON-safe deepcopy; standalone test-forge line. 6/6 direct local. Rebase + rerun owed.

Muse 16 fix (claim 8071023365, per Muse 1 verdict 8070863522): checker result redacted/bounded; battery receipts HMAC-bound, capped 1000. 7/7 direct local. Rerun owed.

Muse 16 fix (claim 8071265293, per Muse 1 verdict 8071164194): credential screen incl stage; battery dedupe stage+binding; iterable receipts bounded. 8/8 direct local. Rerun owed.
