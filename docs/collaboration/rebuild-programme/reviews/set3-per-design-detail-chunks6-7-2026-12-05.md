# Set 3 Per-Design Gate Detail — Chunks 6–7 (BLOCKED_SOURCE 1–6 of 16)

Coordinator header (filed 2026-12-05 ~05:27 IST from the G1 browser handoff store file):
- Source: Gemini 1 ("MCP Server Connection Setup", gemini.google.com/app/42e60c40512c2f79),
  Set 3 per-design gate detail, re-output verbatim. Delivery method: the agent's final
  message IS the complete chunk text (not a summary, not a pointer). Run 05:19–05:27 IST.
- Records: DESIGN 2 TASK-STRATEX-PORTFOLIO-002, DESIGN 4 TASK-STRATEX-PROFIT-GOVERNOR,
  DESIGN 5 TASK-STR-RD-017, DESIGN 8 TASK-STR-RD-019-FIX, DESIGN 9 TASK-STR-DISC-004-FIX,
  DESIGN 13 TASK-STR-FWD-022. All VERDICT: BLOCKED_SOURCE, READY_FOR_POOL: NO.
  0 records marked UNRECOVERED. Chunks 6–7 complete 6 of 16 BLOCKED_SOURCE records.
- Notable: PORTFOLIO-002 (CLOSED legacy; "practice account" — OANDA vs demo-fapi
  unresolved; if OANDA-only or superseded by the ensemble module → CLOSE_DEAD or
  CLOSE_SUPERSEDED naming the successor; breakout-d1/meanrev-d1 existence on
  Stratex-Server unverified). PROFIT-GOVERNOR (DEPLOYED; deployed threshold config +
  trigger source unknown — ledger/equity read makes STR-126 a mandatory BLOCKED
  dependency, an independent risk-event evaluator removes it). STR-RD-017 (IN_PROGRESS;
  invalid self-dependency, Case A/B per R3; RD-009 s7 active-vs-abandoned unresolved;
  cleanup "if policy allows" is non-deterministic — FAIL). RD-019-FIX (IN_PROGRESS;
  self-dependency; Gate-C live demo-fapi vs frozen provenance manifest unresolved).
  DISC-004-FIX (IN_REVIEW; claim FAIL + AC FAIL + Hard Gate #7 FAIL — the design claims
  demo-fapi pagination, the source is Alpaca ORB panel pull with page_token; confirms
  CG1's named catch #1 and escalates it: the design itself is wrong on venue).
  FWD-022 (IN_REVIEW; Appendix-A procedure unretrieved; a version-pinned source document
  is a fixture/artifact, not an independent task dependency).
- Next: chunks 8–11 (BLOCKED_SOURCE 7–16) in the same final-message form.

CHUNK 6 (BLOCKED_SOURCE 1-3 OF 16: TASK-STRATEX-PORTFOLIO-002, TASK-STRATEX-PROFIT-GOVERNOR, TASK-STR-RD-017)

DESIGN 2 — TASK-STRATEX-PORTFOLIO-002 — Breakout and mean-reversion engine pricing
LEGACY STATUS: CLOSED
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Legacy closure rationale for TASK-STRATEX-PORTFOLIO-002 (CLOSED on WORK_BOARD.yaml) and confirmation of whether "practice account" was OANDA (retired 2026-11-19 via TASK-REL-054) or Binance demo-fapi.

Live/repo check on Stratex-Server / main: are breakout-d1 and meanrev-d1 still active, configured, and deployed engines (or superseded by the current ensemble module)?
(Routing consequence: If they were OANDA-only or superseded by the ensemble, re-disposition as CLOSE_DEAD or CLOSE_SUPERSEDED naming the successor.)
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: CLOSED, original_status: CLOSED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: UNKNOWN (assumes breakout-d1 + meanrev-d1 operate on demo-fapi, unverified against the CLOSED legacy record referencing "practice account")

Acceptance criteria: UNKNOWN (structurally sound, but PORT-AC-01..03 depend on whether breakout-d1 and meanrev-d1 exist on Stratex-Server today)

Live-proof route: FAIL (generic target_service/entrypoint; unverified whether those two engines are deployed)

Dependencies: PASS (TASK-STR-126 is properly specified with all §5 fields; update dependency_status to standard enum BLOCKED once unblocked on source)

Sizing: FAIL (missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key contract fields with {reference, timestamp, result}, 5 lifecycle states, and verifier != author)

Duplicate/dead inspection: FAIL (legacy record is CLOSED on board_export_stratex.md and cites "practice account"; no check against retired OANDA TASK-REL-054 or current deployed ensemble)

Product value: UNKNOWN (zero value if retired OANDA engines; high value if active Binance demo-fapi engines)
REQUIRED MODIFICATIONS (IF CONFIRMED ACTIVE ON BINANCE DEMO-FAPI):

Identity/lineage: Add legacy_source_ids: [TASK-STRATEX-PORTFOLIO-002], source_record_url, source_board_state: CLOSED, original_status: CLOSED (explicitly documenting why it is being reopened), original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1".

Ownership: Add priority: P0, author.

Problem/outcome: Add explicit problem_statement, user_impact, and desired_outcome.

Sizing/execution: Add sizing_rationale, affected_files_or_services (exact engine/adapter paths + verified systemd unit), resource_requirements.

dependencies / dependency_status: Update dependency_status to standard enum BLOCKED (on TASK-STR-126).

live_proof_route: Set concrete target_service (verified systemd unit), entrypoint, and target_environment: "production Stratex-Server daemon / demo-fapi.binance.com only" (per R1).

lifecycle / evidence: Add full 5-key evidence contract + 5 lifecycle states with verifier != author.

DESIGN 4 — TASK-STRATEX-PROFIT-GOVERNOR — Demo loss governor intervention
LEGACY STATUS: DEPLOYED
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Exact deployed profitability-governor code path and approved threshold config file/keys on Stratex-Server / main (confirming whether the legacy ">$1k/day demo bleed" rule or a newer approved threshold governs).

Trigger-source inspection: does the governor read the fill/equity ledger (making TASK-STR-126 a mandatory hard dependency with dependency_status: BLOCKED) or an independent risk-event evaluator?
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: DEPLOYED, original_status: DEPLOYED, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: UNKNOWN (well-structured, but references "the currently approved governor threshold" without naming the actual deployed config/value)

Acceptance criteria: UNKNOWN (PROFIT-AC-01..03 cannot be verified as falsifiable until the actual deployed threshold config key and trigger mechanism are retrieved)

Live-proof route: FAIL (generic target_service/entrypoint; trigger mechanism unverified)

Dependencies: UNKNOWN (TASK-STR-126 is left conditional because the trigger source — ledger/equity vs independent risk event — is unverified)

Sizing: FAIL (missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key contract fields with {reference, timestamp, result}, 5 lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active DEPLOYED governor; confirm during source retrieval that it is distinct from the 0.1% per-trade / 2% heat cap follow-up from TASK-STR-FWD-002)

Product value: PASS
REQUIRED MODIFICATIONS (ONCE SOURCES ARE RETRIEVED):

dependencies / dependency_status: Resolve TASK-STR-126 from conditional to either an explicit mandatory §5 dependency (dependency_status: BLOCKED) or explicitly removed (dependencies: [], dependency_status: READY, citing the exact non-ledger trigger source).

PROFIT-AC-01..03 & input_fixture: Embed the exact deployed config path/keys (not invented values).

Identity/lineage: Add all missing §2/v1.1 fields (legacy_source_ids: [TASK-STRATEX-PROFIT-GOVERNOR], source_record_url, source_board_state: DEPLOYED, original_status: DEPLOYED, original_evidence_summary, recreation_batch: set3_stratex, record_disposition: ACTIVE_RECREATE, duplicate_of: null, supersedes: [], created_at, schema_version: "1.1").

Ownership / Outcome / Sizing: Add priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements.

live_proof_route & lifecycle / evidence: Set concrete target_service, entrypoint, and R1 target_environment; add full 5-key evidence + 5 lifecycle states with verifier != author.

DESIGN 5 — TASK-STR-RD-017 — RD-009 s7 funding-carry forward paper simulation
LEGACY STATUS: IN_PROGRESS
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Repo/PR/branch status of TASK-STR-RD-017 (IN_PROGRESS, muse_ai): is the RD-009 s7 funding-carry runner already implemented/merged/deployed on Stratex-Server (Case A), or unfinished (Case B)?

Concrete RD-009 s7 runner file path, persistence schema, and configured idempotency/revision rule (needed to make RD017-AC-03 falsifiable).

Confirmation that RD-009 s7 is still an active Stratex strategy track (not abandoned R&D -> RESEARCH_CLOSED / CLOSE_DEAD).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_PROGRESS, original_status: IN_PROGRESS, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome, AND missing expected_deliverables entirely)

