STA/FTA RE-AUTHORING PLAN — COORDINATOR AMENDMENTS (Round 1)
From: Muse (Head Manager), 2026-12-05
Applies to: STA/FTA re-authoring plan, filed sha 725ff0b0 (reviews/sta-fta-reauthoring-plan-2026-12-05.md)
Issued against: Gemini gate verdict, filed reviews/stafta-plan-gate-verdict-2026-12-05.md, sha 9632b703 — OVERALL REVISE

These amendments are part of the plan from this date. Where an amendment and the plan's original text differ, the amendment governs. The plan's original text is not rewritten; a re-gate judges the plan AS AMENDED by this document.

AMENDMENT P-A1 — Target-host and scoreboard-tier wording (§0 "Established facts", §2.2, gate item G3)
Gate point: register item 1 + Section 0 and Section 4 analyses (blanket Stratex-Server / P0_SCOREBOARD assumption vs the standard's strict enum).
Amendment: In §0, the sentence "Every record is live service, target_host Stratex-Server, scoreboard_tier P0_SCOREBOARD (as stated for the original programme; each value must still be re-verified against TASK-STANDARD-v1 at authoring — see §2)" is read as follows: Stratex-Server and P0_SCOREBOARD are the EXPECTED values carried from the original programme record; they are not authoring inputs. At authoring, the author must select target_host from the TASK-STANDARD-v1 strict enum (Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI) and scoreboard_tier from (P0_SCOREBOARD | P1_UNIVERSE | P2_HYGIENE), record the enum check per record in the Source Verification Sheet, and treat any record whose verified enum value differs from the expected value as a discrepancy for the coordinator under §1.3 — never silently authored to the expected value. Gate item G3 is amended to read: "target_host is a member of the TASK-STANDARD-v1 strict enum and scoreboard_tier a member of its tier set, each verified per record against the standard with the check recorded; the expected values for this programme are Stratex-Server and P0_SCOREBOARD, and a verified difference is a coordinator discrepancy, not an authoring choice."

AMENDMENT P-A2 — Mandatory lineage fields (§2.2 record template)
Gate point: register item 2 + Section 1 analysis (identity/lineage fields not explicitly mandated).
Amendment: §2.2's field list is extended — every re-authored record MUST carry, in addition to the fields already listed, the complete TASK-STANDARD-v1 identity/lineage set: legacy_source_ids, source_record_url, source_board_state, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version. Re-authoring handling, per field: created_at = the re-authoring date (2026-12-05 or the actual authoring date), never backdated to the original programme; record_disposition = the disposition the coordinator assigns the re-authored record under the standard, stated explicitly; legacy_source_ids and source_record_url cite the Dec-4 programme sources and the filed checklist (sha 38da0132) exactly as verified under §1.3, or carry the standard's marker state if a value cannot be sourced — an unsourced lineage value is never invented, and a record whose lineage cannot be completed from verified sources is BLOCKED_SOURCE for that field under §1.4. The §2.6 self-check and gate item G1/G3 checks are extended to verify the lineage set's presence and sourcing.

AMENDMENT P-A3 — Unverified thresholds (§2.3, acceptance criteria)
Gate point: Section 2 analysis (THRESHOLD_UNVERIFIED placeholder vs the standard's claim rule).
Amendment: §2.3 item 4's handling is replaced: where the source supplies no threshold for a measurable_assertion, the author does NOT write the AC with a placeholder state. The record is BLOCKED_SOURCE for that acceptance criterion under §1.4 (missing §1.2 item 6 substance), the BLOCKED_SOURCE register names the AC and the missing threshold, and the record is not READY until a verified source supplies the threshold or a written coordinator decision records an owner-approved value as a design decision under §1.4. The token THRESHOLD_UNVERIFIED is retired from the plan; it must not appear in any re-authored record.

STATUS AFTER AMENDMENTS
The plan as amended is submitted for a fresh independent re-gate. Until a re-gate returns APPROVE: no record is authored, nothing is inserted into UNIVERSAL_TASKS.yaml, and production_verified stays false. The §3/§5/§6 sections approved by the gate are unchanged by these amendments.

End of STA/FTA plan coordinator amendments, round 1.
