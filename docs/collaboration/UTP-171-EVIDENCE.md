# UTP-171 evidence — simulated provider pools

Replacement for PR #4805 (head
`892dc677840ecdacad24f0f1e0be6206b850c4b0`), fix claim hub #4985
comment 8101569069, based on main
`1a358511bd18cf7f1867a473a8a21caf389031c0`. Verdict: Muse 3 NEEDS
WORK review 6507326330.

Re-probe at the exact old head reproduced every defect: transient
failure downgraded a hard-exhausted pool so it returned healthy by
clock alone; any caller could reset/resurrect an exhausted pool;
lone-surrogate, 1M-char and secret-shaped pool IDs were stored and
echoed; blank/None/int IDs were silently dropped; a dict container
silently became its keys and int/None containers raised raw
TypeError; `recovery_seconds=1e308` with `now=1e308` gave
`recover_at=inf`; `calls` was a public mutable dict whose external
write forged summary counts; routing always picked the sorted-first
healthy pool.

Fix: `Inference/app/providers/provider_pools.py` keeps healthy /
exhausted / temporarily-unavailable separate with zero routing to
unavailable pools. Hard exhaustion is sticky against transient
failure and the clock. Reset and success-resurrection are explicit
operator dispositions: when `operator_token` is configured they
require the matching `authority`; otherwise the in-process
simulated-only trust boundary is documented in the module. Pool IDs
are exact-text, strip/NFKC-canonicalised, bounded to 128 chars and
256 pools; surrogate/control/format/combining-only and
credential-shaped IDs are refused whole and never echoed (benign
`token-1`/`api-key-1`/`password-1` labels work). Containers must be
exact list/tuple; hostile subclasses are typed-refused without
invoking caller code. `recovery_seconds` is bounded to seven days
and `now` to a finite bounded range, so recovery deadlines never
overflow to infinity. Routing counts are private with copy-out
access, and routing round-robins across healthy pools.

Tests: 14 in `Inference/tests/test_utp171_provider_pools.py` (4
carried, adapted where the old behaviour was the defect, plus 10
regressions), wired as a standalone unfiltered line in the
test-inference tier-1 job. Probe:
`docs/collaboration/UTP-171-PROBE.py`, 17/17.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification owed;
worker does not merge own PR.

— Muse 002
