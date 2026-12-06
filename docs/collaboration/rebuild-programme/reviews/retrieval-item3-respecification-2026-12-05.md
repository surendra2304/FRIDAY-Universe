# Retrieval Item 3 — Re-specification (2026-12-05)

Coordinator header (filed 2026-12-05 ~07:06 IST from the Gemini 4 browser handoff body):
- Source: Gemini 4, Set 4 classification / certify recovery conversation
  (gemini.google.com/app/e2bf1ef8209d0b16). Delivered as the task's final output
  07:01–07:04 IST (run 07:01–07:04 IST, 2m harness-measured). Filed verbatim below.
- Decision (from the certification gate, not re-litigated): Item 3 is CERTIFIED under the
  router-path-only PASS shape. The live OpenAPI confirmation is recorded as NOT OBTAINED
  and is not used as PASS evidence.
- Coordinator verification (first-hand, against the filed re-run result
  hidden_files/coordinator-continuity-20261205-0522/RETRIEVAL_ITEM3_RERUN_RESULT.md,
  sha a6cf7278, and the filed gate reviews/retrieval-certification-gate-2026-12-05.md,
  sha ebe3b140): C25 190 test files + 190 sha256s, C26 155 decorator lines (62 GET / 90 POST /
  2 DELETE / 1 PUT) across 32 files, C24 32 router-file sha256s, HEAD d0c08f2d..., PID 2820608,
  /openapi.json 0 bytes at 60s (third attempt), /health 0 bytes at 15s status 000, last known
  good /health 200 at 00:26:52 IST — all match. The 155-count caveat (code-pattern count,
  includes comment lines and test fixtures, NOT a live route count) is carried. No value in
  the re-specification is invented; V1–V6 are commands to run, not results.
- Next: verify commands V1–V5 ride the next retrieval sweep (code-side, no live leg);
  V6 optional only after an owner-approved restart. The hung-service finding and the
  owner's restart decision stay open and separate.

RETRIEVAL ITEM 3 (RE-SPECIFIED) — Forge:8006 endpoints + test paths from repo/OpenAPI

DECISION (from the certification gate, not re-litigated): Item 3 is CERTIFIED under the router-path-only PASS shape. The live OpenAPI confirmation is recorded as NOT OBTAINED and is not used as PASS evidence. Item 3 is not closed as failed and is not re-specified to require a live response — the service is hung and the restart decision belongs to the owner.

1. WHY RE-SPECIFIED
Item 3 as specified (commands 17–26): Forge:8006 endpoints + test paths from repo/OpenAPI, Oracle Server 1.
Original run verdict: FAIL, NO_OPENAPI_RESPONSE_AND_TEST_HASHES_UNOBTAINED_AT_TIMEBOX.
Re-run verdict: ITEM-3 RE-RUN FAIL | reason=NO_OPENAPI_RESPONSE_AT_60S_AND_HEALTH_UNRESPONSIVE | elapsed ~08:00 inside the 15:00 timebox (2026-12-05 ~05:29–05:37 IST).
Filed sources: hidden_files/coordinator-continuity-20261205-0522/RETRIEVAL_ITEM3_RERUN_RESULT.md (sha a6cf7278) and reviews/retrieval-certification-gate-2026-12-05.md (sha ebe3b140).
Service state at the re-run: Forge :8006 UP, same PID 2820608, port LISTEN (0.0.0.0:8006, python), cmdline "/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8006 --workers 1", cwd /opt/friday_universe/Forge; HEAD d0c08f2d373110c25d51a217651ae5a8559ff6ae (matches Items 1, 2 and 5). /openapi.json 0 bytes at 60s (third attempt: 15s, 10s, 60s, all 0 bytes; curl 28); /health 0 bytes at 15s, HTTP status 000. Last known good: /health 200 at 00:26:52 IST per WATCH619. The worker stopped answering HTTP somewhere between 00:26 IST and ~04:39 IST. No restart attempted — production restarts are the owner's call.
Gate wording: "The recovery targets — the endpoint list and the test paths — were recovered completely from the repo with hashes (C25, C26), and the original pass criterion already allowed the route list from the router path. The live OpenAPI response is unavailable because the service is hung, which is a service-health finding, not a failure of the recovery."
The recovery targets were therefore recovered; only the live confirmation is missing, and it is missing because the service is hung. The PASS shape is re-specified to router-path-only. The as-specified FAILs are preserved as history (section 8); they are not deleted or rewritten.

