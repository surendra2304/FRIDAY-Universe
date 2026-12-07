# CFG Reconciliation — Filed §7 Table vs Revised §7 Register (2026-12-05)

Coordinator reconciliation (done first-hand 2026-12-05 ~04:52 IST) between:
- FILED design §7 (reviews/board-cutover-fixture-design-2026-12-05.md, lines 119–132,
  18,331 bytes, sha 1bdb79ae) — 14 gaps CFG-01..CFG-14 as originally numbered.
- REVISED design §7 (reviews/board-cutover-fixture-design-REVISED-2026-12-05.md,
  sha 1210f77c, filed ~04:47 IST) — 14-entry register with DIFFERENT numbering/subjects.

The revised register does NOT use the filed numbering. The mapping below is the
coordinator's, made by substance, not by number. Nothing here invents a closure:
each row names where the substance sits in the revised design or what stays open.

## Mapping table (filed gap → revised coverage → status)

- Filed CFG-01 (exact board source path(s), incl. sharded source enumeration)
  → Revised §1 (all paths: /tmp/WORK_BOARD.pre-migration.yaml, WORK_BOARD.yaml,
  board/staging/WORK_BOARD.manifest.yaml, board/indexes/records.jsonl,
  board/shards/shard-NNNN.yaml) + §3 + §6.2 (shard inventory in the manifest).
  Status: CLOSED in substance (the set is the preserved legacy board; the shard
  inventory is the enumeration).