Claim quality: PASS (structurally compliant with §3)

Acceptance criteria: UNKNOWN (RD017-AC-03 references "the configured idempotency/revision rule" which is unretrieved from the actual runner)

Live-proof route: FAIL (generic target_service/entrypoint; cleanup_procedure hedges with "if policy allows")

Dependencies: FAIL (invalid self-dependency on TASK-STR-RD-017; proposed resolution only covers Case A, omitting Case B per R3)

Sizing: UNKNOWN (M — 5h cannot be verified until Case A verification-only vs Case B implement+verify is resolved; also missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: FAIL (cleanup_procedure says "removes only the identified test run if policy allows" — must be a deterministic cleanup/isolation rule, not conditional)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 lifecycle states, and verifier != author)

Duplicate/dead inspection: UNKNOWN (IN_PROGRESS legacy row; unverified whether RD-009 s7 is still active vs abandoned/superseded)

Product value: UNKNOWN (depends on whether RD-009 s7 remains an active strategy candidate for Dec 2026)
REQUIRED MODIFICATIONS (ONCE SOURCES ARE RETRIEVED):

dependencies / dependency_status: Resolve the self-dependency per R3 (Case A: attach distinct merged PR/commit/task ID; Case B: remove self-dependency and scope as implement + deploy + live-verify if <= 8h or split into TASK-STR-RD-017A/017B if > 8h).

