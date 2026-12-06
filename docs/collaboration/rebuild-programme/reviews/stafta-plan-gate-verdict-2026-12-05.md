<!-- FILED 2026-12-05 by coordinator from the Gemini gate lane's final output (conversation app/8ffe716e526061db), transcribed verbatim from the browser report between VERDICT-BEGIN / VERDICT-END. First GATE NOW attempt errored ("Sorry, something went wrong"); the retry produced this complete verdict.
Material gated: STA/FTA re-authoring plan (sha 725ff0b0) + TASK-STANDARD-v1 (sha 7f72ca10), fed as chunks pl-a..pl-e + ts-a/ts-b. NOTE: chunk ts-a as relayed carried a coordinator transcription duplication ("source_record_url, source_board_state" twice in the Part A identity line); the correction was posted in-conversation and Gemini confirmed "Correction noted." before gating.
Verdict completeness: the numbered REVISE register contains exactly 2 items (target-host enum; lineage fields). A third REVISE point — THRESHOLD_UNVERIFIED (Section 2 analysis) — appears in the section analysis but was NOT carried into the numbered register. Coordinator disposition: the plan revision must address all three points; the register's 2 items plus the Section 2 point are all live.
Coordinator first-hand note on register item 1: the plan states the values as the original programme's, "each value must still be re-verified against TASK-STANDARD-v1 at authoring", and plan §2.2 requires enum verification rather than copying; Stratex-Server is itself an enum value. The revision will nonetheless make the enum-verification wording explicit in §0 and G3, per the gate.
OUTCOME: plan NOT approved. No record authoring starts. No YAML insertion. production_verified false. Follow-up owed: plan revision addressing (1) enum wording §0/G3, (2) explicit lineage-field mandate in §2.2, (3) THRESHOLD_UNVERIFIED -> BLOCKED_SOURCE conformance in §2.3; then a fresh re-gate. -->

GATE VERDICT: STA/FTA RE-AUTHORING PLAN

1. Section-by-Section Verdicts

Section 0 & Preamble (Scope, Rules, Basis)
- Verdict: REVISE
- Analysis: The plan correctly establishes the fresh re-authoring framework and enforces the "no-source-no-record / BLOCKED_SOURCE" rule. However, it fails a core mandate by allowing target_host and scoreboard_tier values to be assumed as Stratex-Server and P0_SCOREBOARD across all 19 records before author-time verification against the standard's strict enum (target_host enum in TASK-STANDARD-v1 amendment ts-b specifies exact hosts like Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI).

Section 1 (Source Inventory & Verification)
- Verdict: REVISE
- Analysis: While the inventory requirements are robust, the plan fails to enforce the standard's mandate that every active record must carry the complete lineage fields (legacy_source_ids, source_record_url, source_board_state, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version) as defined in TASK-STANDARD-v1 Part A. Relying solely on a summary checklist reference without mandating legacy lineage tracking violates the standard's requirement for full traceability.

Section 2 (Authoring Method & Acceptance Criteria)
- Verdict: REVISE
- Analysis: The plan correctly demands 3–7 acceptance criteria structured with given/when/then, measurable assertion, evidence to capture, and failure condition. However, it introduces a non-compliant THRESHOLD_UNVERIFIED placeholder that violates TASK-STANDARD-v1 Part A regarding the Claim Rule: "Never invent thresholds — use approved requirements or owner-approved values." The plan permits THRESHOLD_UNVERIFIED placeholders rather than enforcing that unverified thresholds keep the record in BLOCKED_SOURCE.

Section 3 (The STR-126 Dependency & Sequencing)
- Verdict: APPROVE
- Analysis: The sequencing around STR-126, the direct/indirect blocking rules for STA-001B, STA-003A/B, and the DEP companions, and the parallel handling of FTA-003 correctly implement the standard's dependency rules. The hold-point rule requiring coordinator confirmation aligns with the standard's governance requirements.

Section 4 (Gate Design & Law 8 / Route Coverage)
- Verdict: REVISE
- Analysis: The gate rules correctly establish independence, G1–G12 checks, and STA Law 8 re-gates (TO_BE_PINNED_FROM_LAW_8). However, item G3 checks against Stratex-Server and P0_SCOREBOARD as blanket assumptions rather than enforcing the strict target host enum (Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI) introduced in ts-b.

Section 5 (Filing & Span-Hash Verification)
- Verdict: APPROVE
- Analysis: The single-filer insert rules, release order preservation, accompaniment pairing for DEP records (DEP-FTA-001A filing with FTA-001), and SHA-256 span-hash verification strictly adhere to governance requirements.

Section 6 (Risks, Limits, and Honest Disclaimers)
- Verdict: APPROVE
- Analysis: The candid risk disclosures regarding lost original wording, absence of original evidence, and the false-confidence risk accurately reflect the plan's limitations and do not claim recovery of the originals.

Overall Verdict: REVISE

REVISE Register

Target Host Enum Mismatch: The plan assumes a blanket target host (Stratex-Server) across all 19 records in pl-a ("target_host Stratex-Server"), which violates the strict enum defined in TASK-STANDARD-v1 amendment ts-b item 2 (Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI).
Evidence: pl-a: Every record is live service, target_host Stratex-Server, scoreboard_tier P0_SCOREBOARD (as stated for the original programme; each value must still be re-verified against TASK-STANDARD-v1 at authoring — see §2).

Omission of Mandatory Lineage Fields: The plan fails to mandate the complete set of identity/lineage fields required by TASK-STANDARD-v1 Part A (legacy_source_ids, source_record_url, source_board_state, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version).
Evidence: pl-b: Each re-authored record is written in YAML conforming to TASK-STANDARD-v1, and contains, at minimum: Provenance header... task_id, title, task_class... target_host... scoreboard_tier... Sizing... Dependencies... Acceptance criteria... Evidence... live_proof_route... Filing conditions...