2. PURPOSE (UNCHANGED)
Recover Forge:8006's endpoint list and test paths, with hashes, at the deployed head.

3. EVIDENCE ALREADY RECOVERED AND PRESERVED (DO NOT RE-COLLECT AS NEW)
C25 — 190 test files with all 190 per-file sha256s (path set IDENTICAL to stage C's C21 list).
C26 — 155 route-decorator lines across 32 files (62 GET, 90 POST, 2 DELETE, 1 PUT); count matches stage C's C20 exactly.
C24 re-check — all 32 router-file sha256s; set IDENTICAL to stage C.
HEAD — d0c08f2d373110c25d51a217651ae5a8559ff6ae.
The next sweep re-confirms these hashes (section 5); it does not re-derive the lists as new evidence.
CAVEAT (carried honestly in every record of this item): the 155 decorator count is a code-pattern count by the sheet's own method — it includes comment lines (e.g. documentation_generator.py:116 mentions @router.get in a comment) and test-file fixtures (e.g. test_golden_fastapi_service.py's @app.get("/health")). It is NOT a live route count — no live route list exists because the service answers nothing.

4. EXACT EVIDENCE FIELDS REQUIRED (RE-SPECIFIED)
head — d0c08f2d373110c25d51a217651ae5a8559ff6ae.
test_file_count — 190.
test_files_match — IDENTICAL to the filed C25 list (all 190 per-file sha256s match; path set IDENTICAL to stage C's C21 list).
route_decorator_count — 155.
decorator_breakdown — 62 GET / 90 POST / 2 DELETE / 1 PUT.
router_file_count — 32.
router_hashes_match — IDENTICAL to the filed C24 values (all 32 router-file sha256s match; set IDENTICAL to stage C).
decorator_basis — CODE_PATTERN_NOT_LIVE (the caveat in section 3).
openapi — NOT OBTAINED.
openapi_sha256 — none. No hash is filed for the OpenAPI response. The empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 is NOT an openapi hash and is never filed as openapi_sha256.
service_state — Forge :8006 UP, PID 2820608, port LISTEN, HTTP-UNRESPONSIVE; recorded alongside the PASS line as the separate open service-health finding (section 8).
No field may be guessed or taken from a different head, a different file set, or a live response that was not obtained.

5. EXACT VERIFY COMMANDS (NEXT RETRIEVAL SWEEP)
Host: Oracle Server 1. Read-only: git rev-parse, find, grep, sha256sum, and one GET only; no POST/PUT/DELETE; no credentials; no restart; no writes to the service. V2–V4 are code-side (repo) and do not require the service to answer HTTP.
V1 — Confirm deployed HEAD: git -C /opt/friday_universe rev-parse HEAD — expect d0c08f2d373110c25d51a217651ae5a8559ff6ae.
V2 — Re-confirm C25: re-run the filed command-sheet test-file discovery (commands 17–26) for the Forge test paths under /opt/friday_universe, compute per-file sha256 for every file found, and compare the resulting list to the filed C25 list in RETRIEVAL_ITEM3_RERUN_RESULT.md (sha a6cf7278). Record test_files_match=IDENTICAL or list every mismatch.
V3 — Re-confirm C26: re-run the filed command-sheet route-decorator count (commands 17–26) across the 32 router files and compare the count and breakdown (155 lines; 62 GET, 90 POST, 2 DELETE, 1 PUT) to the filed C26 values. Record decorator_match=IDENTICAL or list every difference.
V4 — Re-confirm C24: re-run the filed router-file sha256sum (commands 17–26) for all 32 router files and compare to the filed C24 values. Record router_hashes_match=IDENTICAL or list every mismatch.
V5 — Record the evidence line (section 6 if all acceptance criteria hold, section 7 otherwise). Stop at the 10:00 timebox; any field not obtained is recorded as NOT OBTAINED, never guessed.
V6 — OPTIONAL, only after an owner-approved restart: one confirmation fetch: curl -s --max-time 60 -o /tmp/item3_openapi.json -w "OPENAPI-CONFIRM | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8006/openapi.json; if bytes > 0, sha256sum /tmp/item3_openapi.json and record openapi_sha256=<hex> as LIVE CONFIRMATION, recorded separately. If 0 bytes, record openapi=NOT OBTAINED. V6 is never a re-spec PASS condition. If no owner-approved restart has happened, V6 is NOT RUN and openapi stays NOT OBTAINED.

6. ACCEPTANCE CRITERIA (ITEM-3-R PASS)
All of the following must hold. Record: ITEM-3-R PASS | tests=190 | test_hashes=190/190 | decorators=155 | decorator_breakdown=62 GET / 90 POST / 2 DELETE / 1 PUT | router_files=32 | router_hashes=32/32 | head=d0c08f2d373110c25d51a217651ae5a8559ff6ae | openapi=NOT_OBTAINED | decorator_basis=CODE_PATTERN_NOT_LIVE.
(a) HEAD confirmed as d0c08f2d373110c25d51a217651ae5a8559ff6ae.
(b) C25 re-confirmed: 190 test files, 190/190 per-file sha256s match the filed C25 list, path set IDENTICAL to stage C's C21 list.
(c) C26 re-confirmed: 155 route-decorator lines across 32 files, breakdown 62 GET / 90 POST / 2 DELETE / 1 PUT, count matches stage C's C20 exactly.
(d) C24 re-confirmed: 32/32 router-file sha256s match the filed C24 values, set IDENTICAL to stage C.
(e) openapi recorded as NOT OBTAINED; no openapi_sha256 filed.
(f) The caveat is carried: the 155 count is a code-pattern count, not a live route count.

7. WHAT STILL COUNTS AS FAIL
Record: ITEM-3-R FAIL | reason=<exact reason token> | head=d0c08f2d373110c25d51a217651ae5a8559ff6ae. FAIL if any of these holds: HEAD mismatch (rev-parse HEAD is not d0c08f2d373110c25d51a217651ae5a8559ff6ae); C25 mismatch (test file count is not 190, any per-file sha256 differs from the filed C25 list, or the path set is not IDENTICAL to stage C's C21 list); C26 mismatch (decorator count is not 155, the breakdown differs, or the 32-file set differs); C24 mismatch (any router-file sha256 differs from the filed C24 values); any required field missing at the timebox; the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 is filed as openapi_sha256 (reason EVIDENCE_VIOLATION); /health is cited as PASS evidence (reason EVIDENCE_VIOLATION). The live OpenAPI response is NOT a FAIL condition under this re-specification — it is NOT OBTAINED. A hung service at verify time is the service-health finding, not an Item 3 FAIL, because V2–V4 are code-side.

8. RULES
Never file the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 as openapi_sha256. It is the hash of empty input, not an OpenAPI hash; a 0-byte fetch files nothing.
/health is never PASS evidence. /health 0 bytes at 15s, HTTP status 000, is evidence of unresponsiveness, not health. The last known good /health 200 at 00:26:52 IST per WATCH619 is historical, not current PASS evidence.
The hung-service finding and the owner's restart decision stay open and separate from this item. Forge :8006 is UP (same PID 2820608), port LISTEN, but HTTP-unresponsive — hung, not slow. The worker stopped answering HTTP somewhere between 00:26 IST and ~04:39 IST. No restart is attempted by the sweep; production restarts are the owner's call.
No credentials at any step.
No live /openapi.json fetch is a PASS requirement. One optional confirmation fetch (V6) only after an owner-approved restart, recorded separately as live confirmation, never as a re-spec PASS condition.
Timebox 10:00, hard stop.
The as-specified FAILs remain on file: original FAIL (NO_OPENAPI_RESPONSE_AND_TEST_HASHES_UNOBTAINED_AT_TIMEBOX) and re-run FAIL (ITEM-3 RE-RUN FAIL | reason=NO_OPENAPI_RESPONSE_AT_60S_AND_HEALTH_UNRESPONSIVE). They are not deleted or rewritten. The re-specification supersedes the item's PASS shape, not its history.
The C26 caveat (code-pattern count, not a live route count) is carried in every record of this item.
Item 4 context (not this job): Item 4 is BLOCKED on the Forge hang; command-29 needs /openapi.json; command-30 code fallback works — 37 non-health GET paths exist in app code (e.g. /api/v1/forge/code/project_health, /projects). Item 4 runs only once Forge:8006 answers HTTP.