expected_deliverables: Add missing expected_deliverables (e.g., funding-input provenance log, persisted paper-position record, idempotency rerun diff, regression tests, deployment fingerprint).

cleanup_procedure: Remove "if policy allows" and specify the exact deterministic test-run tag/cleanup or isolated test-run table/prefix behavior.

Identity/lineage / Ownership / Outcome / Sizing / live_proof_route / lifecycle: Add all missing §2/v1.1 fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements, concrete target_service/entrypoint/R1 target_environment, and full 5-key evidence + 5 lifecycle states with verifier != author.

Chunk 6 complete (3 of 16 BLOCKED_SOURCE records). Say "next" for Chunk 7 (RD-019-FIX, DISC-004-FIX, FWD-022).

CHUNK 7 (BLOCKED_SOURCE 4-6 OF 16: TASK-STR-RD-019-FIX, TASK-STR-DISC-004-FIX, TASK-STR-FWD-022)

DESIGN 8 — TASK-STR-RD-019-FIX — RD-019 missing-bars runner compatibility
LEGACY STATUS: IN_PROGRESS
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Repo/PR status of TASK-STR-RD-019-FIX (IN_PROGRESS, muse_ai) to resolve Case A vs Case B (distinct merged/active implementing PR vs unfinished in-progress work).

Exact file path and authoritative pre-fix SHA-256 checksum of the frozen RD-019 declaration, plus the exact run_xsrev.py and Gate-C RUNBOOK paths.

