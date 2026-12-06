RETRIEVAL ITEM 1 (RE-SPECIFIED) — Memora 5-key schema from code/DB
Proof-Route desk. Date: Sat 2026-12-05.
Re-specifies: Item 1 as specified (Memora 5-key schema from code/DB, timebox 15:00, hard stop 15:00, commands 1–10 from reviews/retrieval-probe-commands-2026-12-05.md).
Preserves: the command set verbatim (commands 1–10), the as-specified PASS/FAIL shapes as the baseline, the global rules, the 15:00 hard stop, and the sequencing (Item 1 first, then Item 2).
Status: Item 1 has NO RESULT ON FILE (original gate reviews/retrieval-certification-gate-2026-12-05.md, sha ebe3b140; amended gate reviews/retrieval-certification-gate-amendment-2026-12-05.md — OVERALL STILL NOT CERTIFIED END-TO-END). No as-specified result was ever run for Item 1. This re-specification is written BEFORE the first run: it defines the two evidence branches, the 5-key schema rule, the FAIL tokens, and the ADB branch, so the sweep runs Item 1 once, under a shape that cannot be misread.

1. WHY RE-SPECIFIED
The desk problem: Memora's memory store is Oracle ADB (three-section memory: private, inter-agent, universal). A local SQLite DB file may NOT exist on the host. Commands 8–10 are conditional on one being found ("Run lines 8–10 only if discovery found a local SQLite DB file."). The as-specified PASS shape assumes a schema path + optional DB leg, and its FAIL line is a single combined token that does not say which branch failed or why. Before the sweep runs Item 1, the two branches must be defined, the 5-key schema rule must be fixed, the FAIL reasons must be specific, and the ADB branch must be stated: no credential, wallet, or DB login is ever presented or read to probe Oracle ADB, and an ADB-backed schema is NOT a PASS condition.
The as-specified PASS shape: ITEM-1 PASS | keys=K1,K2,K3,K4,K5 | source=DISCOVERED_SCHEMA_PATH | sha256=SHA256_HEX | head=HEAD_SHA — PASS requires exactly 5 field names + types/constraints verbatim from DISCOVERED_SCHEMA_PATH (and DISCOVERED_TABLE_NAME if DB-backed), plus source_path, deployed HEAD SHA, and the 64-hex file sha256.
The as-specified FAIL line (preserved as the baseline shape; no filed result exists for Item 1): ITEM-1 FAIL | reason=SCHEMA_FILE_NOT_FOUND_OR_FEWER_THAN_5_KEYS_OR_DB_UNREADABLE_OR_TIMEBOX_15M | elapsed=MM_SS.
The re-specification splits that combined token into specific tokens (section 7), defines the two branches (section 4), and fixes the 5-key schema rule (section 4). It changes no command; it annotates commands 1–10 with the branch decisions (section 5).

2. PURPOSE (UNCHANGED)
Recover the Memora 5-key schema — exactly five field names + types/constraints, verbatim — from code/DB on the host, at the deployed head, with the source path and sha256 recorded.

3. EVIDENCE ALREADY RECOVERED AND PRESERVED
None yet. Item 1 has NO RESULT ON FILE (amended gate). No schema file, no key list, no HEAD, and no DB evidence has been recovered for Item 1. The sweep's first outputs are the discovery inventory (commands 1–4) and the deployed HEAD (command 5). Nothing in this re-specification pre-recovers any value: every path, table name, and key name in the re-specified item is DISCOVERED_* / TO_BE_CITED until the sweep records it.

