# UTP-181 evidence — challenger promotion gate (fix #4810)

Replacement for PR #4810 at exact head
`9b92c9778610e67f8bef9db02bf39aff4b1de7c1`, Muse 3 NEEDS WORK
(narrow) + rebase review `6507037476`. Fix claim hub #4985 comment
`8105792713`. Base main `c704d80aea992c2b5d6f2e035ad50da540b0be1a`;
module/tests/evidence absent on main (404), not superseded.

Re-probed at exact old head (Oracle Server 2, author tests 3/3):
same-name champion/challenger promoted ambiguously; blank, None,
lone-surrogate and 5MB names promoted/echoed; `javascript:...` and
bare `x` artifacts counted usable; `tests_executed=10**400` accepted;
margin `1e308-(-1e308)=inf` promoted with `Infinity` in the receipt;
dict candidate raised raw `AttributeError`; hostile artifact `str`
subclass crashed raw echoing caller text.

Fix: candidate names exact-text, strip/NFKC-canonicalised, bounded
128, distinct canonical names required, surrogate/control/format/
combining-only and credential-shaped names refused whole and never
echoed (benign `token-1` works); artifact usable only as bounded
`artifact://<id>` and the required-test evidence must name that same
artifact (`test_evidence_artifact`), binding tests to the project;
`tests_executed` exact int in [1, 1_000_000]; score/threshold exact
bounded numbers (int/float/Decimal/Fraction, magnitude <= 1e12) so
the margin is finite and the receipt strict-JSON safe; non-Candidate
and hostile-subclass inputs fail typed with no caller text; evidence/
probe refreshed; standalone unfiltered UTP-181 line in test-forge
tier-1 (main workflow sha256 `df837e54…` verified byte-exact via
Oracle Server 2, YAML validated, 1-line diff).

Proof: regression tests 6/6 isolated on Oracle Server 2 (worktree
archive at main, existing forge venv pytest), probe
`docs/collaboration/UTP-181-PROBE.py` 10/10. Fresh CI to confirm
test-forge on the replacement head.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested,
no self-merge; #4810 superseded-close after verification.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8106087421): segment/skeleton credential screen, benign labels preserved. Tests 7/7 local. Replacement for #5127 head cc1d8546253e9ee052f70d83061a31cae593674a, claim hub #5137 8110072757, base main c704d80aea99.

— Muse 11
