# RE-GATE — TASK-A-STRATEX-CENTRAL-RISK-001 (Gemini, 2-browser window tab t4, round 3)
Filed: 2026-12-06 ~04:31 IST (main chat, from the lane handoff text). Verdict: REVISE (PROVISIONAL — summary-level only). The gate's logic is found sound but its application is unverifiable from the summary alone: the verbatim TASK-A record (AC-A1–AC-A7, standalone extract, implementation pack TASK A section 4, dependency_status, register BS-A01–BS-A16, corrected trailing comment block) was not pasted. To convert to CONFIRMED, paste the exact verbatim YAML snippet. Conversation: https://gemini.google.com/app/8c3ded184c33a859

GATE-BEGIN
VERDICT: REVISE (PROVISIONAL)

Remaining Defects:

1. The full verbatim text of the TASK-A record (including its AC-A1-AC-A7 criteria, the standalone extract, the implementation pack (TASK A section 4), the dependency_status, and the register BS-A01-BS-A16) was not provided in the prompt, making it impossible to fully audit or CONFIRM the exact 8-field acceptance criteria, the AC-A2 <- pack AC-A1 mapping, AC-A3 <- pack AC-A2 + AC-A6 dual-block labelling, AC-A6's persistence-limb extraction with its When remaining BLOCKED_SOURCE, AC-A7's Given carried verbatim (including "Double VWAP" and the CLOSED_DROPPED note), AC-A1's pack-AC-A1 Given inheritance with the rest BLOCKED_SOURCE, the settled values (risk_equity = totalMarginBalance; heat; daily-loss definition; isolated margin + max 3x), and the BS-A01-BS-A16 register contents.

2. The full verbatim text of the trailing comment block (including the corrected TASK-A sources (standalone extract + implementation pack) and correct enums (live_service / Stratex-Server / P0_SCOREBOARD / P0)) was not provided in the prompt, making it impossible to verify that zero B1D material remains (TASK-B-1D turtle-baseline source, B1D NOTE paragraph, B1D-BS-01..17 register, research_only enums).

3. Verification of whether the 31 reason codes are correctly treated as BLOCKED_SOURCE in scope_in (per the gate's second option) requires direct inspection of the scope_in field's exact wording in the raw YAML record, including confirmation that only INVALID_REQUEST and RISK_ENGINE_UNAVAILABLE are named in the record and that no other reason code is inadvertently asserted as settled.

(1) Task Metadata: task_class, tier, sizing

task_class: live_service (Reason: Central risk engine tasks governing live trading operations fall under live service infrastructure operations; unverified without direct text.)

tier: P0_SCOREBOARD (Reason: Central risk tasks are critical to scoreboard integrity and production trading safety.)

sizing: M=3-6h (Reason: Standard sizing for central risk implementation and validation.)

Note: These values are provisional as the exact metadata fields in the record were not provided in full text.

(2) Acceptance Criteria Table
id | statement | evidence type | live proof route | pass threshold | failure action | owner | re-probe window
AC-A1 | Given Inheritance & BLOCKED_SOURCE Rest | Documentation / Schema Audit | UNIVERSAL_TASKS.yaml record for TASK-A-STRATEX-CENTRAL-RISK-001 | AC-A1 Given matches pack AC-A1 Given verbatim; all other fields remain BLOCKED_SOURCE | Halt pipeline / Flag blocked state | Lane Owner | 24 hours
AC-A2 | Pack AC-A1 Mapping | Documentation / Schema Audit | Implementation pack (TASK A section 4) AC-A1 | AC-A2 text matches pack AC-A1 verbatim with 8-field completeness | Reject record / Correct mapping | Lane Owner | 24 hours
AC-A3 | Pack AC-A2 + AC-A6 Dual-Block Carriage | Documentation / Schema Audit | Implementation pack (TASK A section 4) AC-A2 and AC-A6 | Both prose blocks carried and labelled in AC-A3 | Reject record / Correct labelling | Lane Owner | 24 hours
AC-A4 | Pack AC-A3 Mapping | Documentation / Schema Audit | Implementation pack (TASK A section 4) AC-A3 | AC-A4 text matches pack AC-A3 verbatim with 8-field completeness | Reject record / Correct mapping | Lane Owner | 24 hours
AC-A5 | Pack AC-A5 Mapping | Documentation / Schema Audit | Implementation pack (TASK A section 4) AC-A5 | AC-A5 text matches pack AC-A5 verbatim with 8-field completeness | Reject record / Correct mapping | Lane Owner | 24 hours
AC-A6 | Pack AC-A3 Persistence Limbs Only | Documentation / Schema Audit | Implementation pack (TASK A section 4) AC-A3 persistence limbs | Only persistence limbs carried; When remains BLOCKED_SOURCE | Reject record / Correct extraction | Lane Owner | 24 hours
AC-A7 | Pack AC-A7 Mapping with CLOSED_DROPPED Note | Documentation / Schema Audit | Implementation pack (TASK A section 4) AC-A7 | AC-A7 Given carried verbatim including "Double VWAP"; CLOSED_DROPPED note records C and applies Given to strategies in force | Reject record / Correct mapping | Lane Owner | 24 hours

(3) Defect List

Provisional Inspection Defect: The prompt describes the fix (AC-A1-AC-A7 carried from the implementation pack, BS-A01-BS-A16 named not itemized, 31 reason codes BLOCKED_SOURCE in scope_in, trailing comment block corrected to TASK-A sources and live_service / Stratex-Server / P0_SCOREBOARD / P0 enums), but the exact lines of the YAML record were omitted. The summary-level filing is insufficient to CONFIRM that the AC mappings, settled values (risk_equity = totalMarginBalance; heat; daily-loss definition; isolated margin + max 3x), and trailing comment corrections were applied as described without introducing errors, omissions, or residual B1D text. The gate's logic is sound, but its application is unverifiable from the summary alone.

To convert REVISE (PROVISIONAL) to CONFIRMED, provide the exact verbatim YAML snippet of the TASK-A-STRATEX-CENTRAL-RISK-001 record (including its AC-A1-AC-A7 criteria, the standalone extract, the implementation pack (TASK A section 4), the dependency_status, and the register BS-A01-BS-A16, plus the corrected trailing comment block with its TASK-A sources and live_service / Stratex-Server / P0_SCOREBOARD / P0 enums).
GATE-END