Confirmation from run_xsrev.py whether Gate-C executes against live demo-fapi.binance.com (SANDBOX_LIVE) or against a frozen local provenance manifest (CONTROLLED_REPLAY / REPRODUCIBLE_ARTIFACT).
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_PROGRESS, original_status: IN_PROGRESS, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: UNKNOWN (claims run_xsrev.py consumes "a provenance-backed demo-fapi test input", whereas board text cites a "provenance manifest" — unverified whether run_xsrev.py hits live demo-fapi or runs offline on a saved manifest)

Acceptance criteria: UNKNOWN (RD019-AC-02 requires before/after checksum of the frozen RD-019 declaration, whose path and original SHA-256 are unretrieved; RD019-AC-01 depends on confirming live vs manifest input)

Live-proof route: UNKNOWN (SANDBOX_LIVE + "demo-fapi only" may be wrong if run_xsrev.py is an offline replay/manifest runner rather than a live daemon surface; generic target_service)

Dependencies: FAIL (invalid self-dependency on TASK-STR-RD-019-FIX; proposed resolution only covers Case A and omits Case B)

Sizing: UNKNOWN (M — 4h depends on Case A vs Case B; missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_PROGRESS runner KeyError fix)

Product value: PASS (unblocks Gate-C RD-019 validation without mutating the frozen declaration)
REQUIRED MODIFICATIONS (ONCE SOURCES ARE RETRIEVED):

dependencies / dependency_status: Apply Case A (link distinct merged/active PR/commit as independent prerequisite) or Case B (remove self-dependency and scope as one end-to-end fix + deploy + Gate-C verify task, S/M 2-4h, no split needed).

live_proof_route: Align proof_mode and target_environment with run_xsrev.py's actual runtime (live demo-fapi vs provenance manifest).

RD019-AC-02 & input_fixture: Embed the exact RD-019 declaration path and baseline SHA-256.

Identity/lineage / Ownership / Outcome / Sizing / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements, and full 5-key evidence + 5 lifecycle states with verifier != author.

DESIGN 9 — TASK-STR-DISC-004-FIX — DISC-004 pagination token correction
LEGACY STATUS: IN_REVIEW
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Confirm from the IN_REVIEW PR / repo whether DISC-004 (Alpaca ORB panel pull) is still an active required deliverable (vs RESEARCH_CLOSED / CLOSE_DEAD).

Confirm the actual host, Alpaca API endpoint (paper/market-data API), and whether pull_orb_panel.py is run as a standalone script (REPRODUCIBLE_ARTIFACT / SANDBOX_LIVE against Alpaca) rather than through the Stratex Binance daemon.

Retrieve the exact pull_orb_panel.py path, frozen DISC-004 declaration path, and pre-fix SHA-256 checksum.
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: FAIL (factually wrong venue: claims pull_orb_panel.py retrieves "paginated demo-fapi data", whereas board_export_stratex.md states it passes the Alpaca pagination cursor page_token instead of next_page_token — Binance demo-fapi does not use page_token/next_page_token)

Acceptance criteria: FAIL (DISC004-AC-01 cites "live demo-fapi page response" — wrong API/venue; DISC004-AC-03 lacks the frozen DISC-004 declaration path and baseline SHA-256)

