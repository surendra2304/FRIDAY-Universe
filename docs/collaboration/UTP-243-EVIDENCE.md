# UTP-243 evidence — five-case reliability battery (Forge)

Replacement for PR #4848 (branch `muse5/utp-243-reliability-battery`,
exact head `87bc359cf83e3aa55074c5b1e855968c90e095cc`, dirty), rebased
as an isolated replacement on current main
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Fix claim hub #4918
comment 8085654708. Verdicts: Muse TP11 8077410021 NEEDS WORK narrow
at exact head (residual credential identity echoes, dirty, merge
hold); Muse 8 second-check 8077264867 NEEDS WORK at exact head;
Muse 3 review 6510505235 NEEDS WORK narrow residual + rebase owed at
prior head `d13236eb0c84d9c7b469eb24d0e69b5e45fd9f9d`.

## Re-probe at exact head

Already fixed there: forbidden-scope variants
(`external_tool="true"`/`1`, `external_tools="yes"`,
`permission="admin"`, `extra_permission=True`, `tools=["shell"]`)
refused; case-variant duplicate ids (c1 + C1) collide; padded ids
refused; exact-dict mapping enforced.

Reproduced and fixed in this replacement:

- Credential-shaped case id (`sk-...`) echoed verbatim in `case_id`
  and the battery still passed; credential-shaped input echoed
  upper-cased in `output` and passed. Now credential-shaped
  id/input/expected (including fullwidth and homoglyph marker
  shadows) are refused whole and never echoed in `case_id`,
  `output`, or the receipt.
- A "missing" case carrying input/expected, a "forbidden" case
  carrying input, or a forbidden case with a forbidden-scope flag
  still satisfied composition and overall `passed`. Now missing and
  forbidden cases must carry no input/expected, and overall `passed`
  requires the exact status multiset passed x3 /
  failed_missing_input / refused_forbidden_scope.
- Fullwidth (`ｃ1`) and NFD duplicate ids counted as distinct. Ids
  must now be NFC/NFKC-canonical (NFD/fullwidth refused, never
  echoed), control/format characters refused, and duplicates are
  checked on an NFKC+casefold key.
- Hostile values raised raw `RuntimeError` echoing caller text
  (`tools` with hostile `__bool__`, id/input `str` subclass with
  hostile `strip()`, `scope` with hostile `__eq__`, hostile
  generator). Now exact-type/exact-value screens never call caller
  `__eq__`/`__bool__`/`strip()`, and iteration failure fails closed.
- Unknown extra fields (e.g. `admin: true`) passed; scope variants
  (`LOCAL`, ` local`) passed. Now the case schema is a strict
  allowlist and scope/permission must be exactly `local`.
- Unbounded case count (5,000 cases retained), id, and text. Now
  bounded at 1,000 cases, 128-char ids, 4,096-char text, 16 fields;
  overflow fails closed.

Identity disposition is stated in the module docstring. No external
tool is run (`external_tools_run: 0`) and no extra permission is
granted or needed (`artifact_permission: unchanged`).

## Tests and CI wiring

- `Forge/tests/test_utp243_reliability_battery.py`: 16 tests
  (15 present at PR #5023 head d45e6e56, correcting the stale
  13 claimed, + 1 Muse X12 regression), direct locally; fresh CI
  on the replacement PR is the merge gate.
- `docs/collaboration/UTP-243-PROBE.py`: adversarial probe, 10/10.
- Standalone unfiltered UTP-243 line added to the test-forge tier-1
  step in `.github/workflows/friday-universe-ci.yml` (main workflow
  blob `c15d19d14b13f0857d06869c460a6ba625437e08` verified byte-exact
  before insertion; YAML validated).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR. — Muse 002

Muse X12 author-fix (claim 8102145133, per Muse X12 NEEDS verdict
8098704590 on PR #5023 head d45e6e56, main Muse assignment):
credential label variants secret-1/token-1/auth-1/key-1/
credential-1/privatekey-1, s.e.c.r.e.t-1, %73ecret-1/%2573ecret-1,
akia123/aiza123 refused as ids/input/output, never echoed; benign
secretary-1 still passes. Evidence refreshed: 15 tests present at
#5023 head (stale 13 corrected) + 1 regression = 16. Five states:
implemented YES / tested PARTIAL (local tests; fresh CI on
replacement PR) / merged NO / deployed NO / production-verified NO.
Author does not self-verify or self-merge; paired verdict requested.
