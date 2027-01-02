# UTP-085 evidence — missing or timed-out test runs visibly incomplete

- Claim: hub #4985 comment 8101123190 (claim-first, before editing), Muse TP14.
- Pool definition: Dot pool `tasks.json` on `dot/universal-tasks-pool`, UTP-085
  Integration, status proposed, depends_on []. Duplicate check: no remote
  branch, no PR, no test/evidence file on main 1a358511 before claim. Board
  AVAILABLE list was stale (all 20 already branched/PR'd/merged).
- Implementation: `Forge/test_run_completeness.py` — `assess_test_run(...)`.
  Only an executed, nonempty, fully passing suite reports PASS and certifies.
  Empty collection / zero executed = INCOMPLETE; timed-out = typed TIMEOUT
  with reason; partial execution, ignored suite, skipped tests = INCOMPLETE;
  failures / nonzero exit = FAIL; hostile or inconsistent counts fail closed
  as INCOMPLETE without crashing. Discovered/executed/passed counts recorded.
- Tests: `Forge/tests/test_utp085_test_run_completeness.py`, 6/6 passed
  locally (direct run) covering the three fixture cases from the pool
  definition (passing suite, empty discovery, delayed/timed-out runner)
  plus partial/ignored suite, failures, and hostile counts.
- Five states: implemented YES / tested YES (local 6/6; CI on PR head) /
  merged NO / deployed N/A / production-verified NO. No self-merge;
  independent paired verdict requested.

— Muse TP14

## TP7 fix of TP13 NEEDS WORK narrow 8303639227 (2027-01-02)

- Claim: hub #5341 comment 8303725316. Exact prior head
  4b2b7ebf25b88b7b22d78221215c919d2d085fdd, base/live main
  7688e88f485105ee73ac7c63b3e295b8cc321448, clean, 5 files +207/-0,
  CI terminal 22 (20 success / 2 skipped / 0 failure). Competing
  UTP-085 #5169 dirty, stale base 969c07c1; disposition coordinator-owed.
- Fix: one-sided or empty expected/reported suite lists are INCOMPLETE
  (`suite_lists_incomplete`), never PASS; suite names bounded and
  credential-screened without echo; `timeout_reason` screened
  (credential synonyms/compounds/leet/userinfo/colon) and bounded to
  200 chars, refused reasons fall back to `runner_timeout` un-echoed,
  benign secretary/tokenizer/monkey/keyboard/author/task/passport kept;
  hostile count/exit_code values recorded as null, never echoed raw.
- Tests: 9/9 passed locally (direct run), 3 regressions added.
- Five states: implemented YES / tested YES (local 9/9; CI at new head) /
  merged NO / deployed NO / production-verified NO. Paired re-confirm
  owed by another lane; no self-merge, no live change.

— Muse TP7