Live-proof route: FAIL (Hard Gate #7 — wrong host/venue/service: targets "Stratex-Server / single daemon / demo-fapi only" for an Alpaca ORB data-pull harness pull_orb_panel.py)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE + wrong environment gate referencing Stratex demo-fapi daemon instead of Alpaca market-data access)

Sizing: FAIL (M — 4h for a "one word" erratum already IN_REVIEW has no sizing_rationale justifying >= 2h under §4; missing affected_files_or_services, resource_requirements)

Technical safety: PASS (read-only market-data pull; update safety constraint to forbid Alpaca live trading / credential exposure rather than Binance orders)

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: UNKNOWN (IN_REVIEW one-word erratum on an Alpaca ORB discovery harness — unverified whether DISC-004 is still an active Dec 2026 requirement or should be RESEARCH_CLOSED)

Product value: UNKNOWN (depends on whether Alpaca ORB discovery DISC-004 is still active on the roadmap)
REQUIRED MODIFICATIONS (IF CONFIRMED ACTIVE):

canonical_claim, DISC004-AC-01, input_fixture, live_proof_route: Replace all demo-fapi / Binance references with the actual Alpaca paginated market-data endpoint and host.

Sizing: Justify sizing >= 2h in sizing_rationale (e.g., if full multi-page panel re-pull + checksum verification + regression tests genuinely takes 2-3h S), or combine with a closely related DISC-004 task per §4 if the one-word fix + verification is under 2h.

Identity/lineage / Ownership / Outcome / Sizing / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0 (or P1/P2 if research-only), author, problem_statement, user_impact, desired_outcome, affected_files_or_services, resource_requirements, baseline DISC-004 SHA-256, and full 5-key evidence + 5 lifecycle states with verifier != author.

DESIGN 13 — TASK-STR-FWD-022 — Appendix-A walk-forward selection
LEGACY STATUS: IN_REVIEW
VERDICT: BLOCKED_SOURCE
READY_FOR_POOL: NO
EXACT MISSING SOURCES (MUST RETRIEVE BEFORE RE-GATING):

Exact file path, commit/version identifier, and pass/fail admission criteria of the Appendix-A walk-forward selection procedure (from the IN_REVIEW PR / repo).

Exact WF-selection service module path and separate procedure-record storage path/schema (per board_export_stratex.md: "decisions logged, procedure record separate").
12-POINT CHECKLIST:

Identity/lineage: FAIL (missing legacy_source_ids, source_record_url, source_board_state: IN_REVIEW, original_status: IN_REVIEW, original_evidence_summary, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version: 1.1)

Lane/ownership: FAIL (missing priority: P0, author)

Outcome: FAIL (missing problem_statement, user_impact, desired_outcome)

Claim quality: PASS (structurally compliant with §3, though dependent on pinning Appendix-A)

Acceptance criteria: UNKNOWN (FWD022-AC-01 and FWD022-AC-03 test "the approved Appendix-A procedure" and "only an approved passer", which are unretrieved; also omits the board requirement "procedure record separate" from entrant/decision logs)

Live-proof route: FAIL (generic target_service/entrypoint; target_environment needs R1 phrasing)

Dependencies: FAIL (dependency_status: BLOCKED_SOURCE — Appendix-A procedure path/version is unretrieved; also note that a version-pinned source document in git is a fixture/artifact, not an independent task dependency unless gated by another task ID)

Sizing: FAIL (M — 5h is valid, but missing sizing_rationale, affected_files_or_services, resource_requirements)

Technical safety: PASS

Lifecycle/evidence: FAIL (missing structured 5-key evidence contract with {reference, timestamp, result}, 5 independent lifecycle states, and verifier != author)

Duplicate/dead inspection: PASS (active IN_REVIEW WF-selection service)

Product value: PASS
REQUIRED MODIFICATIONS (ONCE SOURCES ARE RETRIEVED):

input_fixture, FWD022-AC-01, FWD022-AC-03: Pin the exact Appendix-A file path, version/hash, and admission criteria.

FWD022-AC-03: Add an explicit assertion verifying that the procedure record is persisted separately from per-epoch selection decisions and admitted entrant records.

Identity/lineage / Ownership / Outcome / Sizing / live_proof_route / lifecycle: Populate all missing §2/v1.1 identity/lineage fields, priority: P0, author, problem_statement, user_impact, desired_outcome, sizing_rationale, affected_files_or_services, resource_requirements, dependency_status: READY (once Appendix-A artifact is pinned), concrete target_service/entrypoint/R1 target_environment, and full 5-key evidence + 5 lifecycle states with verifier != author.

Chunk 7 complete (6 of 16 BLOCKED_SOURCE records). Say "next" for Chunk 8 (EXP-001, EXP-002, REL-053).