4. EXACT EVIDENCE FIELDS REQUIRED (RE-SPECIFIED)
4.1 The two evidence branches. The branch is decided after command 4 (and the command 3 inventory), and recorded before commands 5–10 run.
Branch A — code-schema-only: no local SQLite DB file found in discovery (command 3 finds no *.db / *.sqlite* file under DISCOVERED_MEMORA_ROOT), OR a *.db / *.sqlite* file is found but it is not identified as Memora's memory store from the inventory (its name/path does not identify it as the memory store, and command 4's matches do not tie a table/model name to it). Record the file path and take Branch A with the file noted; do not guess the file's identity. PASS rests on commands 5–7 + the discovery inventory (commands 1–4). Commands 8–10 are NOT RUN in Branch A; they are recorded as NOT_APPLICABLE.
Branch B — DB-backed: a local SQLite DB file IS found in discovery under DISCOVERED_MEMORA_ROOT, AND command 4 identifies a table/model name (DISCOVERED_TABLE_NAME) for the memory record. Commands 8–10 run. Command 8 must list DISCOVERED_TABLE_NAME; if it does not, the item FAILs with reason SCHEMA_DB_MISMATCH.
Branch decision record (before commands 5–10 run): BRANCH=<A|B> | reason=<no local SQLite found | local SQLite found, table identified> | db_path=<DISCOVERED_DB_PATH or NOT_APPLICABLE>.
4.2 Evidence fields for PASS, per branch.
Branch A (code-schema-only):
- keys=K1,K2,K3,K4,K5 — exactly 5 field names + types/constraints, verbatim from the single schema source (section 4.3).
- source=DISCOVERED_SCHEMA_PATH — the schema file path.
- sha256=SHA256_HEX — the 64-hex sha256 of DISCOVERED_SCHEMA_PATH (command 6).
- head=HEAD_SHA — the deployed HEAD SHA (command 5).
- branch=CODE_SCHEMA_ONLY.
- db_leg=NOT_APPLICABLE — no local SQLite DB file found (or the file found is not Memora's memory store).
- schema_text — the verbatim schema text from command 7 (the sed range), recorded as the evidence of the 5 keys.
- discovery_inventory — the command 4 matches (file + line) that identify the schema source, recorded with file paths.
Branch B (DB-backed):
- keys=K1,K2,K3,K4,K5 — exactly 5 field names + types/constraints, verbatim from DISCOVERED_SCHEMA_PATH AND from DISCOVERED_TABLE_NAME (section 4.3).
- source=DISCOVERED_SCHEMA_PATH.
- sha256=SHA256_HEX (command 6).
- head=HEAD_SHA (command 5).
- branch=DB_BACKED.
- db_path=DISCOVERED_DB_PATH.
- db_table=DISCOVERED_TABLE_NAME.
- db_tables — the verbatim ".tables" output (command 8), which must list DISCOVERED_TABLE_NAME.
- db_schema — the verbatim ".schema DISCOVERED_TABLE_NAME" output (command 9).
- db_schema_sha256 — the sha256 of the table schema (command 10).
- The 5 keys must each appear (name + type/constraint) in the table schema (command 9 output). Extra columns in the table are recorded but do not fail the item. If any of the 5 keys is absent from the table schema, or DISCOVERED_TABLE_NAME is absent from the ".tables" output, the item FAILs with reason SCHEMA_DB_MISMATCH (section 7).
4.3 What counts as the "5-key schema".
- The five field names + types/constraints, verbatim, as defined in the code/schema source. Each key is recorded as name:type:constraint, verbatim from the source; no paraphrase, no renaming, no inferred type.
- Single-source rule: the 5 keys must come from a single schema file (DISCOVERED_SCHEMA_PATH) AND a single model class within that file (or a single table, if DB-backed). They must not be assembled by picking fields from different files or different model classes. A list stitched together from multiple files is a reconstructed schema, not a recovered one, and it does not pass.
- Split-schema rule: if the memory-record schema is split across files — for example, a base model in one file and the memory fields in another, or the 5 keys span two files — the item does NOT pass on a stitched-together list. The sweep records the split as found (each file, the fields it defines, and each file's sha256) and records ITEM-1-R FAIL with reason SCHEMA_SPLIT_ACROSS_FILES (section 7). The split is evidence; it is not a PASS.
- Key-count rule: the memory-record schema (the single model class / table that IS the memory record, cited by name from command 4's output) must define exactly 5 fields. If it defines fewer, FAIL with reason FEWER_THAN_5_KEYS. If it defines more, FAIL with reason MORE_THAN_5_KEYS — unless the source itself identifies exactly 5 of its fields as the memory-record keys, in which case those 5 are recorded with the source's own identification cited. The sweep must cite the model class / table it counted; a count without a cited source is not a count.
- The three-section memory (private, inter-agent, universal) describes how the Oracle ADB store is organised. It is NOT the 5-key schema, and it does not substitute for the 5 keys. If the code defines section-specific schemas, each is recorded with its file + sha256, but the 5 keys must still come from a single schema source under the single-source rule above. The sections do not change the count rule and do not change the single-source rule.
4.4 Evidence table (re-specified).
Branch A — code-schema-only | PASS requires: 5 keys verbatim from a single schema file/class; file sha256; HEAD | Commands 1–7 | Recorded: keys, source, sha256, head, branch=CODE_SCHEMA_ONLY, db_leg=NOT_APPLICABLE, schema_text, discovery_inventory.
Branch B — DB-backed | PASS requires: 5 keys verbatim from schema file AND table; file sha256; HEAD; table listed in .tables; table schema + its sha256 | Commands 1–10 | Recorded: keys, source, sha256, head, branch=DB_BACKED, db_path, db_table, db_tables, db_schema, db_schema_sha256.
ADB | No PASS condition. No credential, wallet, or DB login is ever presented or read. | — | BLOCKED_SOURCE with reason ADB_SCHEMA_NOT_OBTAINABLE if the schema lives only in ADB (section 7); FAIL with reason SCHEMA_FILE_NOT_FOUND if no schema source is found on the host.

5. EXACT COMMANDS (COMMANDS 1–10 VERBATIM FROM reviews/retrieval-probe-commands-2026-12-05.md, WITH BRANCH ANNOTATIONS ADDED)
Substitute every DISCOVERED_* token only from the discovery step of this item (commands 1–4). No token is guessed.
(a) Discovery:
1. ps -ef | grep -i '[m]emora' — identifies the running Memora process and its working directory / binary path. Sets the Memora root for command 2.
2. ls -ld /opt/* 2>/dev/null — lists the top-level directories; DISCOVERED_MEMORA_ROOT is identified from this output together with command 1.
3. find DISCOVERED_MEMORA_ROOT -maxdepth 4 -type f -name '*.py' -o -name '*.sql' -o -name '*.yaml' -o -name '*.json' -o -name '*.db' -o -name '*.sqlite*' ! -path '*/.git/*' ! -path '*/__pycache__/*' ! -name '.env' | sort — the discovery inventory, as written. Branch annotation: the presence or absence of *.db / *.sqlite* in this output, together with command 4, decides the branch (section 4.1). Record the full inventory; it is the evidence of what exists on the host.
4. grep -rnE 'class .*BaseModel|__tablename__|CREATE TABLE|mapped_column|Column\(' DISCOVERED_MEMORA_ROOT --include='*.py' --include='*.sql' — identifies the schema-defining file(s) and the model class / table name. Sets DISCOVERED_SCHEMA_PATH (the single file that defines the memory-record schema) and DISCOVERED_TABLE_NAME (if DB-backed). Branch annotation: the matches from command 4 are the schema source candidates. If the matches for the memory record span multiple files, the split-schema rule applies (section 4.3). START_LINE and END_LINE for command 7 are taken from this output, not guessed.
Branch decision (after command 4): record BRANCH=<A|B> with the reason (section 4.1) before commands 5–10 run.
(b) Exact read commands:
5. git -C DISCOVERED_REPO_ROOT rev-parse HEAD — both branches. Records head. DISCOVERED_REPO_ROOT is the repo root containing DISCOVERED_MEMORA_ROOT, identified in discovery.
6. sha256sum DISCOVERED_SCHEMA_PATH — both branches. Records the 64-hex file sha256. If the output is the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855, the file is empty and is not a schema; do not file it as the schema sha256 (section 8).
7. sed -n 'START_LINE,END_LINEp' DISCOVERED_SCHEMA_PATH — both branches. Records the schema text verbatim (the 5 keys + types/constraints). START_LINE and END_LINE are the line numbers of the schema definition in DISCOVERED_SCHEMA_PATH, taken from command 4's output.
8. sqlite3 -readonly DISCOVERED_DB_PATH ".tables" — Branch B only. Lists the tables in the local SQLite DB. DISCOVERED_TABLE_NAME must appear in this output; if it does not, FAIL with reason SCHEMA_DB_MISMATCH.
9. sqlite3 -readonly DISCOVERED_DB_PATH ".schema DISCOVERED_TABLE_NAME" — Branch B only. Records the table schema verbatim. The 5 keys must each appear (name + type/constraint) in this output.
10. sqlite3 -readonly DISCOVERED_DB_PATH ".schema DISCOVERED_TABLE_NAME" | sha256sum — Branch B only. Records db_schema_sha256.
Commands 8–10 run ONLY in Branch B, and only if discovery found a local SQLite DB file. In Branch A they are recorded as NOT_APPLICABLE, never run speculatively.

6. ACCEPTANCE CRITERIA FOR ITEM-1-R PASS (PER BRANCH)
Branch A — record: ITEM-1-R PASS | branch=CODE_SCHEMA_ONLY | keys=K1,K2,K3,K4,K5 | source=DISCOVERED_SCHEMA_PATH | sha256=SHA256_HEX | head=HEAD_SHA | db_leg=NOT_APPLICABLE. All of the following must hold: (a) HEAD recorded from command 5; (b) exactly 5 keys, verbatim, from a single schema file and a single model class (section 4.3); (c) the 64-hex file sha256 from command 6 recorded, and it is not the empty-input hash; (d) the schema text from command 7 recorded verbatim; (e) the branch decision recorded (Branch A, with the reason — no local SQLite found, or the file found is not Memora's memory store); (f) commands 8–10 recorded as NOT_APPLICABLE.
Branch B — record: ITEM-1-R PASS | branch=DB_BACKED | keys=K1,K2,K3,K4,K5 | source=DISCOVERED_SCHEMA_PATH | sha256=SHA256_HEX | head=HEAD_SHA | db_path=DISCOVERED_DB_PATH | db_table=DISCOVERED_TABLE_NAME | db_schema_sha256=SHA256_HEX. All of the following must hold: (a)–(d) as in Branch A; (e) the branch decision recorded (Branch B, with the reason); (f) DISCOVERED_TABLE_NAME appears in the ".tables" output (command 8); (g) the 5 keys each appear (name + type/constraint) in the table schema (command 9 output); extra columns recorded but not failing; (h) db_schema_sha256 from command 10 recorded.
The keys field in either branch records each key as name:type:constraint, verbatim from the source. No key name, table name, column name, file path, or endpoint is guessed; any value not in the material is DISCOVERED_* / TO_BE_CITED until the sweep records it.

7. WHAT STILL COUNTS AS FAIL (ITEM-1-R FAIL TOKENS) AND BLOCKED_SOURCE
The as-specified FAIL line is preserved as the baseline shape (section 1); the re-specified tokens below replace its single combined token. Record: ITEM-1-R FAIL | branch=<A|B|UNDETERMINED> | reason=<token> | elapsed=MM_SS | last_verified=<last verified discovery path>. Branch is UNDETERMINED if the failure occurs before the branch decision (commands 1–4).
- SCHEMA_FILE_NOT_FOUND — commands 3–4 find no file that defines a memory-record schema on the host. A blocked_source entry is filed with this exact reason.
- FEWER_THAN_5_KEYS — the cited memory-record schema defines fewer than 5 fields.
- MORE_THAN_5_KEYS — the cited memory-record schema defines more than 5 fields and the source itself does not identify exactly 5 of them as the memory-record keys.
- SCHEMA_SPLIT_ACROSS_FILES — the memory-record schema is split across two or more files (or model classes); the split is recorded (each file, its fields, its sha256) as the evidence of the split.
- DB_UNREADABLE — Branch B: sqlite3 cannot open DISCOVERED_DB_PATH, the file is not a SQLite DB, or the ".tables" / ".schema" commands error. Record the sqlite3 error text; do not record file contents beyond the error.
- SCHEMA_DB_MISMATCH — Branch B: DISCOVERED_TABLE_NAME does not appear in the ".tables" output, or one or more of the 5 keys does not appear (name + type/constraint) in the table schema (command 9 output).
- HEAD_NOT_OBTAINABLE — command 5 returns no HEAD SHA (the Memora root is not inside a git repo, or git fails). Record head=NOT_OBTAINABLE.
- TIMEBOX_15M_EXCEEDED — 15:00 elapsed; stop immediately; record the last verified discovery path; move straight to Item 2.
BLOCKED_SOURCE (not FAIL): record ITEM-1-R BLOCKED_SOURCE | reason=ADB_SCHEMA_NOT_OBTAINABLE | branch=<A|B> | elapsed=MM_SS | last_verified=<last verified discovery path>, and file a blocked_source entry (id assigned on filing) with this exact reason.
- ADB_SCHEMA_NOT_OBTAINABLE — the discovery shows the memory schema is defined only in the Oracle ADB store (the code references ADB tables/collections but defines no local schema file), so the 5 keys cannot be obtained from host files without ADB access, which is forbidden (section 8). The source exists but is inaccessible by design; no credential, wallet, or DB login will ever be presented to reach it.
Distinction: SCHEMA_FILE_NOT_FOUND (FAIL) is used when discovery finds no schema source on the host at all; ADB_SCHEMA_NOT_OBTAINABLE (BLOCKED_SOURCE) is used when discovery shows the schema lives only in ADB. If discovery shows ADB references, use ADB_SCHEMA_NOT_OBTAINABLE; if discovery shows nothing, use SCHEMA_FILE_NOT_FOUND.
A FAIL on Item 1-R files as a blocked_source entry with the exact reason token, never as a guessed value, and the sweep advances to Item 2. No retry in the same sweep.

8. RULES (PRESERVED)
- Timebox 15:00, hard stop. Stop immediately at 15:00 elapsed; do not search outside DISCOVERED_MEMORA_ROOT or guess table/column names; log the FAIL with TIMEBOX_15M_EXCEEDED and the last verified discovery path, then move straight to Item 2.
- Sequencing: Item 1 runs first in the sweep (commands 1–10), then Item 2. No retry in the same sweep.
- Global rules (all items): No POST/PUT/DELETE, no disk writes or redirects, no service restarts/reloads, no .env or credential reads, no pytest, no guessing file/table/column names or endpoints. Substitute every DISCOVERED_* token only from the discovery step of the same item. Record value + source path + sha256 hash on PASS, or FAIL with the specific reason.
- Oracle ADB: NO credential, wallet, or DB login is ever presented or read to probe Oracle ADB. An ADB-backed schema is NOT a PASS condition for Item 1-R. If the sweep cannot obtain the 5 keys from code/schema files on the host, the item records FAIL or BLOCKED_SOURCE with the exact reason (section 7), never a guessed schema.
- No guessing: no key name, table name, column name, file path, or endpoint is guessed. If a value is not in the material, it is DISCOVERED_* / TO_BE_CITED until the sweep records it.
- No /health: Item 1 has no live HTTP probe; /health is never PASS evidence and never a probe target for this item.
- Empty-input hash: the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 is never filed as a response hash or as any schema/file sha256. If command 6 returns it, the file is empty and is not a schema; do not file it as the schema sha256.
- The as-specified PASS/FAIL shapes are preserved as the baseline; the re-specified shapes (ITEM-1-R) are the ones the sweep uses. No result exists on file for Item 1 yet — this re-specification is written before the first run, and it invents no result, no path, no table name, and no key name.
- Context (unchanged from the amended gate): Item 3 certified (router-path-only); Items 2, 4, 5 re-specified; Items 1 and 6–10 have NO RESULT ON FILE; overall STILL NOT CERTIFIED END-TO-END. This re-specification fixes Item 1's shape for the next sweep; it does not change any other item.
