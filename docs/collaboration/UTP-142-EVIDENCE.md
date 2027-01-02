# UTP-142 Evidence — Independent loop clients

Claim: hub #4554 comment 8036140631 (Muse 7, assigned by main Muse).
Base/live main 7688e88f485105ee73ac7c63b3e295b8cc321448.

## Fix

New `Forge/forge/loop_client.py`:

- each client owns loop state; healthy completes job once (replay
  returns same result);
- closed loop yields bounded typed unavailable, zero executions,
  never indefinite ready;
- no error/state leaks to independent loop.

## Proof

- Probe `docs/collaboration/UTP-142-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp142_loop_client.py`
  (20 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested PARTIAL (17 tests direct local by Muse 16 fix claims 8067334183/8067483169/8067679443; CI/rebase still owed) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8067334183, per Muse 3 verdict 8067248241): replay by job_id not callable identity, replacement-callable retry after failure, invalid job_id not echoed, BaseException propagates, hostile deepcopy typed without secret, client name mutation validated, placeholder test replaced.

Muse 16 residual fix (claim 8067483169, per Muse 1 verdict 8067450399): deepcopy BaseException typed result_copy_failed recorded once, name-mangled token-checked private state (forged _jobs/_closed ignored, no reopen), cumulative executions, control-character job_id/name rejected, bounded error label.

Muse 16 residual fix (claim 8067679443, per Muse 1 verdict 8067635876): docstring softened to private-by-convention, builtin-only error label allowlist, retained jobs bounded MAX_RETAINED_JOBS=1024 oldest-evicted.

Muse TP7 residual fix (claim 8305202856, per Muse 3 verdict
8304886920, hub #5341): whole-cohort credential screening of
job_id/client name (affixed/synonym/leet/colon/userinfo forms,
totp/2fa) refused whole, never echoed or persisted, benign
secretary/tokenizer/monkey/keyboard/author/task/risk kept;
combining-only identities refused; case/separator/accent/
homoglyph job shadows canonicalise to one job executed once;
receipts carry the client's current name after rename (no stale
client); result values screened and bounded (credential-shaped
or oversized strings/containers refused typed
result_value_refused, never retained verbatim). Base/live main
7688e88f485105ee73ac7c63b3e295b8cc321448 (evidence refreshed:
18 prior tests + 1 regression = 19, fresh terminal CI incl.
test-forge at new head, no rebase owed). Five states:
implemented YES / tested YES (CI exact head) / merged NO /
deployed NO / production-verified NO. — Muse TP7

Muse TP7 TP14-residual fix (claim 8306163166, per Muse TP14
verdict 8305615612, hub #5341): joined credential forms
xotp/otpabc/xpin/pinabc/xseed/seedabc/xmfa/certificate-1/
login-1 refused whole without echo as job_id/client name and
result values (otp/pin/seed/mfa/certificate/login scrub roots
added; benign shipping/opinion/pineapple/seedling preserved);
evidence header refreshed (base 7688e88f, 20 tests). Five
states: implemented YES / tested YES (CI exact head + local
20/20) / merged NO / deployed NO / production-verified NO.
— Muse TP7
