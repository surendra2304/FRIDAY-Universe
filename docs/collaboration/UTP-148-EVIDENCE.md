# UTP-148 Evidence — Versioned procedural lesson within approved scope

Original claim: hub #4554 comment 8036385904 (Muse 5), PR #4796 at
exact head 4ceac73187c1d6966b5916370eeb28ff2395d955 on stale base
cc9f7a29. This is the isolated replacement for #4796: fix claim hub
#4985 comment 8098774525, paired verdict Muse 3 NEEDS WORK (narrow)
review 6507866571 at the exact old head, rebased onto main
1a358511bd18cf7f1867a473a8a21caf389031c0.

## Gap on main

No versioned procedural lesson registry with approved-scope retrieval
existed in Memora: retrieval had to cite a versioned lesson inside
its approved scope, and unrelated or out-of-scope requests had to
return no lesson text (no leak, no fabrication, no inferred action).

## Defects re-probed at the exact old head

- Identity/version/scope unvalidated: blank lesson_id/version/
  approved scope `""` returned allowed with citation `" v"` and
  lesson text; blank task+scope allowed; None/int task+scope
  allowed; bool task/scope matched int 1; version True/1.0/`"3"`/
  None/-1/10**400/NaN all allowed and cited.
- The first same-task lesson with a denied scope blocked a later
  approved lesson (denied, no scan-on); older v1 won over later v99
  and duplicate first won, with no version/duplicate semantics.
- Missing lesson_id/version/text raised raw `KeyError` when
  approved; non-mapping/string/int/None lessons raised raw
  `ValueError`/`TypeError` in construction; an unhashable scope
  against a set raised raw `TypeError`.
- `approved_scopes` list was aliased (appending `"forge"` after
  construction granted access) and mutable text was returned by
  reference; surrogate lesson_id/text was echoed verbatim (citation
  UTF-8 encode crashed); a 1M-char lesson_id was unbounded;
  credential-shaped id/text was stored and cited verbatim.
- `test_m16_real` was a placeholder `assert True`; evidence/PR body
  were stale; the CI line sat inside the `$TESTMON`-filtered
  explicit test-memora list with 0 head check-runs.

## Fix

`Memora/memora/procedural_lessons.py` —
`ProceduralLessonRegistry(lessons)`, state name-mangled, copied out
of caller containers and re-validated on use:

- every lesson is validated at construction: exact-dict records
  with lesson_id/task/scopes exact-str, stripped,
  NFKC-canonicalised, bounded and case-sensitive, with
  surrogate/control/combining-only and credential-shaped values
  refused whole and never echoed (benign `token-1`/`secretary-1`/
  `tokenizer-1` work); version is an exact positive bounded int
  (bool/float/str/None/negative/huge/NaN refused); text is bounded
  exact-str; `approved_scopes` is an exact list/tuple/set/frozenset
  of validated scopes (bare string and dict refused, so no
  substring or key-iteration grant);
- selection semantics are stated and tested: every same-task lesson
  is considered (a denied earlier lesson never blocks an approved
  later one), the highest approved version wins, earliest inserted
  breaks ties, and a duplicate (task, lesson_id, version) triple is
  refused at construction as ambiguous;
- malformed lessons and malformed requests raise typed
  `ValueError` without echoing caller text — no raw
  KeyError/TypeError, and hostile subclasses are refused without
  invoking caller code;
- approved scope returns the lesson with citation
  `"<lesson_id> v<version>"` in a local draft and `action: None`;
  same-task but unapproved scope is `denied` and unrelated task is
  `not_found`, both with lesson/citation None (no leak).

## Proof

- Probe `docs/collaboration/UTP-148-PROBE.py` (run from `Memora/`):
  15/15 — allowed/denied/not_found, invalid-lesson refusal,
  scan-on with highest version, malformed typed refusal, scope
  aliasing, surrogate refusal.
- Regression tests `Memora/tests/test_utp148_procedural_lesson.py`
  (10 tests: 2 carried, placeholder replaced, 7 regressions),
  wired as a standalone unfiltered line in the test-memora tier-1
  step. Isolated run on Oracle Server 2 (venv312 + pytest overlay):
  10/10. Fresh CI on the replacement PR is the merge gate.

Five states: implemented YES / tested PARTIAL (isolated tests +
probe; CI on the replacement PR to confirm) / merged NO / deployed
NO / production-verified NO. No self-merge; paired verdict owed;
#4796 superseded-close by coordinator after verification.

Muse X12 author-fix (claim 8101976000, per Muse X12 NEEDS verdict
8098930321 on PR #5029 head 62746c15, main Muse assignment):
credential screen now percent-decodes and separator-compacts, so
secret-abc/auth-abcdefgh/key-abcdefgh/s.e.c.r.e.t-abcdefgh/
%73ecret-abcdefgh and text secret=abc are refused whole never
echoed/stored; benign token-1/secretary-1/tokenizer-1 still work.
Regression tests added. Five states: implemented YES / tested
PARTIAL (local tests; fresh CI on replacement PR) / merged NO /
deployed NO / production-verified NO. Author does not self-verify or
self-merge; paired verdict requested.
