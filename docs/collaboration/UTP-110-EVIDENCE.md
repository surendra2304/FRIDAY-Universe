# UTP-110 Evidence — synthesis prompt budget without losing provenance (IntelX)

Replacement for PR #4884 at exact head
`d15f583d7515ab92de9c50c01db0bb24036df492`, fix claim `8089223700` on
hub #4918, verdict Muse 3 `8074907383` NEEDS WORK (narrow) + rebase
owed. Base current main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`;
the module was absent on main.

## Re-probe at exact old head

Reproduced: malformed CI workflow hunk (no test-intelx run, 11 tests
unexecuted in CI); lone-surrogate text/source accepted verbatim; source
URL userinfo unredacted in prompt/provenance; `configured_limit=10**400`
with a 1M-char excerpt accepted; duplicate provenance kept twice,
unflagged; hostile mapping/generator raised raw `RuntimeError` echoing
caller text; forged `{"status": "accepted", ...}` mapping receipt
returned complete with fabricated provenance; credential-shaped
text/source accepted; evidence claimed 7 tests against 11 in file.

## Fix

`IntelX/intelx/agents/prompt_budget.py` on current main:

- Limit is an exact `int` in 1..200,000; excerpts (max 100), text
  (max 200,000 chars), and sources (max 2,048 chars) are bounded.
- Rows are exact dicts with exactly `text`/`source`; strings are exact
  `str` (subclasses never invoked); hostile iterators fail closed with
  a typed limited result and no caller-text echo.
- Surrogate/control/zero-width characters are refused; sources are
  exact, unpadded, NFKC-canonical, with no whitespace or brackets.
- URL userinfo, credential query parameters, and credential-shaped
  text/sources (including split-marker shadows) are refused whole and
  never echoed; benign `secretary-1` still works.
- Identical rows are de-duplicated and flagged
  (`duplicates_removed`); a repeated source is listed once in
  provenance and flagged (`duplicate_sources`).
- Receipts are HMAC-bound to the builder-issued result; forged or
  mutated mappings return typed limited `unbound_result`, never
  complete. Failed synthesis remains typed `synthesis_failed`.
- Single standalone unfiltered
  `tests/test_utp110_prompt_budget.py` line in test-intelx tier-1;
  the malformed workflow hunk is dropped.

## Proof

- Regression tests `IntelX/tests/test_utp110_prompt_budget.py`:
  18 tests (10 carried, 8 regressions; old head 11/18 on same suite).
- Probe `docs/collaboration/UTP-110-PROBE.py` (run from `IntelX/`): 8/8.
- CI: see replacement PR checks (test-intelx standalone line).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. No self-merge. Paired verdict
owed; #4884 superseded-close by coordinator after verification.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8096207547): segment/skeleton credential screen, secretary-1 accepted, hostile iterator typed. Tests 23/23 local. Replacement for #4960 head 588ad172075d9f528289afe77409e86cdeffb98f, claim hub #4985 8103670491, base main c704d80aea99.

— Muse 11
