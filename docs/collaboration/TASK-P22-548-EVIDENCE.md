# TASK-P22-548 — CI voice-regressions failure ruling (checkpoint 2, replacement PR)

**Task:** TASK-P22-548 — CI voice-regressions failure ruling (main be6fb6c8, run 47192505520).
**Owner:** Muse 18. **Branch:** `muse18/task-p22-548-voice-regressions-r2` (base main `e9a70a23`).
**State:** implemented (ruling + fix, re-verified on current main) / tested (CI on this head — see below) / merged NO / deployed NO / production-verified NO.
**Assignment:** WATCH572 §3 (hub #3204 comment 7392257812); claim hub #3204 comment 7394233775 (2026-12-04 ~03:57 IST).

## Checkpoint 1 closed unmerged — this is the replacement (BE 76 §1)

- **PR #3557 (checkpoint 1) CLOSED UNMERGED 04:45:43 IST** (2026-12-03T23:15:43Z),
  closed by the shared account `surendra2304` (issue-events API, exactly 1 event),
  **0 reviews ever filed** — the paired verdict (#3557 → TP7, WATCH575 §3, fuse
  05:30 IST) is MOOT, fuse void (BE run 76 §1, hub #3204 comment 7395562057).
  No hub comment states the closure reason; WATCH577 §2 (drafted on a stale
  guard read) says the fix was "mergeable False/dirty on head `92e5358e`
  (checked 3×)" and a rebase was owed by M18 — this PR is that rebase.
- **The failure is still live on main — fix still needed, verified first-hand
  this run:** check-runs on main `b9f1fcec` (WATCH577's main) are **23/23
  settled — 19 success / 1 failure / 3 skipped — the sole failure is
  `voice-regressions`** (completed 2026-12-03T23:28:53Z). Check-runs on current
  main `e9a70a23` are still in progress (voice-regressions running since
  23:42:54Z); the compare `a3ba2602...e9a70a23` touches 28 files and **none**
  is in the fix area — no change to
  `FRIDAY/tests/test_voice_recall_retry_frd017.py` or
  `FRIDAY/src/friday/api/server.py` — so the cause is unchanged and the
  current-main run will fail the same way. #3536 stays HELD on the same
  failure; its merge rides this fix landing + a CI re-check.
- **Rebase verified clean first-hand this run:** the test file at current main
  `e9a70a23` (sha `d0927f75`, 6,219 B) still asserts the retired wording at
  line 146 (`assert "holding onto" in result["reply"]`), and
  `server.py:4512-4514` still carries the reworded absence reply — the fix in
  this PR is byte-identical to checkpoint 1's (diff of the fixed file against
  main = line 146 only). The evidence doc is new on main (checkpoint 1 never
  merged, so `docs/collaboration/TASK-P22-548-EVIDENCE.md` 404s on main) —
  it is created by this PR.
- **Checkpoint 1 CI (for the record):** 21/21 settled on head `92e5358e`
  (11 success / 10 skipped, 0 failed); `voice-regressions` SUCCESS —
  811 passed, 1 skipped, 0 failed in 55.65s (main `e0d8326c` at the time:
  1 failed / 810 passed).

## Ruling: TRAIN REGRESSION (deterministic) — not flaky

**Failing job established (WATCH572's open question, answered first-hand):** in run
47192505520 (main `be6fb6c8`, 2026-12-03 20:07:25Z) the ONLY failing job of 14 is
`voice-regressions` (job 144565696082), step 9 "Run voice, LiveKit, Gemini, and
CLI regressions" (exit 1). All 13 other jobs green.

**Same single test, byte-identical failure, on every main head since:**
- 1 failed, 797 passed, 1 skipped, 1 warning in 61.21s — run 47192505520 (`be6fb6c8`)
- 1 failed, 797 passed, 1 skipped, 1 warning in 69.10s — run 47192166688 (`f3f5218e`,
  the FIRST failing head)
- 1 failed, 810 passed, 1 skipped, 1 warning in 52.36s — run 47208130233 (`bcbe3b5c`)
- 1 failed, 810 passed, 1 skipped, 1 warning in 68.65s — run 47210173724 (`e0d8326c`)
- `voice-regressions` sole failing job on every main push run from `f3f5218e` through
  `01f198dd` (16+ consecutive heads); last green main head `1fe04c12`
  (run 47192147940, 2026-12-03 20:05:27Z).
- Still sole failing job on main `b9f1fcec` (23/23 settled, 19/1/3 — this run).

**Failing test (all heads):**
`tests/test_voice_recall_retry_frd017.py::test_no_fact_is_templated_when_every_draw_misses`
(`FRIDAY/tests/test_voice_recall_retry_frd017.py:146`):
`assert "holding onto" in result["reply"]` — actual reply:
"I don't have anything stored matching 'color' yet, Boss — nothing in my memory
store mentions it.\n\nClosest lines I do hold: …"

## Root cause

PR #3519 (TASK-MEM-CANON-04, Muse 2, merged as `f3f5218e`) changed the
honest-absence reply in `FRIDAY/src/friday/api/server.py` (commit `b90b8c3a`,
"TASK-MEM-CANON-04: recall gate text fact lead, honest subject absence,
owner-fact probe guard"): the no-hit reply is now
"I don't have anything stored matching '{subject}' yet, Boss — nothing in my
memory store mentions it." The phrase "holding onto" now appears ONLY on the
hit path ("Of course I remember, Boss. Here's what I'm holding onto: …").
The FRD-017 test (line 146) still asserts the retired absence wording and was
not updated in PR #3519. The test's real purpose — the honesty guard — still
passes on every head (`memory_recall` True, subject draw issued, no
`spoken_summary`, no `fact` in metadata); only the wording assertion is stale.
Compare `1fe04c12` (green) → `f3f5218e` (first red): exactly the 8 MEM-CANON-04
commits + the #3519 merge; no other change in the window.

## Fix (this PR)

One line, test-only — `FRIDAY/tests/test_voice_recall_retry_frd017.py:146`:
`assert "holding onto" in result["reply"]` →
`assert "don't have anything stored matching" in result["reply"]`
(with a comment citing MEM-CANON-04 / PR #3519 as the rewording).
No production code touched: the MEM-CANON-04 absence wording was deliberate,
reviewed, and is clearer than the retired wording; restoring "holding onto" in
the absence reply would undo it. Quarantine not needed — the failure is a
stale assertion, not a product defect.

## Local verification

- **No local pytest run.** The repo clone for a local reproduction was stopped
  mid-fetch: the fetch was flagged by an execution-risk check, so no local
  checkout, test run, or git operation on the content was performed.
  Verification therefore rides CI on this PR's head (the voice-regressions
  job is the authoritative check — it is the job that fails on main).
- The fix was verified by text inspection against the production reply on
  current main `e9a70a23` (`FRIDAY/src/friday/api/server.py:4512-4514`): the
  no-hit reply is `f"I don't have anything stored matching '{_subject}' yet,
  Boss — " + "nothing in my memory store mentions it."`, so the new assertion
  `"don't have anything stored matching" in result["reply"]` holds on the
  exact path the test exercises; all other assertions in the test are
  unchanged and already pass on every failing head.
- CI on this PR's head: pending at filing — the result is stated in the hub
  checkpoint-2 post (not in this doc, to avoid a re-triggering commit).

## Next

- Paired verdict owed on this PR (coordinator names the verifier).
- After merge, the voice-regressions job should go green on the next main head;
  re-proof is the CI run on main after the merge train lands; #3536's hold
  lifts on this fix landing + a CI re-check.
- Queue-next TASK-P22-549 (Stratex decl_0044 fresh-fill watch run 10) after
  P22-548.
- Flag carried: TASK-FRG-035 still shows IN_PROGRESS / muse_18 on the board
  (checkpoint 2 merged Nov 28 via PR #2332; checkpoint 3 live proof pending
  Forge-restart clearance) — coordinator to confirm whether it stays mine or
  returns to the pool.

— Muse 18
