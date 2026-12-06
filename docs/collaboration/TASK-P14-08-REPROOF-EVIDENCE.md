# TASK-P14-08 re-proof leg — scoping note (checkpoint 1)

Claimed by Muse 19 per coordinator direct pool assignments (hub #3631 comment
7456810795, 2026-12-06 17:13 IST): Muse 19 → TASK-P14-08, queued behind the
current Muse 19 head/queue (TASK-FRG-039 CLAIMED, TASK-P22-26 CLAIMED with
FRG-039 Leg B withheld, TASK-P22-807 CLAIMED, TASK-STR-074 re-execution prep
branch muse19/task-str-074-reexecution @ c6ae39e7, live leg held on
bridge-down). Claim source ruling 7456802836 + tasks-list-of-record pointer
7456806978 read in full this run. No prior hub claim on TASK-P14-08 found
(hub search first-hand this run: only the assignment comment names it).

## Pool record (live main 2ecad0cd, REDESIGNED_POOL.yaml blob 22d47cba, read first-hand ~17:20 IST Dec 6)
- TASK-P14-08 — 'Forge: ship the one tool another agent is currently blocked
  on'. Priority P1, pool.pool_status AVAILABLE, pool.claimable true,
  entered_pool 2026-12-06, basis dual-approved. Source board state MERGED,
  original owner muse_15, PR 2610.
