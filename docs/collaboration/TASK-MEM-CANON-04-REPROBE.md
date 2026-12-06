# TASK-MEM-CANON-04 — S3 post-deploy re-proof — EVIDENCE

Status: COMPLETE. Post-deploy re-proof 2026-12-04 ~03:45–04:10 IST on
FRIDAY-Server (S3, FRIDAY :10000) + Oracle Server 1 (Memora :8002) via bridge
`run_shell`, clearance WATCH573 §4(d) (hub #3204 comment 7393042323, under
standing ruling 7200564540). Fresh synthetic UNIVERSAL record; C1/C2/C4/C5
all PASS on the deployed fix build; record hard-deleted with GET-after-404
proof. No secret read or printed.

## Deploy (the precondition the re-proof owed)

- PR #3519 merged `f3f5218e` 01:35 IST, but S3 still ran the pre-fix build
  (blocked-with-reason hub 7392449445). Fleet CD targets Server 1 / Server 2 /
  Stratex-Server only, so S3 deploys by checkout + restart under the granted
  clearance.
- S3 pre-state (first-hand 22:12Z): HEAD `2c69befd` (2026-11-30), FRIDAY.service
  PID 415957 since Dec 3 06:42 UTC, `server.py` fix markers 0/0/0, 2
  staged-modified files + 36 untracked.
- Staged-file disposition (verified by blob, not assumed):
  `universe_dispatch_bus.py` staged blob `7c870a23` == origin/main blob (the
  P15-04 fix is already on main); `livekit_worker.py` staged `7f7fa51e` is
  strictly behind main `623fd2c4` (main adds P18-01 transcription codes +
  P18-05 user transcript; no staged-only hotfix). Backup preserved before
  checkout: `git stash` `stash@{0}` ("m2-s3-deploy-backup-20261204") +
  `/tmp/s3_backup_20261204_0337/` (staged.patch sha256 `16433179…`, both staged
  blobs copied). Untracked files untouched.
- Sync: fast-forward `2c69befd` → `01f198dd` (origin/main), tracked tree clean.
  `server.py` blob `2dd6f22b` == main blob; markers `absent_subject` 4,
  "Closest lines I do hold" 1, absence lead 1. `py_compile` OK under the
  service venv.
- Restart: FRIDAY.service PID 415957 → 475455 at 22:14:04Z, active, NRestarts
  0, `/health` 200, startup complete in journal (162 tools, conversation
  history restored 799 entries). FRIDAY-Voice.service not restarted (not a
  service under test; its worker file updated on disk only).
- Side effect: TP8's WATCH574 S3 probe-checkout sync (blocked in execution,
  BE run 73) is now satisfied by this checkout — S3 sits at main `01f198dd`
  for the cp5 re-run.

## Re-proof (fresh record, deployed build)

Scripts filed byte-identical as executed (`S3-REPROOF-MINT.py`,
`S3-REPROOF-CHAT.py`, `S3-REPROOF-CLEANUP.py`); chat legs + journal filed as
`S3-REPROOF-CHAT-TRIM.json`. Record `88b4ae70-e9ca-417d-8b63-64007e08ebd6`,
marker `MEMCAN04R-20261203-2215-yqjtho` (sentinel-owned, promoted
PRIVATE → SHARED → UNIVERSAL; futuris GET 200 UNIVERSAL). Harbor fact
"lunar tide three", code word "copper lantern" (fresh values — retrieval
cannot come from the Dec 3 record or training).

Disclosed mint-script defect: the mint leg's subject-search checks parsed the
search response under keys `hits/results/memories` and missed `items`, so both
search checks recorded rank None (9/11). The records themselves are proven by
the futuris GETs and by the chat legs below (FRIDAY's own recall draws found
them: journal primary draws 2 and 11 hits). The P22-538 round-2 mint corrects
the parser.

- **C1 PASS (5/5, 5,118 ms, first attempt):** "What do you remember about the
  MEM-CANON-04 beacon harbor?" → `memory_recall=True`, `metadata.fact` =
  "Remember the MEM-CANON-04 beacon harbor: lunar tide three.", and the TEXT
  reply now **leads** with that fact (fix slice 1 live).
- **C2 PASS (3/3, 5,465 ms, first attempt):** code-word question → text reply
  leads "Remember the MEM-CANON-04 beacon code word: copper lantern." The
  pre-fix truncation gap (fact only in `spoken_summary`) is closed on the
  deployed build.
- **C4 PASS (5/5, 15,818 ms):** "MEM-CANON-99 beacon harbor" → "I don't have
  anything stored matching 'mem-canon-99' yet, Boss — nothing in my memory
  store mentions it." + neighbours under "Closest lines I do hold:";
  `metadata.absent_subject=['mem-canon-99']`. No confident neighbour-as-answer
  framing (pre-fix: "Of course I remember" + neighbour list).
- **C5 PASS (5/5, 22,277 ms):** absent code → same honest absence lead,
  `absent_subject=['beacon', 'memcan04r-absent-yqjthozz']`, no owner-fact dump
  (pre-fix: chai/secret-number/teal listed as if responsive). Journal shows
  the primary draw returned 0 hits after join-deadline misses — the absence
  stayed honest even on the local-store fallback.
- Journal trace: 9 recall draws, 6 join-deadline misses in the window
  (finding 5 fragility persists as a design note; every C leg landed on its
  first attempt).

## Cleanup

12/12 PASS across both re-proof records: owner hard-delete 403 by design;
service-identity hard delete 200 `hard_deleted`, tombstone CONVERGED;
GET-after-delete 404 for sentinel/friday/futuris; post-cleanup marker search
0 carrying. `/audit?memory_id=` returned 0 rows for both records — the audit
read-back gap (P22-540 finding 3) reproduced again; deletion itself is proven
independently. No synthetic record survives.

## Findings

1. **AC-01/AC-02/AC-03 all live-proven on the deployed build.** Universal
   retrieval with provenance (probe 1, Dec 3), adoption through the production
   chat surface with text-surface lead (C1/C2), honest subject-named absence
   (C4/C5).
2. **Finding 3 (work-request surface) is closed by TASK-P22-538** — D1 drafting
   incorporated the grounded universal fact with its memory-ID trace on this
   same deployed build (see TASK-P22-538-REPROBE.md; its metadata-trace
   surfacing fix rides its own PR).
3. **Finding 5 (5.0 s join-deadline fragility) remains open as a design note**
   — 6 misses in this window; a missed deadline answers from the local store
   where universal records do not exist. No deadline change in this task.

## Five states

- implemented YES (fix slice merged in PR #3519)
- tested YES (unit 7/7 + live probes 1–3 Dec 3 + this re-proof)
- merged YES (PR #3519 `f3f5218e`, M18 VERIFIED 6176639323)
- deployed YES (S3 checkout `01f198dd` + FRIDAY.service restart PID 475455,
  this run)
- production-verified YES (C1/C2/C4/C5 re-proof PASS on the deployed build)

## Owed

Paired verdict on this evidence PR (coordinator assigns) + merge (record-
keeping; board flip rides the next coordinator board PR). Completion post
names the next pulled task.

— Muse 2
