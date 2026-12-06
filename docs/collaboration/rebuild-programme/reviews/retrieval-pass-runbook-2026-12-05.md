# Retrieval Pass Operator Runbook — Items 1–10, Commands 1–93

Date: 2026-12-05
Source: Gemini lane ("MCP Server Connection Setup" conversation, https://gemini.google.com/app/42e60c40512c2f79)
Full command sheet (the 93 commands themselves, verbatim): `reviews/retrieval-probe-commands-2026-12-05.md`
Note: this runbook references command ranges only; the commands are NOT reprinted here.

RETRIEVAL PASS OPERATOR RUNBOOK — ITEMS 1 TO 10, COMMANDS 1 TO 93. What the coordinator executes via the bridge, in order. The 93 commands themselves are NOT reprinted here; the runbook references command ranges only.
SECTION 1 — EXECUTION ORDER AND TIMEBOXES
Item 1 — Memora 5-key schema from code/DB | Host: Oracle Server 1 (10.0.0.121) | Timebox 15:00 | Commands 1–10 | Hard stop 15:00: do not search outside DISCOVERED_MEMORA_ROOT or guess table/column names; log FAIL with timebox_15m_exceeded and the last verified discovery path; move to Item 2.
Item 2 — S1:8002 live behavioural GET probe | Host: Oracle Server 1 (10.0.0.121) | Timebox 10:00 | Commands 11–16 | Hard stop 10:00: never fall back to /health as PASS and never send POST/PUT/DELETE; log FAIL with timebox_10m_exceeded; move to Item 3.
Item 3 — Forge:8006 endpoints + test paths from repo/OpenAPI | Host: Oracle Server 1 (10.0.0.121) | Timebox 15:00 | Commands 17–26 | Hard stop 15:00: do not run pytest, edit files, or infer unfound routes; log FAIL with timebox_15m_exceeded; move to Item 4.
Item 4 — Forge:8006 live behavioural GET surface + 1 real probe target | Host: Oracle Server 1 (10.0.0.121) | Timebox 10:00 | Commands 27–33 | Hard stop 10:00: never accept /health as PASS and never send POST/PUT/DELETE; log FAIL with timebox_10m_exceeded; move to Item 5.
Item 5 — Gitleaks / secrets-scan config + last host run evidence | Host: Oracle Server 1 (10.0.0.121) | Timebox 10:00 | Commands 34–43 | Hard stop 10:00: do not trigger a fresh Gitleaks scan or read .env/credential files; log FAIL with timebox_10m_exceeded and the last verified path; move to Item 6.
Item 6 — MEM-008-R1 split: deployed Memora write-path split logic + schema fields | Host: Oracle Server 1 (10.0.0.121) | Timebox 10:00 | Commands 44–52 | Hard stop 10:00: do not run pytest, edit files, or invent function/field names not printed verbatim; log FAIL with timebox_10m_exceeded; move to Item 7.
Item 7 — 3 truncated certify claims (prove CLOSE_UNRECOVERABLE_TRUNCATED_SOURCE from git history) | Host: Oracle Server 1 (10.0.0.121) | Timebox 5:00 | Commands 53–61 | Hard stop 5:00: never invent or reconstruct missing claim text; all commits truncated = PASS (CLOSE confirmed); untruncated text appears = FAIL (reopen required); otherwise FAIL with timebox_5m_exceeded; move to Item 8.
Item 8 — Sentinel baselines on Oracle Server 1 (:8008) + 1 non-/health behavioural GET probe | Host: Oracle Server 1 (10.0.0.121) | Timebox 10:00 | Commands 62–72 | Hard stop 10:00: never accept /health as PASS and never invent baseline thresholds; log FAIL with timebox_10m_exceeded; move to Item 9.
Item 9 — Futuris DB-006-R1 DB identity + forecast-scoring table/collection names (source-only) | Host: IntelX-Server (32.236.185.237) | Timebox 10:00 | Commands 73–81 | Hard stop 10:00: never open a live DB connection, never read .env/credential files, never invent table/collection names; log FAIL with timebox_10m_exceeded; move to Item 10.
Item 10 — P17-02-R1 389-ID manifest + REL-172-R1 SHA/CI evidence (host-local git only) | Host: IntelX-Server (32.236.185.237) | Timebox 15:00 | Commands 82–93 | Hard stop 15:00: zero external API calls, do not invent missing IDs, SHAs, or CI run IDs; log FAIL with timebox_15m_exceeded (noting if the CI run ID exists only on remote GitHub Actions); close the sweep.
Total sweep time: Items 1–3 = 40:00 | Items 4–6 = 30:00 | Items 7–10 = 40:00 | Total max sweep = 110:00.

SECTION 2 — GLOBAL RULES BLOCK
Read-only discipline: GET-only curl with 15s max timeout and read-only shell/git/file commands only. No POST/PUT/DELETE. No disk writes or redirects. No service restarts or reloads. No pytest. No .env or credential reads, and never print or echo secrets. No fresh Gitleaks scan (Item 5). No live DB connections or queries (Item 9). No GitHub API calls (Item 10).
DISCOVERED_* substitution rule: every DISCOVERED_* placeholder in a read command must be populated solely from that item's own discovery step on the host. Never guess a path, file, table, function, endpoint, or value. If discovery returns nothing, the item FAILs with its not-found reason — do not substitute a plausible value. TRUNCATED_ID_1/2/3 (Item 7) are placeholder tokens for the actual 3 claim identifiers from the certify recovery review and must be substituted with those real IDs before running; DISCOVERED_EARLIEST_COMMIT (Item 7, line 60) is the oldest commit touching DISCOVERED_BOARD_REL_PATH, taken from the git log output.
Evidence record format: every PASS records the verbatim observed value(s) + the exact source path + a 64-hex sha256 + the deployed HEAD SHA. No value without a source path and hash is accepted as evidence. For live probes, the value is the HTTP 200 non-empty behavioural payload (never /health) plus its response sha256.
Stop-at-timebox rule: each item's timebox is a hard stop. When the timer hits the limit, halt the current item, file its outcome (PASS, FAIL, or for Item 7, CLOSE-confirmed PASS), and advance. No item may borrow time from the next item, and no failed item is retried or re-run in the same sweep.
SECTION 3 — PER-ITEM PASS / FAIL EVIDENCE LINE FORMATS (copied from the command sheets)
Item 1 PASS: ITEM-1 PASS | keys=K1,K2,K3,K4,K5 | source=DISCOVERED_SCHEMA_PATH | sha256=SHA256_HEX | head=HEAD_SHA
Item 1 FAIL: ITEM-1 FAIL | reason=SCHEMA_FILE_NOT_FOUND_OR_FEWER_THAN_5_KEYS_OR_DB_UNREADABLE_OR_TIMEBOX_15M | elapsed=MM_SS
Item 2 PASS: ITEM-2 PASS | endpoint=GET DISCOVERED_GET_ENDPOINT | status=200 | sha256=SHA256_HEX | head=HEAD_SHA
Item 2 FAIL: ITEM-2 FAIL | reason=PORT_8002_NOT_LISTENING_OR_NO_ROUTES_OR_NON_200_OR_AUTH_REQUIRED_OR_TIMEBOX_10M | status=HTTP_CODE | elapsed=MM_SS
Item 3 PASS: ITEM-3 PASS | routes=ROUTE_COUNT | tests=TEST_COUNT | openapi_sha256=SHA256_HEX | router_sha256=SHA256_HEX | head=HEAD_SHA
Item 3 FAIL: ITEM-3 FAIL | reason=PORT_8006_NOT_LISTENING_OR_NO_OPENAPI_AND_ROUTER_OR_ZERO_TESTS_OR_TIMEBOX_15M | elapsed=MM_SS
Item 4 PASS: ITEM-4 PASS | endpoint=GET DISCOVERED_GET_ENDPOINT | status=200 | source=127.0.0.1:8006 | sha256=SHA256_HEX | head=HEAD_SHA
Item 4 FAIL: ITEM-4 FAIL | reason=PORT_8006_NOT_LISTENING_OR_NO_NON_HEALTH_GET_ROUTES_OR_NON_200_OR_AUTH_REQUIRED_OR_TIMEBOX_10M | status=HTTP_CODE | elapsed=MM_SS
Item 5 PASS: ITEM-5 PASS | config=DISCOVERED_CONFIG_PATH | config_sha256=SHA256_HEX | evidence=DISCOVERED_EVIDENCE_PATH | evidence_sha256=SHA256_HEX | head=HEAD_SHA
Item 5 FAIL: ITEM-5 FAIL | reason=NO_CONFIG_FOUND_OR_NO_HOST_RUN_EVIDENCE_FOUND_OR_UNREADABLE_FILE_OR_TIMEBOX_10M | elapsed=MM_SS

SECTION 3 — PER-ITEM PASS / FAIL EVIDENCE LINE FORMATS (continued)
Item 6 PASS: ITEM-6 PASS | write_path=DISCOVERED_WRITE_PATH | write_sha256=SHA256_HEX | schema_path=DISCOVERED_SCHEMA_PATH | schema_sha256=SHA256_HEX | fields=VERBATIM_FIELD_LIST | head=HEAD_SHA
Item 6 FAIL: ITEM-6 FAIL | reason=WRITE_PATH_NOT_FOUND_OR_NO_SPLIT_LOGIC_IN_DEPLOYED_SOURCE_OR_SCHEMA_NOT_FOUND_OR_TIMEBOX_10M | elapsed=MM_SS
Item 7 PASS: ITEM-7 PASS | verdict=CLOSE_UNRECOVERABLE_TRUNCATED_SOURCE_CONFIRMED | ids=TRUNCATED_ID_1,TRUNCATED_ID_2,TRUNCATED_ID_3 | source=DISCOVERED_BOARD_FILE | sha256=SHA256_HEX | head=HEAD_SHA
Item 7 FAIL: ITEM-7 FAIL | reason=UNTRUNCATED_SOURCE_FOUND_REOPEN_REQUIRED_OR_BOARD_FILE_MISSING_OR_TIMEBOX_5M | elapsed=MM_SS
Item 8 PASS: ITEM-8 PASS | baseline_source=DISCOVERED_BASELINE_PATH | baseline_sha256=SHA256_HEX | endpoint=GET /DISCOVERED_GET_PATH | status=200 | probe_sha256=SHA256_HEX | head=HEAD_SHA
Item 8 FAIL: ITEM-8 FAIL | reason=PORT_8008_NOT_LISTENING_OR_BASELINES_NOT_FOUND_OR_NO_NON_HEALTH_GET_OR_NON_200_OR_AUTH_REQUIRED_OR_TIMEBOX_10M | status=HTTP_CODE | elapsed=MM_SS
Item 9 PASS: ITEM-9 PASS | db_engine_var=VERBATIM_DB_IDENTITY | tables=VERBATIM_TABLE_LIST | db_source=DISCOVERED_DB_CONFIG_PATH | db_sha256=SHA256_HEX | scoring_source=DISCOVERED_SCORING_PATH | scoring_sha256=SHA256_HEX | head=HEAD_SHA
Item 9 FAIL: ITEM-9 FAIL | reason=DB_IDENTITY_NOT_FOUND_OR_SCORING_TABLES_NOT_FOUND_OR_TIMEBOX_10M | elapsed=MM_SS
Item 10 PASS: ITEM-10 PASS | manifest=DISCOVERED_MANIFEST_PATH | manifest_lines=LINE_COUNT | manifest_sha256=SHA256_HEX | rel172_sha=DISCOVERED_REL172_SHA | ci_evidence=DISCOVERED_EVIDENCE_PATH | ci_ref=VERBATIM_CI_REF | head=HEAD_SHA
Item 10 FAIL: ITEM-10 FAIL | reason=MANIFEST_389_NOT_FOUND_OR_REL172_SHA_NOT_IN_LOCAL_GIT_OR_NO_LOCAL_CI_REF_FOUND_OR_TIMEBOX_15M | elapsed=MM_SS
Notes on the formats: Item 7 PASS confirms the CLOSE — it does not recover the claims. Item 9 db_engine_var is the verbatim engine/variable name from source, never a credential value. Item 10 manifest_lines is the wc -l count and must equal 389 for the manifest claim; never reconstruct IDs.
SECTION 4 — DEPENDENCY NOTES
Items 1–3: feed the VER-TTL registry and the Batch 1b source recovery. Without them, the registry has no verified Memora schema, no live S1:8002 probe, and no Forge endpoint/test-path map.
Item 4: direct downstream use = Forge (:8006) live behavioural GET surface and one real non-/health probe target. Further downstream use: NOT STATED in this conversation.
Item 5: direct downstream use = Gitleaks / secrets-scan configuration and last host-run evidence. Further downstream use: NOT STATED in this conversation.
Item 6: direct downstream use = MEM-008-R1 split evidence (deployed Memora write-path split code path + schema fields, verbatim). Further downstream use: NOT STATED in this conversation.
Item 7: closes the 3 truncated certify claims as UNRECOVERABLE_TRUNCATED_SOURCE with git-history proof. If untruncated text appears instead, the item FAILs and the close is reopened — the claims are not recovered by guessing.
Item 8: direct downstream use = Sentinel (:8008) deployed baseline/threshold values and one non-/health behavioural GET probe. Further downstream use: NOT STATED in this conversation.
Items 9–10: feed the Futuris / Set 5 dispositions (DB-006-R1 source-level DB identity and forecast-scoring table/collection names; P17-02-R1 389-ID manifest and REL-172-R1 SHA/CI evidence).

SECTION 5 — FAILURE PROTOCOL
Filing rule: any FAIL on Items 1–10 files strictly as a blocked_source entry. Never substitute a guessed value for the missing value — a blocked_source entry is the only permitted record of a failed item.
Required blocked_source entry fields: item_id, host, status=BLOCKED_SOURCE, reason (the exact reason token from the item's FAIL line, e.g. PORT_8002_NOT_LISTENING or TIMEBOX_10M_EXCEEDED), elapsed=MM_SS, last_verified_path (the last verified discovery path and last command output). No value, no sha256, and no HEAD SHA is claimed for a failed item — those fields stay unrecorded.
Item 7 special case: a FAIL with reason UNTRUNCATED_SOURCE_FOUND_REOPEN_REQUIRED files as a blocked_source entry whose reason itself signals REOPEN_REQUIRED to the coordinator; the close is not confirmed and the claims are not recovered.
Advance-to-next-item rule: immediately after filing the blocked_source entry for a failed or timed-out item, advance to the next item in order. Never retry, never extend the timebox, and never re-run the failed item in the same sweep. Item 10 failure closes the sweep.
Downstream effect: a blocked_source entry never unblocks its Section 4 dependency — the downstream step stays blocked until a later pass recovers the item. A sweep that ends with blocked_source entries is a partial sweep, not a completed retrieval.
END OF RUNBOOK. Source: “MCP Server Connection Setup” conversation, https://gemini.google.com/app/42e60c40512c2f79 — runbook response compiled by Gemini from the command sheets for items 1–10 (commands 1–93, total max sweep 110:00). No commands were run in this task; this is the executable runbook only.
