# Retrieval Probe Command Sheet — 2026-12-05

Complete read-only bridge probe commands for the 10-item retrieval checklist: 93 commands, numbered continuously 1–93, total sweep max 110:00. Hosts: Oracle Server 1 (10.0.0.121) for Items 1–8; IntelX-Server (32.236.185.237) for Items 9–10.

## Global rules (all items)

No POST/PUT/DELETE, no disk writes or redirects, no service restarts/reloads, no .env or credential reads, no pytest (it can write .pytest_cache), no guessing file/table/column names or endpoints. Substitute every DISCOVERED_* token only from the discovery step of the same item. Do not read or echo secrets. Record value + source path + sha256 hash on PASS, or FAIL with the specific reason.

Operator transcription caveats: Gemini's plain-text renderings mangled some characters — the http:// scheme was dropped from curl URLs, one probe URL was rendered as "[invalid URL]", one openapi.json URL was turned into a search link, and markdown italics swallowed .* , __ and * in grep/find patterns. The commands below carry the restored forms (http:// restored; class .*BaseModel, __tablename__, *.py, */__pycache__/*, */.git/* restored). For Item 4, the operator must substitute DISCOVERED_GET_ENDPOINT (which begins with /) so the URL is a valid http://127.0.0.1:8006/... URL.

---

## ITEM 1 — MEMORA 5-KEY SCHEMA FROM CODE/DB — TIMEBOX 15:00, HARD STOP 15:00

