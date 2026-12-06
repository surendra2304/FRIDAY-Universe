# GATE — Batch 2 narrow-gap recreations (Gemini lane 1, 2026-12-03)

- **Gate reviewer:** Gemini lane 1 (browser-task:0d273ff5-8879-5dad-bbec-7cd0a2ab4c8d, tab t5 stayed alive)
- **Run:** 2026-12-03 21:24–21:29 IST, 4m
- **Sources:** BATCH2_DESIGNS.md + TASK-STANDARD-v1.md (+ v1.1 amendments)
- **Method:** 12-point checklist + 8 hard gates; designs sent inline (no files this time); all seven truncated passages verified with text queries before reporting
- **Status:** GATE_DELIVERED_PENDING_APPLICATION
- **Headline:** 2 of 6 READY_FOR_POOL (TASK-VYR-061-R1, TASK-SEN-014-R1) | 4 REVISE (TASK-SEN-009-R1, TASK-COR-009-R1, TASK-CORE-003-R1, TASK-REL-009-R1). All 6 host enums (Oracle Server 1, FRIDAY-Server, VyralX-Server) and sizing bands (S 2.5h, M 3.5–4h, L 6h; 26.0h total) comply with TASK-STANDARD-v1.md (+ v1.1 amendments).

## 6-item gate matrix

Checklist key (P=PASS, F=FAIL): 1:Lineage 2:Host/Lane 3:Outcome 4:Claim 5:ACs 6:ProofRoute 7:Deps 8:Sizing 9:Safety/Cleanup 10:5-Key 11:Dup/Dead 12:DreamValue.

- TASK-SEN-009-R1 | REVISE | NO | L 6h · live_service · P1_UNIVERSE | Oracle Server 1 | 1:P 2:P 3:P 4:P 5:P 6:P 7:F 8:P 9:P 10:P 11:P 12:P | 48h two-cycle cron wait + unconfirmed DEP-SEN009-ADB-SCRATCH user need explicit claimability/wait gate so a worker doesn't park idle for 2 days.
- TASK-COR-009-R1 | REVISE | NO | M 4h · live_service · P1_UNIVERSE | Oracle Server 1 | 1:P 2:P 3:P 4:P 5:P 6:F 7:P 8:P 9:P 10:F 11:P 12:P | Missing mandatory timeout >= 30s for Oracle Server 1:8009; "no source change" wording must forbid skipping a fix if logging is absent.
- TASK-CORE-003-R1 | REVISE | NO | L 6h · live_service · P0_SCOREBOARD | FRIDAY-Server | 1:P 2:P 3:P 4:P 5:P 6:F 7:F 8:P 9:P 10:P 11:P 12:P | "One live registry peer, side-effect-free action" is too vague — pin concrete default peer + success/failure actions & affected_hosts.
- TASK-VYR-061-R1 | READY_FOR_POOL | YES | M 4h · video_asset · P0_SCOREBOARD | VyralX-Server | 1:P 2:P 3:P 4:P 5:P 6:P 7:P 8:P 9:P 10:P 11:P 12:P | Traverses deployed pipeline with real clean/blank/all-bad MP4s + blackdetect; publish guard solid. Add 1-line scratch-render cleanup on entry.
- TASK-REL-009-R1 | REVISE | NO | M 3.5h · live_service · P0_SCOREBOARD | FRIDAY-Server | 1:P 2:P 3:P 4:P 5:P 6:F 7:F 8:P 9:P 10:P 11:P 12:P | Single forced Gemini call legitimately proves full schema set, but DEP-REL009-SAFE-TOOL must name a concrete read-only builtin tool.
- TASK-SEN-014-R1 | READY_FOR_POOL | YES | S 2.5h · ops_only · P2_HYGIENE | FRIDAY-Server | 1:P 2:P 3:P 4:P 5:P 6:P 7:P 8:P 9:P 10:P 11:P 12:P | ops_only CI exemption is valid under v1.1; process-matched interpreter + live canary retrieval/cleanup closes the gap.

## Explicit rulings on the six questions

