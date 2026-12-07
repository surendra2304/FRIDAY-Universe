# Retrieval Item 4 — Re-specification (2026-12-05)

Coordinator header (filed 2026-12-05 ~07:11 IST from the Gemini 4 browser handoff body):
- Source: Gemini 4, Set 4 classification / certify recovery conversation
  (gemini.google.com/app/e2bf1ef8209d0b16). Delivered as the task's final output
  07:07–07:10 IST (run 07:07–07:10 IST, 2m harness-measured). Filed verbatim below.
- Decision: Item 4 is re-specified into two phases — Phase 1 code-side (runnable now,
  without the service answering) and Phase 2 live leg (only after an owner-approved
  restart). Item 4 is NOT certified now: ITEM-4-R PASS requires both phases to hold.
- Coordinator verification (first-hand, against the filed result
  hidden_files/coordinator-continuity-20261205-0557/RETRIEVAL_ITEM4_RESULT.md):
  FAIL NON_200_WORKER_HUNG status 000, elapsed ~09:30, executed ~06:03–06:13 IST;
  stage C2 52 decorator lines app/-only, 40 literal non-health paths, 5 multi-line
  decorators at routes.py :105/:129/:331/:495/:567, 7 non-route lines, live /health
  decorators at routes.py:75 and catalog.py:969, 26 parameterless candidate targets,
  HEAD d0c08f2d..., PID 2820608 — all match. The "37 non-health GET paths" figure is
  NOT confirmed (62 vs 52 scope difference) — the gate's wording is superseded, and
  the re-specification carries that correction. No value in the re-specification is
  invented; P1/P2 commands are commands to run, not results.
- Next: Phase 1 rides the next retrieval sweep (code-side, no live leg); Phase 2 only
  after an owner-approved restart. The hung-service finding and the owner's restart
  decision stay open and separate.

RETRIEVAL ITEM 4 (RE-SPECIFIED) — Forge :8006 live behavioural GET surface + ONE real probe target

DECISION: Item 4 is re-specified into two phases — Phase 1 code-side (runnable now, without the service answering) and Phase 2 live leg (only after an owner-approved restart). Item 4 is NOT certified now: ITEM-4-R PASS requires both phases to hold. The live leg can ONLY pass after the Forge worker answers HTTP again.

