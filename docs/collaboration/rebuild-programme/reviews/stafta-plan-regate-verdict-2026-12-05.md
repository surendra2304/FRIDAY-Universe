<!-- FILED 2026-12-05 by coordinator from the Gemini re-gate lane's final output (conversation app/fcc76306ae2ce34f), transcribed verbatim from the browser report between VERDICT-BEGIN / VERDICT-END.
Material re-gated: STA/FTA re-authoring plan (sha 725ff0b0) AS AMENDED by coordinator amendments R1 (sha 12000d8b), against the first gate verdict (sha 9632b703) and TASK-STANDARD-v1 (sha 7f72ca10). Feed: pl-a..pl-d (plan; pl-d carried the plan's end line in this feed), am-a, gv-a, ts-a, ts-b. Lane anomalies, all corrected in-conversation and confirmed disregarded by Gemini: an empty self-generated "gv-b" marker pair after gv-a, and a self-generated ts-b-like continuation after ts-a ("Self-generated ts-b disregarded. Ready for the real ts-b.").
OUTCOME: all three gate points RESOLVED; plan AS AMENDED is APPROVED. This approves the PLAN only — no record is authored by this verdict, nothing is inserted into UNIVERSAL_TASKS.yaml, production_verified stays false. Authoring may proceed only under the plan's own preconditions (Dec-4 sources assembled + verified under plan §1, checklist in hand, author/gate/filer named in writing, STR-126 design in fixed form before STA-001B, STA Law 8 full text required before any STA record can reach READY). -->

Re-Gate Verdict: STA/FTA Re-Authoring Plan As Amended
1. Evaluation of Gate Points
(1) Target-Host / Scoreboard-Tier Enum Wording (§0, §2.2, Gate Item G3)

Verdict: RESOLVED

Amendment Text:

"In §0, the sentence 'Every record is live service, target_host Stratex-Server, scoreboard_tier P0_SCOREBOARD (as stated for the original programme; each value must still be re-verified against TASK-STANDARD-v1 at authoring — see §2)' is read as follows: Stratex-Server and P0_SCOREBOARD are the EXPECTED values carried from the original programme record; they are not authoring inputs. At authoring, the author must select target_host from the TASK-STANDARD-v1 strict enum (Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI) and scoreboard_tier from (P0_SCOREBOARD | P1_UNIVERSE | P2_HYGIENE), record the enum check per record in the Source Verification Sheet, and treat any record whose verified enum value differs from the expected value as a discrepancy for the coordinator under §1.3 — never silently authored to the expected value. Gate item G3 is amended to read: 'target_host is a member of the TASK-STANDARD-v1 strict enum and scoreboard_tier a member of its tier set, each verified per record against the standard with the check recorded; the expected values for this programme are Stratex-Server and P0_SCOREBOARD, and a verified difference is a coordinator discrepancy, not an authoring choice.'"

Plan Text Amended:

"Every record is live service, target_host Stratex-Server, scoreboard_tier P0_SCOREBOARD (as stated for the original programme; each value must still be re-verified against TASK-STANDARD-v1 at authoring — see §2)" (§0); and "target_host: the TASK-STANDARD-v1 enum value. The expected value for all 19 is Stratex-Server; the author verifies this against the standard's enum rather than copying it from this plan, and records the enum check." / "scoreboard_tier: the TASK-STANDARD-v1 value. The expected value for all 19 is P0_SCOREBOARD; verify against the standard in the same way." (§2.2); and "G3. Standard conformance: task_id, title, task_class, target_host, scoreboard_tier, and sizing conform to TASK-STANDARD-v1 (target_host Stratex-Server and scoreboard_tier P0_SCOREBOARD as verified against the standard, not as copied from this plan)." (Gate item G3).

(2) Mandatory Identity/Lineage Field Set in the Record Template (§2.2)

Verdict: RESOLVED

Amendment Text:

"§2.2's field list is extended — every re-authored record MUST carry, in addition to the fields already listed, the complete TASK-STANDARD-v1 identity/lineage set: legacy_source_ids, source_record_url, source_board_state, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version. Re-authoring handling, per field: created_at = the re-authoring date (2026-12-05 or the actual authoring date), never backdated to the original programme; record_disposition = the disposition the coordinator assigns the re-authored record under the standard, stated explicitly; legacy_source_ids and source_record_url cite the Dec-4 programme sources and the filed checklist (sha 38da0132) exactly as verified under §1.3, or carry the standard's marker state if a value cannot be sourced — an unsourced lineage value is never invented, and a record whose lineage cannot be completed from verified sources is BLOCKED_SOURCE for that field under §1.4. The §2.6 self-check and gate item G1/G3 checks are extended to verify the lineage set's presence and sourcing."

Plan Text Amended:

"Each re-authored record is written in YAML conforming to TASK-STANDARD-v1, and contains, at minimum: Provenance header (comment block at the top of the record)... task_id, title, task_class... target_host... scoreboard_tier... Sizing... Dependencies... Acceptance criteria... Evidence... live_proof_route... Filing conditions..." (§2.2).

(3) Unverified Thresholds (§2.3 — Placeholder State vs. BLOCKED_SOURCE)

Verdict: RESOLVED

Amendment Text:

"§2.3 item 4's handling is replaced: where the source supplies no threshold for a measurable_assertion, the author does NOT write the AC with a placeholder state. The record is BLOCKED_SOURCE for that acceptance criterion under §1.4 (missing §1.2 item 6 substance), the BLOCKED_SOURCE register names the AC and the missing threshold, and the record is not READY until a verified source supplies the threshold or a written coordinator decision records an owner-approved value as a design decision under §1.4. The token THRESHOLD_UNVERIFIED is retired from the plan; it must not appear in any re-authored record."

Plan Text Amended:

"4. measurable_assertion — the precise, measurable assertion that decides pass/fail (threshold, count, value, or state — with units and tolerance where the source supplies them; if the source supplies no threshold, the AC is marked THRESHOLD_UNVERIFIED and the record is not READY, rather than the author inventing a threshold)." (§2.3 item 4).

2. Overall Verdict on the Plan as Amended

Overall Verdict: APPROVE

Rationale: All three previously open revision items identified in the initial gate verdict have been directly, fully, and unambiguously resolved by Coordinator Amendments P-A1, P-A2, and P-A3. The amendments correctly align the plan with TASK-STANDARD-v1 requirements by enforcing strict enum checks for target hosts and scoreboard tiers, mandating the complete identity/lineage field set, and retiring the THRESHOLD_UNVERIFIED token in favor of strict BLOCKED_SOURCE handling. No new defects or unverified assumptions have been introduced by the amendments. This re-gate approves the PLAN only: no records are authored, nothing is inserted into any YAML, and production_verified remains false.