- TASK-SEN-009-R1 (two-cycle scheduled wait, scratch ADB dependency, 55-vs-4 scope-out): Two-cycle wait & scratch user: Under §4, waiting time does not count against the 6h sizing, but a worker cannot sit on an open claim for 48 wall-clock hours waiting for two 03:30 UTC runs, and DEP-SEN009-ADB-SCRATCH (owner-authorized isolated scratch user) must be verified provisioned before claim. Gate claimability on both prerequisites. 55-vs-4 scope-out: Acceptable. AC-03 proves backup→restore fidelity (manifest table/row counts == restored scratch Oracle counts); semantic reconciliation of the pre-existing 55-vs-4 DB-009 discrepancy is legitimately separate.
- TASK-COR-009-R1 (5-request matrix & "no source change" path): Matrix: Solid — AC-01..05 prove property-scope, approval, auth, secret redaction, and positive-control correlation. "No source change" path: Legitimate ONLY if the deployed baseline already passes all 5 ACs verbatim (in which case merged_commit_sha + ci_run_url still cite the baseline commit/run that implemented task_execute_rejected logging). If logging/correlation is missing in production, "no source change" is forbidden — a code fix PR + CI + deploy is mandatory.
- TASK-CORE-003-R1 (real-peer concreteness & AC-05 no-mock rule): Peer concreteness: Not concrete enough — leaving peer and actions unnamed risks inconsistent or trivial choices; pin a concrete default peer and deterministic success/failure actions. AC-05 no-mock rule: Holds cleanly — explicitly closes the ThreadingHTTPServer/double failure mode that made legacy CORE-003 FALSE.
- TASK-VYR-061-R1 (deployed pipeline traversal & publish guard): Pipeline traversal: PASS — real clean/blank/all-bad renders through the deployed render entrypoint + ffmpeg blackdetect cross-check + persisted qa_report closes the /health-only audit-FALSE gap. Publish guard: Sufficient (loop OFF, uploader paused/disabled, AC-05 zero upload events); just add 1-line scratch-artifact quarantine/cleanup after hashing so test MP4s never enter a future queue.
- TASK-REL-009-R1 (single forced call proving complete declaration set & safe-tool concreteness): Complete set proof: YES — Gemini's API validates the entire function_declarations array at request ingestion (any invalid schema/empty enum triggers HTTP 400 INVALID_ARGUMENT), so sending the live hashed full declaration set (AC-01) + receiving acceptance (AC-02) + executing one real forced tool call (AC-03) proves the complete set. Safe-tool concreteness: Needs pinning — name a concrete read-only builtin tool (e.g., get_time_date).
- TASK-SEN-014-R1 (ops_only CI exemption & process-matched interpreter check): ops_only CI exemption: Legitimate under v1.1 Amendment 1 (PR #368 3b7cf71c... already removed ChromaDB from source; this is pure runtime verification with no code change expected). Process-matched interpreter check: PASS — inspecting PID/executable/sys.path + find_spec("chromadb") is None + ModuleNotFoundError + live canary retrieval/cleanup proves runtime absence (optionally add lsof -p <pid> | grep -i chroma = 0 hits on the live PID as belt-and-suspenders).

## Exact field-level required modifications (4 REVISE items)

- TASK-SEN-009-R1: Add an explicit pre-claim readiness gate to dependencies / claim_rule: (a) confirm DEP-SEN009-ADB-SCRATCH (isolated Oracle ADB scratch user/schema) is provisioned before marking READY_POOL (else set dependency_status: BLOCKED), and (b) do not hold an idle 48h worker claim — either claim only after >= 2 consecutive event=schedule fleet-backup.yml runs have already completed on main, or split into a two-check handoff.
- TASK-COR-009-R1: Add mandatory timeout >= 30s (--max-time 30) to PROOF-COR009-R1 for http://127.0.0.1:8009/v1/task/execute on Oracle Server 1 (Cortex /health takes ~13.4s under S1 swap load). Tighten evidence.merged_commit_sha / ci_run_url: state explicitly that "no source change" applies only if the live deployed baseline already passes all 5 ACs (still recording the deployed baseline SHA + CI run URL that added task_execute_rejected logging); if any AC fails because logging/correlation is absent, a code fix PR + green CI + deploy is required.
- TASK-CORE-003-R1: Update DEP-CORE003-PEER, AC-03, and AC-04 to pin a concrete default live peer and side-effect-free actions — e.g., Sentinel on Oracle Server 1:8008 (AC-03 read-only posture/status; AC-04 unconsented scan → 422) or Cortex on Oracle Server 1:8009 with timeout >= 30s (AC-03 health_summary → 200; AC-04 memory_recall property-scope → 403). Add affected_hosts: [FRIDAY-Server, Oracle Server 1] and a 1-line cleanup_procedure if any probe record is persisted.
- TASK-REL-009-R1: Pin a concrete read-only builtin tool in DEP-REL009-SAFE-TOOL and AC-03 (e.g., get_time_date — deterministic, zero side effects). Require AC-01 evidence to record the exact live declaration count alongside its canonical schema SHA-256 hash.

## Entry notes (non-blocking)

- TASK-VYR-061-R1 carries a 1-line scratch-render cleanup to add on entry.
- TASK-SEN-014-R1 optionally adds the lsof belt-and-suspenders check.
- No board record was changed by Gemini. — Gemini 1