1. WHY RE-SPECIFIED
Item 4 as specified (commands 27–33): Forge :8006 live behavioural GET surface + ONE real probe target, Oracle Server 1. Executed 2026-12-05 ~06:03–06:13 IST, bridge run_shell server 1, read-only. Verdict: ITEM-4 FAIL | reason=NON_200_WORKER_HUNG | status=000 | elapsed ~09:30 inside the 10:00 timebox. Fourth independent confirmation of the hang (Item 3: /openapi.json 15s + 10s; Item 3 re-run: /openapi.json 60s + /health 15s; this run: /openapi.json 15s + live probe GET /projects 15s — all 0 bytes).
Stage B (cmd 29): GET /openapi.json --max-time 15 → curl (28), 0 bytes in 15,000 ms. Route list NOT obtainable from the live service.
Stage C (cmd 30, FIRST attempt): whole-/opt/friday_universe/Forge grep — UNUSABLE. The tree contains workspaces/ (full project copies of Sentinel/IntelX/VyralX); the decorator grep + file-list scan ran 300s and was killed. Lesson carried: never grep the whole Forge tree again; scope is app/ only.
Stage C2 (cmd 30, corrected scope — app/ only, __pycache__ excluded, 15.3s): 52 @(app|router).get( decorator lines. Parsed inventory (full list in item4_stageC2_raw.json): 40 literal non-health paths; 5 multi-line decorators in app/api/routes.py (:105, :129, :331, :495, :567) — path sits on the next line, NOT obtained this run (timebox hard stop); 7 lines are NOT live routes: 2 template strings (app/marketplace/registry.py:168, app/agents/language_builders.py:125) + 4 code-generation templates (app/agents/synthesis.py:1010/1015/1045/1058, /{plural} patterns) + 1 catalog template set (app/templates/catalog.py:978/992, /items — template catalog, mount unconfirmed). Live /health decorators: app/api/routes.py:75, app/templates/catalog.py:969.
Stage D (cmds 32, 33 — ONE endpoint, GET /projects, --max-time 15): curl (28), 0 bytes in 15,001 ms, HTTP_STATUS:000, TIME_TOTAL:15.100537. Second curl (hash) also timed out; its e3b0c44298fc… output is the sha256 of EMPTY input, NOT a response hash — recorded as such, never as a response hash. No retry in the same sweep (runbook rule).
The item as specified could not pass: the live leg requires a service that answers HTTP, and the service is hung; the code-side inventory was recovered but left 3 owed items (multi-line paths, mount check, count reconciliation). The re-specification therefore splits the item into Phase 1 (code-side, runnable now) and Phase 2 (live leg, only after an owner-approved restart). Filed result: hidden_files/coordinator-continuity-20261205-0557/RETRIEVAL_ITEM4_RESULT.md.
HONEST SCOPE NOTE (this supersedes the gate's "37 non-health GET paths" wording — the gate said 37 paths are identified, but the Item 4 result proves that figure is NOT confirmed): Item 3 counted 62 GET decorators whole-root-minus-workspaces (32 files); this run counted 52 decorator lines in app/ only. Different scopes; do NOT quote 37 as verified until the multi-line paths + mount check + top-level files are reconciled. Per-file sha256s for the C2 inventory were NOT re-taken this run (timebox hard stop); the deployed HEAD is identical to Item 3's run (d0c08f2d…), whose stage C raw holds 33 sha256 entries covering app/api/routes.py, app/api/code_intelligence.py, app/services/*, and app/main.py at this HEAD — cited as the file-hash evidence, not re-probed here.

2. PURPOSE (UNCHANGED)
Recover Forge :8006's live behavioural GET surface from code, name ONE real probe target, and prove it live with a 200 behavioural response (not /health) at the deployed head.

3. EVIDENCE ALREADY RECOVERED AND PRESERVED (DO NOT RE-COLLECT AS NEW)
Stage C2 inventory: 52 @(app|router).get( decorator lines in app/ only (__pycache__ excluded), 15.3s; full list in item4_stageC2_raw.json.
40 literal non-health paths (full list in item4_stageC2_raw.json), including /projects, /api/v1/forge/code/project_health, /api/v1/forge/repair/report, /api/v1/forge/collab/report, /api/v1/forge/dev-env/report, /api/v1/forge/quantum/report, /api/v1/forge/code-review/report, /api/v1/forge/deployment/report, /api/v1/forge/testing/report, /health-report, and the /forge/* report/component paths.
5 multi-line decorators, paths NOT obtained: app/api/routes.py :105, :129, :331, :495, :567.
7 lines NOT live routes: 2 template strings (app/marketplace/registry.py:168, app/agents/language_builders.py:125); 4 code-generation templates (app/agents/synthesis.py:1010/1015/1045/1058, /{plural} patterns); 1 catalog template set (app/templates/catalog.py:978/992, /items — template catalog, mount unconfirmed).
Live /health decorators: app/api/routes.py:75, app/templates/catalog.py:969.
26 parameterless non-health live-candidate probe targets for the re-run after restart: /projects, /api/v1/forge/code/project_health, /api/v1/forge/repair/report, /api/v1/forge/collab/report, /api/v1/forge/dev-env/report, /api/v1/forge/quantum/report, /api/v1/forge/code-review/report, /api/v1/forge/deployment/report, /api/v1/forge/testing/report, /forge/security/vulnerabilities, /forge/security/report, /forge/pipeline, /forge/pipeline/report, /forge/complexity/report, /forge/tests/report, /forge/architecture/components, /forge/architecture/report, /forge/analysis/report, /forge/merge/conflicts, /forge/merge/report, /forge/dependencies/report, /forge/coverage/recommendations, /forge/coverage/report, /forge/refactor/report, /forge/profiling/report, /health-report.
Service state: :8006 LISTEN, PID 2820608, cmdline "/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8006 --workers 1", cwd /opt/friday_universe/Forge, up 04:44:19 at probe time. Deployed HEAD d0c08f2d373110c25d51a217651ae5a8559ff6ae (matches Items 1, 2, 3, 3-re-run, 5).
File-hash evidence: per-file sha256s for the C2 inventory were NOT re-taken this run; Item 3's stage C raw holds 33 sha256 entries covering app/api/routes.py, app/api/code_intelligence.py, app/services/*, and app/main.py at HEAD d0c08f2d… — cited as the file-hash evidence, not re-probed here.
The next sweep re-confirms and completes this inventory (Phase 1) and runs the live leg (Phase 2); it does not re-derive the C2 inventory as new evidence.

4. EXACT EVIDENCE FIELDS REQUIRED (RE-SPECIFIED)
Phase 1 (code-side):
head — d0c08f2d373110c25d51a217651ae5a8559ff6ae.
multiline_paths — the 5 paths from app/api/routes.py :105, :129, :331, :495, :567 (the line after each decorator), each recorded with its decorator line number. Required: 5/5.
mount_check — the include_router lines in app/main.py: which routers app/main.py actually includes. This decides which of the 40 literal paths the live service serves.
reconciliation — the reconciled counts: Item 3's 62 GET decorators (whole-root-minus-workspaces, 32 files) vs this run's 52 decorator lines (app/ only), with the scope of each count stated; the reconciled live-route count and the reconciled non-health GET path count; and the verdict on the "37" figure — CONFIRMED with its derivation, or UNVERIFIED (struck).
per_file_sha256s — per-file sha256s for the C2 inventory files, re-taken in Phase 1, compared to the 33 entries in Item 3's stage C raw at this HEAD (app/api/routes.py, app/api/code_intelligence.py, app/services/*, app/main.py, and every other file in the C2 inventory).
literal_paths — the 40 literal non-health paths, confirmed against the C2 inventory (full list in item4_stageC2_raw.json).
non_route_lines — the 7 non-route lines confirmed as not live routes (2 template strings, 4 code-generation templates, 1 catalog template set).
Phase 2 (live leg):
probe_target — the endpoint probed: /projects, or /api/v1/forge/code/project_health if /projects 404s.
probe_http_status — the HTTP status of the single GET (200 required for PASS).
probe_bytes — response byte count.
probe_response_sha256 — sha256 of the response body. Never the empty-input hash.
probe_first200 — first 200 bytes of the response.
service_state — :8006 LISTEN, PID, HEAD at probe time.
openapi — NOT OBTAINED. The live route list is not obtainable from the service (Stage B, cmd 29). It is recorded as such; it is not a PASS condition for the re-specified item.
No field may be guessed, taken from a different head, or taken from a probe that was not run.

5. EXACT COMMANDS FOR THE NEXT SWEEP (SPLIT INTO TWO PHASES)
Host: Oracle Server 1. Read-only: sed, grep, find, sha256sum, and GET only; no POST/PUT/DELETE; no credentials; no restart; no writes to the service. Scope for every code command is app/ only under /opt/friday_universe/Forge, __pycache__ excluded — never the whole Forge tree (the whole-tree grep is unusable: workspaces/ holds full project copies; the first attempt ran 300s and was killed).
PHASE 1 — CODE-SIDE (runnable WITHOUT the service answering):
P1-1 — Confirm deployed HEAD: git -C /opt/friday_universe rev-parse HEAD — expect d0c08f2d373110c25d51a217651ae5a8559ff6ae.
P1-2 — The 5 multi-line paths: for each decorator line in app/api/routes.py (105, 129, 331, 495, 567), read the decorator line and the line after it (the path sits on the next line): for line in 105 129 331 495 567; do echo "decorator ${line}: $(sed -n "${line}p" /opt/friday_universe/Forge/app/api/routes.py)"; echo "path $((line+1)): $(sed -n "$((line+1))p" /opt/friday_universe/Forge/app/api/routes.py)"; done — record all 5 paths with their decorator line numbers. Required: 5/5.
P1-3 — Mount check: grep -n "include_router" /opt/friday_universe/Forge/app/main.py — record every include_router line: which routers app/main.py actually includes. This decides which of the 40 literal paths the live service serves.
P1-4 — Reconciliation (three parts):
P1-4a — Re-run the C2 decorator count, app/ only, __pycache__ excluded: grep -rn --include='*.py' --exclude-dir=__pycache__ -E '@(app|router)\.get\(' /opt/friday_universe/Forge/app/ | wc -l — expect 52. Record the count and the full line list.
P1-4b — Top-level files: grep -rn --include='*.py' -E '@(app|router)\.get\(' /opt/friday_universe/Forge/*.py — top-level .py files only, no recursion into workspaces/ or any subdirectory. Record any decorator lines found there; these are the top-level files Item 3's whole-root-minus-workspaces count covered that the app/-only count does not.
P1-4c — Record the reconciliation table: Item 3's 62 GET decorators (whole-root-minus-workspaces, 32 files) vs this run's 52 decorator lines (app/ only), accounting for the difference by scope (whole-root-minus-workspaces vs app/ only), the 5 multi-line paths (obtained in P1-2), the 7 non-route lines (confirmed in P1-5), and the top-level files (P1-4b). Record the reconciled live-route count and the reconciled non-health GET path count, each with its scope stated. Verdict on the "37" figure: CONFIRMED with its derivation, or UNVERIFIED (struck) if it cannot be derived.
P1-5 — Confirm the 7 non-route lines are not live routes: sed -n '168p' /opt/friday_universe/Forge/app/marketplace/registry.py; sed -n '125p' /opt/friday_universe/Forge/app/agents/language_builders.py; sed -n '1010p;1015p;1045p;1058p' /opt/friday_universe/Forge/app/agents/synthesis.py; sed -n '978p;992p' /opt/friday_universe/Forge/app/templates/catalog.py — record that each is a template string, a code-generation template (/{plural} patterns), or a template-catalog entry (/items, mount unconfirmed), not a live route.
P1-6 — Per-file sha256s for the C2 inventory: sha256sum every file named in the C2 inventory (full list in item4_stageC2_raw.json), including app/api/routes.py, app/api/code_intelligence.py, app/services/*, and app/main.py; compare the output to the 33 sha256 entries in Item 3's stage C raw at HEAD d0c08f2d…. Record per-file match or list every mismatch.
P1-7 — Record the Phase 1 evidence line (section 6).
PHASE 2 — LIVE LEG (ONLY after an owner-approved restart):
P2-1 — ONE GET to /projects, --max-time 15: curl -s --max-time 15 -o /tmp/item4_projects.body -w "PROBE | /projects | http=%{http_code} bytes=%{size_download} time=%{time_total}\n" http://127.0.0.1:8006/projects; sha256sum /tmp/item4_projects.body; head -c 200 /tmp/item4_projects.body; echo — record status, bytes, response sha256, first 200 bytes. Response bodies are captured to /tmp scratch files for hashing only; no service state is written.
P2-2 — ONLY if /projects returns 404: ONE GET to /api/v1/forge/code/project_health, same form, --max-time 15: curl -s --max-time 15 -o /tmp/item4_health.body -w "PROBE | /api/v1/forge/code/project_health | http=%{http_code} bytes=%{size_download} time=%{time_total}\n" http://127.0.0.1:8006/api/v1/forge/code/project_health; sha256sum /tmp/item4_health.body; head -c 200 /tmp/item4_health.body; echo — record status, bytes, response sha256, first 200 bytes. If /projects returns any other status (including 000/timeout), do NOT probe the fallback in the same sweep — record the result and stop.
P2-3 — Record the Phase 2 evidence line (section 6 or 7). No retry in the same sweep: one probe attempt per endpoint per sweep.
If no owner-approved restart has happened, Phase 2 is NOT RUN and the item is recorded as ITEM-4-R PHASE-1-ONLY (live leg NOT RUN) — not PASS, not FAIL. Phase 1 and Phase 2 share the 10:00 timebox for the re-specified Item 4 in the next retrieval sweep, hard stop; any field not obtained is recorded as NOT OBTAINED, never guessed.

6. ACCEPTANCE CRITERIA (ITEM-4-R PASS — BOTH PHASES MUST HOLD)
Record: ITEM-4-R PASS | head=d0c08f2d373110c25d51a217651ae5a8559ff6ae | multiline_paths=5/5 | mount_check=<routers included> | reconciled_nonhealth_get=<n> | literal_paths=40 | per_file_hashes=<n>/<n> | probe=<path> | probe_http=200 | probe_bytes=<n> | probe_sha256=<hex> | openapi=NOT_OBTAINED.
(a) HEAD confirmed as d0c08f2d373110c25d51a217651ae5a8559ff6ae.
(b) Phase 1: all 5 multi-line paths obtained (5/5) with decorator line numbers; mount check recorded (include_router lines from app/main.py); reconciliation landed (62 vs 52 vs "37" reconciled with scopes stated; the "37" figure either confirmed with its derivation or struck as UNVERIFIED); per-file sha256s re-taken and matching Item 3's stage C raw (33 entries) at this HEAD; the 40 literal non-health paths confirmed against the C2 inventory; the 7 non-route lines confirmed as not live routes.
(c) Phase 2: the single GET to /projects (or the fallback /api/v1/forge/code/project_health if /projects 404s) returned HTTP 200 with a non-empty behavioural payload; status, bytes, response sha256, and first 200 bytes recorded. The payload must be a behavioural response (Forge data), not a liveness response.
(d) openapi recorded as NOT OBTAINED; no openapi hash filed.
Phase 1 alone is not a PASS. If the owner-approved restart has not happened, the item is recorded as ITEM-4-R PHASE-1-ONLY (live leg NOT RUN) — not PASS, not FAIL.

7. WHAT STILL COUNTS AS FAIL
Record: ITEM-4-R FAIL | reason=<exact reason token> | head=d0c08f2d373110c25d51a217651ae5a8559ff6ae | phase=<1|2>. FAIL if any of these holds: HEAD mismatch; any of the 5 multi-line paths not obtained; mount check missing; reconciliation not landed (62 vs 52 vs "37" unresolved, or "37" quoted as verified without a derivation); any per-file sha256 mismatch vs Item 3's stage C raw; the 40 literal paths not confirmed; the live leg returns non-200 (including 000/timeout — reason NON_200_WORKER_HUNG if the worker is hung, or the status as returned); the live leg returns 200 but an empty or liveness-only payload; the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 is filed as a response hash (reason EVIDENCE_VIOLATION); /health is used as the probe target or as PASS evidence (reason EVIDENCE_VIOLATION); a retry is performed in the same sweep after a failed probe (the first result stands; the retry is recorded as a violation, not as evidence). The live /openapi.json route list is NOT a FAIL condition under this re-specification — it is NOT OBTAINED.

8. RULES
Never file the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 as a response hash. It is the sha256 of empty input. A 0-byte/timeout probe files no response hash.
/health is never PASS evidence and never a probe target. Live /health decorators exist at app/api/routes.py:75 and app/templates/catalog.py:969, but /health is never the probe target and never PASS evidence.
No credentials at any step.
No restart by the sweep. Restart is a production restart — the owner's call, not this run's. No restart attempted. The live leg can ONLY pass after the Forge worker answers HTTP again, which requires an owner-approved restart.
No retry in the same sweep. One probe attempt per endpoint per sweep; if /projects 404s, the single fallback is /api/v1/forge/code/project_health; any other non-200 ends the live leg for that sweep.
Scope: app/ only, never the whole Forge tree. The whole-tree grep is unusable (workspaces/ holds full project copies of Sentinel/IntelX/VyralX; the first attempt ran 300s and was killed). __pycache__ excluded.
Timebox 10:00, hard stop, for the re-specified Item 4 in the next retrieval sweep, covering both phases.
The as-specified FAIL (ITEM-4 FAIL | reason=NON_200_WORKER_HUNG | status=000) and the BS-RET-ITEM4 entry remain on file. They are not deleted or rewritten. The re-specification supersedes the item's shape, not its history.
The "37" figure stays UNVERIFIED until the reconciliation in Phase 1 lands — no record may quote it as verified. The gate's "37 non-health GET paths" wording is superseded by the HONEST SCOPE NOTE in section 1.
After an owner-approved restart, the live leg re-runs with the same single-endpoint shape (/projects first; if it 404s, /api/v1/forge/code/project_health), then the 3 owed items in Phase 1 are completed.