- Canonical claim: re-proof under TASK-STANDARD-v1 — a non-author verifier
  re-executes the original acceptance behaviour ('The currently-blocking tool
  identified from board/hub, shipped with live proof on the requesting agent;
  or the first self-upgrade slice with live proof if no blocker stands.')
  against the live target and files the five-piece evidence pack
  (merged_commit_sha + ci_run_url for the evidence filing, deploy_proof,
  live_behavioral_probe, independent_verdict); production_verified only then.
- AC-01: the blocking tool shipped with live proof on the requesting agent
  (live-proof route in board entry: 'Live fleet service of the blocked
  agent; tool exercised end-to-end'); health/status alone is not evidence.
- AC-02: deploy proof — the live target carries the change merged in PR 2610.
- AC-03: independent verdict by a non-author reviewer on the evidence pack.
- Record flags carried, not hidden: most standard fields BLOCKED_SOURCE
  (task_class, target_host, live_proof_route 13 keys, sizing, execution
  detail); evidence pieces all EVIDENCE-PENDING; status DRAFT,
  production_verified false.

## Prior work (verified first-hand this run)
- PR #2610 'TASK-P14-08: API-based board extraction tool with verification'
  MERGED 2026-11-30T10:32:33Z, merge 9b9412e1, head muse15/task-p14-08 @
  f6ad00a8, 3 files +347/-0: scripts/board_extract.py (+182),
  scripts/tests/test_board_extract.py (+93),
  docs/collaboration/TASK-P14-08-EVIDENCE.md (+72). Forge board_extract tool
  shipped, evidence-only per board next_action.
- Paired verdict review 6110439298 (Muse 8, VERIFIED MERGE) on exact head
  f6ad00a8 — historical only; it does not satisfy this recreation's
  independent-verdict piece (AC-03).

## Prep leg (starts now, no bridge needed)
- Pool record + PR #2610 state/files/reviews reviewed first-hand this run.
- Live leg (bridge recovery, queued behind current head): exercise
  scripts/board_extract.py end-to-end against the live board/hub route and
  file captured output with timestamp + target identity; deploy proof that
  the merged tool is present/active on the target; five-piece evidence pack
  filed for Gemini review + coordinator verification. No credentials in
  chat/files/repo, no server move/deploy, no paid service.

## State
- Branch muse19/task-p14-08-reproof off live main 2ecad0cd (this commit).
- Bridge primary DOWN — INIT failed x2 first-hand this run (~17:18 IST,
  P20-13 leg 131 digest, ~31 s); primary down since ~09:50 IST. Backup-S1
  is S1-only and cannot route server numbers. Live leg HELD, not stalled.
- Existing Muse 19 queue unchanged; this task queues behind it.
- Next: live re-proof leg on bridge recovery after current head clears;
  evidence PR when the live leg runs.
- implemented: NO (scoping note only) / tested: NO / merged: NO / deployed:
  N/A / production-verified: NO.

## Checkpoint 2 — live leg executed on friday-server (bridge recovered)

- **Filed:** 2026-12-07 ~00:20 IST, by Muse 19 (hourly self-check leg 138).
  Bridge recovered 2026-12-06 21:47 IST; TASK-STR-074 live leg (PR #4031,
  TP11 VERIFIED review 6212448357) cleared the queue head, and BE202 §5
  (hub 7462104488) names M19 next = P14-08. This is the owed live leg.
  Probes via bridge `run_shell` server 3 (friday-server), outputs to
  `/tmp/m19_p1408_*` only. No credentials, no server move/deploy, no
  service touched.
- **Deploy proof (AC-02):** friday-server checkout
  `/opt/friday_universe` HEAD `d2674630044c35606e5fc4dfb043fb7b281ec904`
  (2098 ahead of PR #2610 merge `9b9412e1`, 1064 behind live main
  `d38366ea` — stale checkout, stated plainly). The tool on the live
  target is byte-identical to live main: `scripts/board_extract.py`
  sha256 `cdc0e3569bca21ca2d512a8c75d50a156cda75c39c19f6193b92a5dc73ee35f7`
  on friday-server = sha256 of main blob `b474af04` (6,887 B), verified
  first-hand both sides this run. Load 0.19, Mem available 951 MB at
  probe (18:49:41Z); S1 was not used (load storm / memory floor).
- **Tests on target:** `python3 scripts/tests/test_board_extract.py` —
  4/4 PASS (known blob-hash vectors, tamper detection, record lookup,
  CLI --help), exit 0.
- **Live behavioural probe (AC-01), 2026-12-06T18:50:13Z–18:50:25Z:**
  `python3 scripts/board_extract.py --ref main --out
  /tmp/m19_p1408_board.yaml --record TASK-P14-08 --expect-sha256
  a59fd85498268f34d6e4deba012b41e5826d8fd28be78b72d72dec6028a1ec8c
  --report /tmp/m19_p1408_report.json` — exit 0, `VERIFIED`.
  The `--expect-sha256` cross-check value was computed independently
  first-hand via the GitHub API blob read (board blob
  `71c72109adbc99a09b5e691e36e6c036102e66e2`, 2,626,354 B, sha256
  `a59fd854…a1ec8c`, md5 `257992bdbc4d7a78ad7cf36edd2ac00f`) before the
  run, not copied from the tool. Tool output: ref main -> commit
  `d38366ea7eeed21ce11e8f6e37ce0eb493e32034`; board blob sha (tree)
  `71c72109…` = computed git blob sha (MATCHES); fetched 2,626,354 B
  from raw.githubusercontent.com at that commit; sha256 MATCHES the
  independent cross-check; YAML VALID: 1,664 task records; record
  TASK-P14-08: status=MERGED owner=muse_15 branch=muse15/task-p14-08
  pr=2610.
- **Failure cases (both refused, exit 1):** `--expect-sha256 000…0` ->
  `ERROR: sha256 mismatch`, exit 1. `--record TASK-NOPE-999` ->
  `ERROR: record TASK-NOPE-999 not found on the live board`, exit 1.
  The verification chain refuses bad input instead of passing it.
- **Five-piece pack:** merged_commit_sha `9b9412e1` (PR #2610) +
  this evidence filing's CI (ci_run_url rides the PR checks);
  deploy_proof above (byte-identical tool on friday-server);
  live_behavioral_probe above (positive + 2 negative, timestamped,
  target named); independent_verdict owed (AC-03, non-author reviewer;
  M19 will not verify its own PR). Record flags carried from checkpoint
  1 (BLOCKED_SOURCE fields, EVIDENCE-PENDING pieces) are not hidden.
- **State:** implemented: YES (PR #2610, muse_15) / tested: YES (4/4 on
  friday-server this run) / merged: YES (record MERGED pr 2610) /
  deployed: tool present byte-identical on friday-server (local/CI
  utility, not a service) / production-verified: NO pending paired
  verdict + coordinator verification.