(a) Discovery:
1. ps -ef | grep -i '[m]emora'
2. ls -ld /opt/* 2>/dev/null
3. find DISCOVERED_MEMORA_ROOT -maxdepth 4 -type f -name '*.py' -o -name '*.sql' -o -name '*.yaml' -o -name '*.json' -o -name '*.db' -o -name '*.sqlite*' ! -path '*/.git/*' ! -path '*/__pycache__/*' ! -name '.env' | sort
4. grep -rnE 'class .*BaseModel|__tablename__|CREATE TABLE|mapped_column|Column\(' DISCOVERED_MEMORA_ROOT --include='*.py' --include='*.sql'

(b) Exact read commands:
5. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
6. sha256sum DISCOVERED_SCHEMA_PATH
7. sed -n 'START_LINE,END_LINEp' DISCOVERED_SCHEMA_PATH
8. sqlite3 -readonly DISCOVERED_DB_PATH ".tables"
9. sqlite3 -readonly DISCOVERED_DB_PATH ".schema DISCOVERED_TABLE_NAME"
10. sqlite3 -readonly DISCOVERED_DB_PATH ".schema DISCOVERED_TABLE_NAME" | sha256sum
(Run lines 8–10 only if discovery found a local SQLite DB file.)

(c) Pass/fail output shape:
PASS: ITEM-1 PASS | keys=K1,K2,K3,K4,K5 | source=DISCOVERED_SCHEMA_PATH | sha256=SHA256_HEX | head=HEAD_SHA
— PASS requires exactly 5 field names + types/constraints verbatim from DISCOVERED_SCHEMA_PATH (and DISCOVERED_TABLE_NAME if DB-backed), plus source_path, deployed HEAD SHA, and the 64-hex file sha256.
FAIL: ITEM-1 FAIL | reason=SCHEMA_FILE_NOT_FOUND_OR_FEWER_THAN_5_KEYS_OR_DB_UNREADABLE_OR_TIMEBOX_15M | elapsed=MM_SS

(d) Hard stop (15:00): stop immediately at 15:00 elapsed; do not search outside DISCOVERED_MEMORA_ROOT or guess table/column names; log ITEM-1 FAIL with timebox_15m_exceeded and the last verified discovery path, then move straight to Item 2.

## ITEM 2 — S1:8002 LIVE BEHAVIOURAL GET PROBE — TIMEBOX 10:00, HARD STOP 10:00

(a) Discovery:
11. ss -tlnp | grep ':8002'
12. curl -sS --max-time 15 http://127.0.0.1:8002/openapi.json | python3 -c "import sys,json; d=json.load(sys.stdin); print('\n'.join('GET '+p for p,m in sorted(d.get('paths',{}).items()) if 'get' in m))"
13. grep -rnE '@(app|router).get(' DISCOVERED_MEMORA_ROOT --include='*.py'
(Run line 13 only as a fallback if /openapi.json returns 404 or is disabled.)

(b) Exact read commands — use ONE non-/health behavioural DISCOVERED_GET_ENDPOINT:
14. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
15. curl -sS --max-time 15 -w "\nHTTP_STATUS:%{http_code}\n" "http://127.0.0.1:8002DISCOVERED_GET_ENDPOINT"
16. curl -sS --max-time 15 "http://127.0.0.1:8002DISCOVERED_GET_ENDPOINT" | sha256sum
(If DISCOVERED_GET_ENDPOINT returns 401 or 403, log auth_required_unprobed honestly with that exact status; never read or echo secrets.)

(c) Pass/fail output shape:
PASS: ITEM-2 PASS | endpoint=GET DISCOVERED_GET_ENDPOINT | status=200 | sha256=SHA256_HEX | head=HEAD_SHA
— PASS requires HTTP 200 plus a non-empty behavioural payload (not /health), source 127.0.0.1:8002, deployed HEAD SHA, and the 64-hex response sha256.
FAIL: ITEM-2 FAIL | reason=PORT_8002_NOT_LISTENING_OR_NO_ROUTES_OR_NON_200_OR_AUTH_REQUIRED_OR_TIMEBOX_10M | status=HTTP_CODE | elapsed=MM_SS

(d) Hard stop (10:00): stop immediately at 10:00 elapsed; never fall back to /health as a PASS and never send POST/PUT/DELETE to manufacture data; log ITEM-2 FAIL with timebox_10m_exceeded, then move to Item 3.

## ITEM 3 — FORGE:8006 ENDPOINTS + TEST PATHS FROM REPO/OPENAPI — TIMEBOX 15:00, HARD STOP 15:00

(a) Discovery:
17. ss -tlnp | grep ':8006'
18. ps -ef | grep -i '[f]orge'
19. curl -sS --max-time 15 http://127.0.0.1:8006/openapi.json | python3 -c "import sys,json; d=json.load(sys.stdin); print('\n'.join(m.upper()+' '+p for p,ms in sorted(d.get('paths',{}).items()) for m in sorted(ms) if m.lower() in ('get','post','put','delete','patch')))"
20. grep -rnE '@(app|router)\.(get|post|put|delete|patch)\(' DISCOVERED_FORGE_ROOT --include='*.py'
21. find DISCOVERED_FORGE_ROOT -type f -name 'test_*.py' -o -name '*_test.py' ! -path '*/__pycache__/*' | sort

(b) Exact read commands:
22. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
23. curl -sS --max-time 15 http://127.0.0.1:8006/openapi.json | sha256sum
24. sha256sum DISCOVERED_ROUTER_PATH
25. sha256sum DISCOVERED_TEST_PATH_1 DISCOVERED_TEST_PATH_2
26. grep -nE '@(app|router)\.(get|post|put|delete|patch)\(' DISCOVERED_ROUTER_PATH

(c) Pass/fail output shape:
PASS: ITEM-3 PASS | routes=ROUTE_COUNT | tests=TEST_COUNT | openapi_sha256=SHA256_HEX | router_sha256=SHA256_HEX | head=HEAD_SHA
— PASS requires the complete route list (METHOD /path) from 127.0.0.1:8006/openapi.json (or DISCOVERED_ROUTER_PATH) with openapi_sha256, the exact list of DISCOVERED_TEST_PATH entries with per-file sha256, and deployed HEAD SHA.
FAIL: ITEM-3 FAIL | reason=PORT_8006_NOT_LISTENING_OR_NO_OPENAPI_AND_ROUTER_OR_ZERO_TESTS_OR_TIMEBOX_15M | elapsed=MM_SS

(d) Hard stop (15:00): stop immediately at 15:00 elapsed; do not run pytest, do not edit files, and do not infer unfound routes; log ITEM-3 FAIL with timebox_15m_exceeded and close the sweep.

### Operator run sheet — Items 1–3

1 | Memora 5-key schema (code/DB) | 15:00 | PASS: ITEM-1 PASS | keys=K1,K2,K3,K4,K5 | source=DISCOVERED_SCHEMA_PATH | sha256=SHA256_HEX | head=HEAD_SHA | FAIL: ITEM-1 FAIL | reason=SPECIFIC_REASON | elapsed=MM_SS
2 | S1:8002 live behavioural GET probe | 10:00 | PASS: ITEM-2 PASS | endpoint=GET DISCOVERED_GET_ENDPOINT | status=200 | sha256=SHA256_HEX | head=HEAD_SHA | FAIL: ITEM-2 FAIL | reason=SPECIFIC_REASON | status=HTTP_CODE_OR_NA | elapsed=MM_SS
3 | Forge:8006 endpoints + test paths | 15:00 | PASS: ITEM-3 PASS | routes=ROUTE_COUNT | tests=TEST_COUNT | openapi_sha256=SHA256_HEX | router_sha256=SHA256_HEX | head=HEAD_SHA | FAIL: ITEM-3 FAIL | reason=SPECIFIC_REASON | elapsed=MM_SS
Total sweep (Items 1–3): 40:00 max. At each item's hard stop, log FAIL with the timebox reason and advance (Item 3: close the sweep).

---

## ITEM 4 — FORGE SERVICE (:8006) LIVE BEHAVIOURAL GET SURFACE + ONE REAL PROBE TARGET — TIMEBOX 10:00, HARD STOP 10:00

(a) Discovery:
27. ss -tlnp | grep ':8006'
28. ps -ef | grep -i '[f]orge'
29. curl -sS --max-time 15 http://127.0.0.1:8006/openapi.json | python3 -c "import sys,json; d=json.load(sys.stdin); print('\n'.join('GET '+p for p,m in sorted(d.get('paths',{}).items()) if 'get' in m and p != '/health'))"
30. grep -rnE '@(app|router).get(' DISCOVERED_FORGE_ROOT --include='*.py'
(Run line 30 only as a fallback if /openapi.json returns 404 or is disabled.)

(b) Exact read commands — pick ONE non-/health behavioural DISCOVERED_GET_ENDPOINT:
31. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
32. curl -sS --max-time 15 -w "\nHTTP_STATUS:%{http_code}\n" "http://127.0.0.1:8006DISCOVERED_GET_ENDPOINT"
33. curl -sS --max-time 15 "http://127.0.0.1:8006DISCOVERED_GET_ENDPOINT" | sha256sum
(If DISCOVERED_GET_ENDPOINT returns 401 or 403, log auth_required_unprobed honestly; never read or echo secrets.)

(c) Pass/fail output shape:
PASS: ITEM-4 PASS | endpoint=GET DISCOVERED_GET_ENDPOINT | status=200 | source=http://127.0.0.1:8006 | sha256=SHA256_HEX | head=HEAD_SHA
FAIL: ITEM-4 FAIL | reason=PORT_8006_NOT_LISTENING_OR_NO_NON_HEALTH_GET_ROUTES_OR_NON_200_OR_AUTH_REQUIRED_OR_TIMEBOX_10M | status=HTTP_CODE | elapsed=MM_SS

(d) Hard stop (10:00): stop at 10:00 elapsed, never accept /health as PASS and never send POST/PUT/DELETE, log ITEM-4 FAIL with reason=timebox_10m_exceeded, and advance to Item 5.

## ITEM 5 — GITLEAKS / SECRETS-SCAN CONFIGURATION + LAST RUN EVIDENCE ON HOST — TIMEBOX 10:00, HARD STOP 10:00

(a) Discovery (do NOT run a fresh Gitleaks scan):
34. find DISCOVERED_REPO_ROOT -maxdepth 4 -type f -iname '*gitleaks*' -o -iname '*secret*scan*' ! -path '*/.git/*' ! -name '.env' | sort
35. grep -rnEi 'gitleaks|secrets-scan|secret_scan' DISCOVERED_REPO_ROOT/.github DISCOVERED_REPO_ROOT/docs --include='*.yml' --include='*.yaml' --include='*.toml' --include='*.md'
36. find /var/log DISCOVERED_REPO_ROOT -maxdepth 4 -type f -iname '*gitleaks*' -o -iname '*secret*report*' -o -iname '*secret*log*' ! -name '.env' | sort
37. git -C DISCOVERED_REPO_ROOT log -n 5 --oneline --grep='gitleaks|secret'

(b) Exact read commands (fill discovered paths from lines 34–36):
38. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
39. sha256sum DISCOVERED_CONFIG_PATH
40. cat DISCOVERED_CONFIG_PATH
41. stat DISCOVERED_EVIDENCE_PATH
42. sha256sum DISCOVERED_EVIDENCE_PATH
43. sed -n 'START_LINE,END_LINEp' DISCOVERED_EVIDENCE_PATH
(If no local last-run evidence file exists on the host, log FAIL with reason=no_host_run_evidence_found and note whether CI workflow evidence lives in GitHub Actions only.)

(c) Pass/fail output shape:
PASS: ITEM-5 PASS | config=DISCOVERED_CONFIG_PATH | config_sha256=SHA256_HEX | evidence=DISCOVERED_EVIDENCE_PATH | evidence_sha256=SHA256_HEX | head=HEAD_SHA
FAIL: ITEM-5 FAIL | reason=NO_CONFIG_FOUND_OR_NO_HOST_RUN_EVIDENCE_FOUND_OR_UNREADABLE_FILE_OR_TIMEBOX_10M | elapsed=MM_SS

(d) Hard stop (10:00): stop at 10:00 elapsed, do not trigger a fresh Gitleaks scan or read .env/credential files, log ITEM-5 FAIL with reason=timebox_10m_exceeded and the last verified path, and advance to Item 6.

## ITEM 6 — MEM-008-R1 SPLIT: DEPLOYED MEMORA WRITE-PATH SPLIT LOGIC + SCHEMA FIELDS (VERBATIM NAMES ONLY) — TIMEBOX 10:00, HARD STOP 10:00

(a) Discovery:
44. find DISCOVERED_MEMORA_ROOT -maxdepth 4 -type f -name '*.py' ! -path '*/__pycache__/*' | sort
45. grep -rnE '@(app|router)\.(post|put)\(' DISCOVERED_MEMORA_ROOT --include='*.py'
46. grep -rnEi 'split|chunk|segment|partition|store|insert|upsert|write' DISCOVERED_MEMORA_ROOT --include='*.py'
47. grep -rnE 'class .*BaseModel|__tablename__|mapped_column|Column\(' DISCOVERED_MEMORA_ROOT --include='*.py'

(b) Exact read commands (fill discovered write-handler and schema paths from lines 44–47):
48. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
49. sha256sum DISCOVERED_WRITE_PATH
50. sed -n 'WRITE_START_LINE,WRITE_END_LINEp' DISCOVERED_WRITE_PATH
51. sha256sum DISCOVERED_SCHEMA_PATH
52. sed -n 'SCHEMA_START_LINE,SCHEMA_END_LINEp' DISCOVERED_SCHEMA_PATH

(c) Pass/fail output shape:
PASS: ITEM-6 PASS | write_path=DISCOVERED_WRITE_PATH | write_sha256=SHA256_HEX | schema_path=DISCOVERED_SCHEMA_PATH | schema_sha256=SHA256_HEX | fields=VERBATIM_FIELD_LIST | head=HEAD_SHA
— PASS requires the verbatim write-path code (function/handler names and split logic exactly as printed by line 50) plus the verbatim schema fields exactly as printed by line 52; no inferred or invented names.
FAIL: ITEM-6 FAIL | reason=WRITE_PATH_NOT_FOUND_OR_NO_SPLIT_LOGIC_IN_DEPLOYED_SOURCE_OR_SCHEMA_NOT_FOUND_OR_TIMEBOX_10M | elapsed=MM_SS

(d) Hard stop (10:00): stop at 10:00 elapsed, do not run pytest, do not edit files, and do not infer or invent function or field names not printed verbatim by lines 50 and 52; log ITEM-6 FAIL with reason=timebox_10m_exceeded and close the sweep.

### Operator run sheet — Items 4–6 (total max 30:00, Oracle Server 1, strictly read-only)

1. Item 4 — Forge (:8006) live behavioural GET surface + 1 probe target — Timebox 10:00 (commands 27–33) — PASS: ITEM-4 PASS | endpoint=GET DISCOVERED_GET_ENDPOINT | status=200 | source=http://127.0.0.1:8006 | sha256=SHA256_HEX | head=HEAD_SHA — FAIL: ITEM-4 FAIL | reason=REASON | status=HTTP_CODE | elapsed=MM_SS
2. Item 5 — Gitleaks / secrets-scan config + last host run evidence — Timebox 10:00 (commands 34–43) — PASS: ITEM-5 PASS | config=DISCOVERED_CONFIG_PATH | config_sha256=SHA256_HEX | evidence=DISCOVERED_EVIDENCE_PATH | evidence_sha256=SHA256_HEX | head=HEAD_SHA — FAIL: ITEM-5 FAIL | reason=REASON | elapsed=MM_SS
3. Item 6 — MEM-008-R1 deployed Memora write-path split + schema fields — Timebox 10:00 (commands 44–52) — PASS: ITEM-6 PASS | write_path=DISCOVERED_WRITE_PATH | write_sha256=SHA256_HEX | schema_path=DISCOVERED_SCHEMA_PATH | schema_sha256=SHA256_HEX | fields=VERBATIM_FIELD_LIST | head=HEAD_SHA — FAIL: ITEM-6 FAIL | reason=REASON | elapsed=MM_SS
At each item's hard stop, log FAIL with the timebox reason and advance (Item 6: close the sweep).

---

## ITEM 7 — 3 TRUNCATED CERTIFY CLAIMS: PROVE UNRECOVERABLE_TRUNCATED_SOURCE CLOSE FROM REPO HISTORY — TIMEBOX 5:00, HARD STOP 5:00

Operator caveats: (1) TRUNCATED_ID_1/2/3 are placeholder tokens, NOT the real claim IDs — the operator must substitute the actual 3 claim identifiers from the certify recovery review before running lines 54–57, 60–61, and must never treat the placeholders as real IDs or invent replacement claim text. (2) DISCOVERED_EARLIEST_COMMIT (line 60) is the oldest commit touching DISCOVERED_BOARD_REL_PATH, taken from the git log output — not invented.

(a) Discovery:
53. find DISCOVERED_BOARD_ROOT -maxdepth 4 -type f -iname '*board*' -o -iname '*cert*' -o -iname '*universal*asks*' ! -path '*/.git/*' | sort
54. grep -rnE 'TRUNCATED_ID_1|TRUNCATED_ID_2|TRUNCATED_ID_3' DISCOVERED_BOARD_ROOT --include='*.yaml' --include='*.yml' --include='*.md'
55. git -C DISCOVERED_BOARD_ROOT log --all --oneline -S "TRUNCATED_ID_1" -- DISCOVERED_BOARD_REL_PATH
56. git -C DISCOVERED_BOARD_ROOT log --all --oneline -S "TRUNCATED_ID_2" -- DISCOVERED_BOARD_REL_PATH
57. git -C DISCOVERED_BOARD_ROOT log --all --oneline -S "TRUNCATED_ID_3" -- DISCOVERED_BOARD_REL_PATH

(b) Exact read commands (confirm truncation across earliest and latest commits without inventing text):
58. git -C DISCOVERED_BOARD_ROOT rev-parse HEAD
59. sha256sum DISCOVERED_BOARD_FILE
60. git -C DISCOVERED_BOARD_ROOT show DISCOVERED_EARLIEST_COMMIT:DISCOVERED_BOARD_REL_PATH | grep -n -C 5 -E 'TRUNCATED_ID_1|TRUNCATED_ID_2|TRUNCATED_ID_3'
61. git -C DISCOVERED_BOARD_ROOT log -p --all -S "TRUNCATED_ID_1" -- DISCOVERED_BOARD_REL_PATH | sha256sum

(c) Pass/fail output shape — PASS means the CLOSE is confirmed, not that the claims were recovered:
PASS: ITEM-7 PASS | verdict=CLOSE_UNRECOVERABLE_TRUNCATED_SOURCE_CONFIRMED | ids=TRUNCATED_ID_1,TRUNCATED_ID_2,TRUNCATED_ID_3 | source=DISCOVERED_BOARD_FILE | sha256=SHA256_HEX | head=HEAD_SHA
FAIL: ITEM-7 FAIL | reason=UNTRUNCATED_SOURCE_FOUND_REOPEN_REQUIRED_OR_BOARD_FILE_MISSING_OR_TIMEBOX_5M | elapsed=MM_SS

(d) Hard stop (5:00): stop at 5:00 elapsed, never invent or reconstruct missing claim text; if all commits show only truncated text log ITEM-7 PASS (CLOSE confirmed), if untruncated text appears log ITEM-7 FAIL (reopen required), otherwise log ITEM-7 FAIL with reason=timebox_5m_exceeded and advance to Item 8.

## ITEM 8 — SENTINEL BASELINES ON ORACLE SERVER 1 (:8008) + ONE NON-/HEALTH BEHAVIOURAL GET PROBE — TIMEBOX 10:00, HARD STOP 10:00

(a) Discovery:
62. ss -tlnp | grep ':8008'
63. ps -ef | grep -i '[s]entinel'
64. find DISCOVERED_SENTINEL_ROOT -maxdepth 4 -type f -name '*.py' -o -name '*.yaml' -o -name '*.yml' -o -name '*.json' ! -path '*/__pycache__/*' ! -name '.env' | sort
65. grep -rnEi 'baseline|threshold|limit|window|score|posture' DISCOVERED_SENTINEL_ROOT --include='*.py' --include='*.yaml' --include='*.yml' --include='*.json'
66. curl -sS --max-time 15 http://127.0.0.1:8008/openapi.json | python3 -c "import sys,json; d=json.load(sys.stdin); print('\n'.join('GET '+p for p,m in sorted(d.get('paths',{}).items()) if 'get' in m and p != '/health'))"
67. grep -rnE '@(app|router).get(' DISCOVERED_SENTINEL_ROOT --include='*.py'
(Run line 67 only as a fallback if /openapi.json returns 404 or is disabled.)

(b) Exact read commands — use one non-/health DISCOVERED_GET_PATH WITHOUT leading slash:
68. git -C DISCOVERED_REPO_ROOT rev-parse HEAD
69. sha256sum DISCOVERED_BASELINE_PATH
70. sed -n 'START_LINE,END_LINEp' DISCOVERED_BASELINE_PATH
71. curl -sS --max-time 15 -w "\nHTTP_STATUS:%{http_code}\n" "http://127.0.0.1:8008/DISCOVERED_GET_PATH"
72. curl -sS --max-time 15 "http://127.0.0.1:8008/DISCOVERED_GET_PATH" | sha256sum
(If DISCOVERED_GET_PATH returns 401 or 403, log auth_required_unprobed honestly; never read or echo secrets.)

(c) Pass/fail output shape:
PASS: ITEM-8 PASS | baseline_source=DISCOVERED_BASELINE_PATH | baseline_sha256=SHA256_HEX | endpoint=GET /DISCOVERED_GET_PATH | status=200 | probe_sha256=SHA256_HEX | head=HEAD_SHA
FAIL: ITEM-8 FAIL | reason=PORT_8008_NOT_LISTENING_OR_BASELINES_NOT_FOUND_OR_NO_NON_HEALTH_GET_OR_NON_200_OR_AUTH_REQUIRED_OR_TIMEBOX_10M | status=HTTP_CODE | elapsed=MM_SS

(d) Hard stop (10:00): stop at 10:00 elapsed, never accept /health as PASS and never invent baseline thresholds, log ITEM-8 FAIL with reason=timebox_10m_exceeded, and advance to Item 9.

## ITEM 9 — FUTURIS DB-006-R1 ON INTELX-SERVER: DATABASE IDENTITY + FORECAST-SCORING TABLE/COLLECTION NAMES (SOURCE-LEVEL ONLY) — TIMEBOX 10:00, HARD STOP 10:00

(a) Discovery (SOURCE-LEVEL ONLY — zero live DB connections, zero queries):
73. ps -ef | grep -i '[f]uturis'
74. find DISCOVERED_FUTURIS_ROOT -maxdepth 4 -type f -name '*.py' -o -name '*.sql' -o -name '*.yaml' -o -name '*.yml' ! -path '*/__pycache__/*' ! -name '.env' | sort
75. grep -rnEi 'DATABASE_URL|create_engine|sqlite|oracle|postgres|mysql|mongo|__tablename__|CREATE TABLE|collection' DISCOVERED_FUTURIS_ROOT --include='*.py' --include='*.sql'
76. grep -rnEi 'score|scoring|brier|ece|calibration|resolved|forecast' DISCOVERED_FUTURIS_ROOT --include='*.py'

(b) Exact read commands (verbatim source names only — never read .env or connect to DB):
77. git -C DISCOVERED_INTELX_ROOT rev-parse HEAD
78. sha256sum DISCOVERED_DB_CONFIG_PATH
79. sed -n 'DB_START_LINE,DB_END_LINEp' DISCOVERED_DB_CONFIG_PATH
80. sha256sum DISCOVERED_SCORING_PATH
81. sed -n 'SCORING_START_LINE,SCORING_END_LINEp' DISCOVERED_SCORING_PATH

(c) Pass/fail output shape:
PASS: ITEM-9 PASS | db_engine_var=VERBATIM_DB_IDENTITY | tables=VERBATIM_TABLE_LIST | db_source=DISCOVERED_DB_CONFIG_PATH | db_sha256=SHA256_HEX | scoring_source=DISCOVERED_SCORING_PATH | scoring_sha256=SHA256_HEX | head=HEAD_SHA
— db_engine_var is the verbatim engine/variable name from source (e.g. the DATABASE_URL variable name / create_engine call), never a credential value.
FAIL: ITEM-9 FAIL | reason=DB_IDENTITY_NOT_FOUND_OR_SCORING_TABLES_NOT_FOUND_OR_TIMEBOX_10M | elapsed=MM_SS

(d) Hard stop (10:00): stop at 10:00 elapsed, never open a live DB connection, never read .env or credential files, and never invent table/collection names; log ITEM-9 FAIL with reason=timebox_10m_exceeded and advance to Item 10.

## ITEM 10 — P17-02-R1 389-ID MANIFEST + REL-172-R1 SHA/CI EVIDENCE (HOST-LOCAL GIT ONLY, NO API CALLS) — TIMEBOX 15:00, HARD STOP 15:00

(a) Discovery (host-local git and files only — zero GitHub API calls):
82. find DISCOVERED_INTELX_ROOT -maxdepth 5 -type f -iname '*manifest*' -o -iname '*p17*' -o -iname '*389*' -o -iname '*rel*172*' -o -iname '*fut*06*' ! -path '*/.git/*' ! -name '.env' | sort
83. grep -rnEi 'P17-02|389|REL-172|FUT-062|FUT-063' DISCOVERED_INTELX_ROOT/docs DISCOVERED_INTELX_ROOT/.github --include='*.md' --include='*.yaml' --include='*.yml' --include='*.json' --include='*.txt' --include='*.csv'
84. git -C DISCOVERED_INTELX_ROOT log --all --oneline --grep='P17-02|389|manifest'
85. git -C DISCOVERED_INTELX_ROOT log --all --oneline --grep='REL-172|FUT-063'
86. git -C DISCOVERED_INTELX_ROOT log --all --oneline -S "TASK-REL-172"

(b) Exact read commands (fill discovered manifest path, commit SHA, and evidence path):
87. git -C DISCOVERED_INTELX_ROOT rev-parse HEAD
88. sha256sum DISCOVERED_MANIFEST_PATH
89. wc -l DISCOVERED_MANIFEST_PATH
90. head -n 5 DISCOVERED_MANIFEST_PATH
91. tail -n 5 DISCOVERED_MANIFEST_PATH
92. git -C DISCOVERED_INTELX_ROOT show --stat DISCOVERED_REL172_SHA
93. grep -rnEi 'actions/runs|ci_run|workflow|REL-172' DISCOVERED_EVIDENCE_PATH

(c) Pass/fail output shape:
PASS: ITEM-10 PASS | manifest=DISCOVERED_MANIFEST_PATH | manifest_lines=LINE_COUNT | manifest_sha256=SHA256_HEX | rel172_sha=DISCOVERED_REL172_SHA | ci_evidence=DISCOVERED_EVIDENCE_PATH | ci_ref=VERBATIM_CI_REF | head=HEAD_SHA
— manifest_lines is the wc -l count from line 89; it must equal 389 for the manifest claim (otherwise the FAIL reason MANIFEST_389_NOT_FOUND applies). Never reconstruct IDs.
FAIL: ITEM-10 FAIL | reason=MANIFEST_389_NOT_FOUND_OR_REL172_SHA_NOT_IN_LOCAL_GIT_OR_NO_LOCAL_CI_REF_FOUND_OR_TIMEBOX_15M | elapsed=MM_SS

(d) Hard stop (15:00): stop at 15:00 elapsed, make zero external API calls, do not invent missing IDs, SHAs, or CI run IDs, log ITEM-10 FAIL with reason=timebox_15m_exceeded (noting if the CI run ID exists only on remote GitHub Actions), and close the sweep.

### Operator run sheet — Items 7–10 (total max timebox 40:00, strictly read-only)

1. Item 7 — 3 truncated certify claims (prove CLOSE from git history, Oracle Server 1) — Timebox 5:00 (commands 53–61) — PASS: ITEM-7 PASS | verdict=CLOSE_UNRECOVERABLE_TRUNCATED_SOURCE_CONFIRMED | ids=TRUNCATED_ID_1,TRUNCATED_ID_2,TRUNCATED_ID_3 | source=DISCOVERED_BOARD_FILE | sha256=SHA256_HEX | head=HEAD_SHA — FAIL: ITEM-7 FAIL | reason=REASON | elapsed=MM_SS
2. Item 8 — Sentinel baselines + non-/health GET probe (Oracle Server 1 :8008) — Timebox 10:00 (commands 62–72) — PASS: ITEM-8 PASS | baseline_source=DISCOVERED_BASELINE_PATH | baseline_sha256=SHA256_HEX | endpoint=GET /DISCOVERED_GET_PATH | status=200 | probe_sha256=SHA256_HEX | head=HEAD_SHA — FAIL: ITEM-8 FAIL | reason=REASON | status=HTTP_CODE | elapsed=MM_SS
3. Item 9 — Futuris DB-006-R1 DB identity + scoring tables (source-only, IntelX-Server) — Timebox 10:00 (commands 73–81) — PASS: ITEM-9 PASS | db_engine_var=VERBATIM_DB_IDENTITY | tables=VERBATIM_TABLE_LIST | db_source=DISCOVERED_DB_CONFIG_PATH | db_sha256=SHA256_HEX | scoring_source=DISCOVERED_SCORING_PATH | scoring_sha256=SHA256_HEX | head=HEAD_SHA — FAIL: ITEM-9 FAIL | reason=REASON | elapsed=MM_SS
4. Item 10 — P17-02-R1 389-ID manifest + REL-172-R1 SHA/CI evidence (host-local git only, IntelX-Server) — Timebox 15:00 (commands 82–93) — PASS: ITEM-10 PASS | manifest=DISCOVERED_MANIFEST_PATH | manifest_lines=LINE_COUNT | manifest_sha256=SHA256_HEX | rel172_sha=DISCOVERED_REL172_SHA | ci_evidence=DISCOVERED_EVIDENCE_PATH | ci_ref=VERBATIM_CI_REF | head=HEAD_SHA — FAIL: ITEM-10 FAIL | reason=REASON | elapsed=MM_SS
At each item's hard stop, log FAIL with the timebox reason and advance (Item 10: close the sweep).

---

Full sheet totals: Items 1–3 (commands 1–26, 40:00), Items 4–6 (commands 27–52, 30:00), Items 7–10 (commands 53–93, 40:00) — 93 commands total, 110:00 max across the whole sweep.
