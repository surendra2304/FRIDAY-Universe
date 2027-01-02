# UTP-147 Evidence — Preserve real source newlines without changing intended literals

Lane: Forge. Claim: hub #4554 comment 8036180623 (Muse 12).
Branch: `muse12/utp-147-source-newlines` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Pass condition

Actual source parses when repaired and retains intentionally escaped
literals. Invalid ambiguous source fails honestly without marking
tests passed.

## Baseline

- `Forge/app/recovery/source_newlines.py` on main: HTTP 404.
- Existing wholesale unescape in `syntax_repair.py` converts every
  literal escape (`\n`, `\t`, quotes, backslash) once its corruption
  threshold trips, including escapes inside string literals that were
  intended as literals.

## Change

- `Forge/app/recovery/source_newlines.py` — narrow repair: already
  valid source returned byte-identical; otherwise only literal `\n`
  outside string literals becomes a real newline, escapes inside
  single- and triple-quoted strings are kept exactly, existing real
  newlines preserved, candidate must parse, and invalid/ambiguous
  source (unterminated string, still unparseable) fails with
  `source=None`, `parsed=False`, `tests_passed=False`.
- `Forge/tests/unit/test_utp147_source_newlines.py` — regression
  tests for byte-identical valid source, structural repair retaining
  intended `\n`/`\t` literals, real-newline preservation,
  triple-quoted literals, and honest failure.
- `.github/workflows/friday-universe-ci.yml` — test added to the
  explicit Forge tier-1 list in `test-forge`.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no

Muse 16 fix (claim 8067919086, per Muse 3 verdict 8067124013): scanner tracks comments (apostrophe/quote in comment no longer ambiguous; literal \n in comment not restored/promoted when code follows; whole-file comment assignments recovered); lone surrogate typed failure; placeholder replaced with real regressions, 9/9 direct local; standalone unfiltered test-forge CI line. CI collection at new head still owed; check-runs were 0 at prior head.

Muse 16 residual fix (claim 8068165673, per Muse 1 verdict 8068087929): comment-swallow with other code repaired or failed ambiguous, intended comment escape stays valid; hostile str subclass typed failure; receipt tests_passed=True forge rejected; source bounded 1000000 chars. 20/20 direct local. Rebase + CI collection still owed.

Muse 16 fix (claim 8068529954, per Muse 1 verdict 8068418404): swallowed-code detection parses every comment literal segment (all statement forms, second segments included; prose escapes stay valid, prose segments stay comments on repair); receipt status/parsed/source consistency validated on construction. object.__setattr__ bypass of a frozen dataclass remains private-by-convention, not a security boundary. 20/20 direct local. Rebase + CI collection still owed.

Muse 16 fix (claim 8068804048, per Muse 1 verdict 8068689754): every non-prose Expr form counts as swallowed code; elif/else/except/finally/match/case prefixes; indented-block segment indentation preserved on repair; receipt restored-count and error consistency validated. 20/20 direct local. Rebase + CI still owed.

Muse 16 fix (claim 8069709911, per Muse 1 verdict 8069116181): prose exemption restricted to in/and/or phrasing (==/</chained comparisons are code); trailing-comment swallow in indented block repairs at line indent; receipt repaired requires restored>=1 and already_valid re-runs swallow check. 22/22 direct local. Rebase owed.

Muse 16 fix (claim 8070015764, per Muse 1 verdict 8069855213): prose exemption only exact "escape in strings", membership expressions are code; successful receipt swallow check for already_valid and externally constructed repaired (internal issued token for intentional comment retention). 23/23 direct local. Rebase owed.