- Filed CFG-02 (exact record inclusion rules defining the 1,620-record set)
  → Revised §2 (exactly 1,620 records, every record a mapping, original order,
  ordinals 1–1620, no omission) + §3 (nine 180-record ranges).
  Status: CLOSED in substance (the set IS the legacy board's records, byte-for-byte).
- Filed CFG-03 (exact record fields in the baseline snapshot)
  → Revised §2 (no field omitted/summarized/shortened/rewritten) + §3 (manifest fields).
  Status: CLOSED in substance.
- Filed CFG-04 (snapshot serialization/canonicalization + SHA-256 input rule)
  → Revised CFG-07 (Canonical YAML v1; PyYAML==6.0.2; UTF-8; LF; one final newline;
  sorted mapping keys; two-space block style; no wrapping; SHA-256 of canonical bytes)
  + §4 verification condition (per-record hash equality).
  Status: CLOSED. (Filed CFG-04 = revised CFG-07.)
- Filed CFG-05 (complete manifest schema)
  → Revised CFG-04 (exactly nine top-level fields; record_index exactly three fields;
  shard entry exactly seven fields; schema v2; strict unknown/missing-field rejection) + §3.
  Status: CLOSED. (Filed CFG-05 = revised CFG-04.)
- Filed CFG-06 (manifest keys for identity/version/source/commit/hash/count)
  → Revised §3 (source_commit full SHA; source_legacy_sha256 64 lowercase hex;
  total_records 1620; generation rules) + revised CFG-04.
  Status: CLOSED (folds into revised CFG-04 + §3).
- Filed CFG-07 (exact source revision/commit selected for the baseline)
  → Revised CFG-03 PARTIALLY CLOSED + §7.1 BASELINE_SOURCE_COMMIT open.
  Status: OPEN — house decision, correctly flagged. No commit SHA may be inserted
  until it is selected and verified.
- Filed CFG-08 (fixture path/storage location + version retention convention)
  → Revised CFG-13 PARTIALLY CLOSED (staging paths, generation counter, journal,
  obsolete-shard archive fixed; permanent storage + versioning policy open)
  + §7.1 FIXTURE_STORAGE + FIXTURE_VERSIONING open.
  Status: OPEN in part — correctly flagged.
- Filed CFG-09 (cutover-baseline validator invocation + fixture lookup mechanism)
  → Revised CFG-10 CLOSED + §4B/§6.4 (exact invocation with BOARD_STORAGE_MODE
  and BOARD_MANIFEST_PATH).
  Status: CLOSED.
- Filed CFG-10 (failure codes/messages + validator output structure)
  → Revised CFG-11 CLOSED + §5.3 (builder exit codes 0–12, validator exit codes 0–8,
  stable failure identifiers, JSON/JSONL output).
  Status: CLOSED.
- Filed CFG-11 (operator response, evidence retention, escalation after failure)
  → Revised §5.1 (cutover failure rule) in part + §7.2B (operator runbook NOT
  supplied to the lane in this round — see §7.2 correction below).
  Status: PARTIALLY CLOSED. The runbook-owned procedure (operational execution,
  handoffs, recovery responsibilities, cutover/rollback procedure, evidence-archival
  acceptance) remains OPEN until the runbook text is supplied and applied.
- Filed CFG-12 (approval authority + qualifying reasons for re-baselining)
  → Revised §5.4 (explicit programme authorization only) + §7.1 (re-baseline
  authorization + count open).
  Status: OPEN as a decision — correctly flagged. "Qualifying reasons" beyond
  explicit authorization are not defined.
- Filed CFG-13 (producer/approver roles + required approval evidence)
  → Revised CFG-12 HOUSE_DECISION + §7.1 FIXTURE_PRODUCER + FIXTURE_APPROVER open.
  Status: OPEN — correctly flagged.
- Filed CFG-14 (sharded snapshot consistency rule when multiple shards are read)
  → NO dedicated revised row; substance in §4 (per-record canonical equivalence for
  all 1,620 records; legacy_count = manifest.total_records = index_entry_count =
  sum(shard.records) = 1620; unique-ID, ordered-ID and ID-set equalities) + §6.
  Status: CLOSED in substance FOR THE CUTOVER BASELINE. The day-to-day reading
  rule after cutover is the §7.2C item (see below).

## Counts

- Closed in substance: 10 of 14 (CFG-01, 02, 03, 04, 05, 06, 09, 10, 14-cutover,
  and CFG-11 in part).
- Still open: CFG-07 (baseline commit), CFG-08 in part (permanent storage +
  versioning policy), CFG-12 (re-baseline authority/count), CFG-13 (producer/
  approver), CFG-11 in part (runbook procedure), CFG-14 day-to-day half.
- Extra closures in the revised register that were NOT filed gaps: revised CFG-08
  (file/bridge byte limits) and revised CFG-09 (evidence-reference integrity) —
  additional specified rules, not filed-gap closures. Revised CFG-05 (index format)
  and CFG-06 (shard layout) are sub-parts of filed CFG-02/03/05, already counted.

## CORRECTION to revised §7.2 — supply gaps, not existence gaps

Revised §7.2 lists three artifacts as "not supplied": (A) migration execution plan,
(B) operator runbook, (C) sharded-mode board-builder spec — and treats their contents
as still needed. All three EXIST on disk in the filed Option C package and were simply
never pasted to the lane in this round:
- (A) Migration execution plan: reviews/board-migration-execution-plan-2026-12-05.md
  (39,945 bytes, filed).
- (B) Operator runbook: reviews/board-migration-runbook-2026-12-05.md (60,126 bytes,
  2,110 lines, filed + verified).
- (C) Sharded-mode board-builder spec: reviews/board-builder-spec-2026-12-05.md
  (35,663 bytes, 1,230 lines, filed + verified) — this IS the day-to-day protocol
  §7.2C asks for (board updates as transactions, journal, publish order).
Follow-up owed: supply those three texts to the lane (CG5 or G1) for a §7.2-closing
round — it should close §7.2A/B/C and the CFG-11 runbook procedure + CFG-14
day-to-day half without inventing anything. Until that round runs, §7.2 stays open
as a supply gap, not a missing-artifact gap.

## Remaining opens (after this reconciliation)

1. Six HOUSE_DECISION items (§7.1): BASELINE_SOURCE_COMMIT, re-baseline authorization
   + count, FIXTURE_PRODUCER, FIXTURE_APPROVER, FIXTURE_STORAGE, FIXTURE_VERSIONING.
2. §7.2 supply round (three texts above) — owed to a lane.
3. Truncated passages in the filed revised design ([view truncated] marks, 4 lines) —
   CG5 re-output job sent ~04:48 IST; patch the filed copy when it lands.
4. No migration execution until the six decisions + §7.2 round + truncated passages
   are resolved. The preserved legacy baseline remains authoritative.
