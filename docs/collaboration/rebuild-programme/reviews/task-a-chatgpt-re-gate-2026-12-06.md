# CHATGPT RE-GATE — TASK-A-STRATEX-CENTRAL-RISK-001 (ChatGPT, 2-browser window tab t3, round 2)
Filed: 2026-12-06 ~04:36 IST (main chat, from the lane handoff text). Verdict: BLOCKED_SOURCE-CONFIRMED (brief-based, not a line-level file audit — tier/sizing/8-field AC list NOT VERIFIED here). Residual source gaps D-A01–D-A04 (AC-A1 rest BLOCKED_SOURCE; AC-A6 When BLOCKED_SOURCE; 31 reason codes not enumerated; BS-A01–BS-A16 named not itemized) plus D-A05 (verification limitation). The record must not be treated as CONFIRMED for pool admission on this re-gate alone. Conversation: same ChatGPT window, tab t3.

GATE-BEGIN

RE-GATE — TASK-A-STRATEX-CENTRAL-RISK-001
VERDICT: BLOCKED_SOURCE-CONFIRMED
Governing standard: task_class enum live_service|ci_only|ops_only|video_asset|earning_ops|research_only|manual_owner_observation; tier P0_SCOREBOARD|P1_UNIVERSE|P2_HYGIENE; sizing S=2–3h, M=3–6h, L=6–8h, XL>8h split; each AC needs 8 fields (id, statement, evidence type, live proof route, pass threshold, failure action, owner, re-probe window).
Source basis: This re-gate is made from the fixed-text brief supplied. I did not read UNIVERSAL_TASKS.yaml directly in this conversation, and I did not re-read the standalone extract or the implementation pack. The verdict below therefore judges the fixes as described, not a line-level file audit. Where the brief is silent — tier, sizing, and the full 8-field AC list — I record NOT VERIFIED rather than inventing a pass.

1. FIX VERIFICATION — AC-A1–AC-A7 MAPPING
1.1 AC-A2 <- pack AC-A1: PASS as described. The mapping is stated and no contrary mapping is supplied.
1.2 AC-A3 <- pack AC-A2 + AC-A6 (both prose blocks carried, labelled): PASS as described. The dual-source labelling is the correct way to carry two prose blocks without merging them silently.
1.3 AC-A4 <- pack AC-A3: PASS as described.
1.4 AC-A5 <- pack AC-A5: PASS as described.
1.5 AC-A6 <- pack AC-A3 persistence limbs only; its When is not in the pack — stays BLOCKED_SOURCE: PASS as described. The partial carry is correctly bounded: persistence limbs carried, When left BLOCKED_SOURCE. This is a residual source gap, not a fix failure.
1.6 AC-A7 <- pack AC-A7 (Given carried verbatim, incl. "Double VWAP" as authored Dec 4; note records C was later CLOSED_DROPPED and the Given applies to the strategies in force): PASS as described. The verbatim carry preserves the Dec-4 wording, and the CLOSED_DROPPED note prevents the Given from being read as applying to a dropped strategy.
1.7 AC-A1: no pack counterpart (pack carries no preflight/snapshot criterion); its given is pack AC-A1's Given, the rest stays BLOCKED_SOURCE: PASS as described. The partial carry is correctly bounded.
1.8 Settled values NOT carried as BLOCKED_SOURCE: risk_equity = totalMarginBalance; heat; daily-loss definition; isolated margin + max 3x: PASS as described. Where the standalone extract settles the value, the pack's per-AC BLOCKED_SOURCE notes were correctly NOT carried. No defect is asserted on these four values from the brief.
2. FIX VERIFICATION — 31 REASON CODES
2.1 Enumeration marked BLOCKED_SOURCE in scope_in: PASS as described. The enumeration is not in any on-disk source (verified by grep across the standalone extract, the pack, and the whole rebuild-programme dir, per the brief), so BLOCKED_SOURCE is the correct marking under the gate's second option.
2.2 Register BS-A01–BS-A16 (named in the standalone extract, not itemized on disk): PASS as described. The register correctly records the names without inventing itemized codes.
2.3 Only INVALID_REQUEST and RISK_ENGINE_UNAVAILABLE are named in the record: PASS as described. No other code is asserted as named.
2.4 Residual: the 31-code enumeration itself remains unrecovered. This is a source absence (D-A03 below), not a fix failure.
3. FIX VERIFICATION — TRAILING COMMENT BLOCK
3.1 B1D material removed: PASS as described. The TASK-B-1D turtle-baseline source, its B1D NOTE paragraph, B1D-BS-01…17 register and research_only enums are no longer filed under TASK-A.
3.2 TASK-A's own sources substituted: PASS as described — standalone extract + implementation pack.
3.3 Correct enums substituted: PASS as described — live_service / Stratex-Server / P0_SCOREBOARD / P0.
3.4 No B1D material remains in the trailing block as described. No defect is asserted on the trailing block from the brief.
4. GOVERNING-STANDARD CHECKS
4.1 task_class live_service: PASS — valid enum; consistent with the corrected trailing comment.
4.2 tier P0_SCOREBOARD: PASS as supplied in the corrected enums.
4.3 sizing: NOT VERIFIED — the brief does not supply the record's sizing value. No defect is asserted on that basis.
4.4 AC 8-field requirement: NOT VERIFIED — the brief describes the AC-A1–AC-A7 mapping and provenance, but does not supply the full 8-field list for each AC. No defect is asserted on that basis; a line-level file audit would be required to confirm it.
5. REMAINING DEFECTS — SOURCE ABSENCES (NOT EDITORIAL DEFECTS)
D-A01 — AC-A1 REST BLOCKED_SOURCE: AC-A1 has no pack counterpart; apart from its Given (borrowed from pack AC-A1), the rest stays BLOCKED_SOURCE. The preflight/snapshot criterion is not fully source-settled.
D-A02 — AC-A6 WHEN BLOCKED_SOURCE: AC-A6's When is not in the pack and stays BLOCKED_SOURCE. Only the persistence limbs are carried.
D-A03 — 31 REASON CODES NOT ENUMERATED: The enumeration is BLOCKED_SOURCE in scope_in. Only INVALID_REQUEST and RISK_ENGINE_UNAVAILABLE are named. The remaining 29 codes are not itemized in any on-disk source.
D-A04 — BS-A01–BS-A16 NAMED, NOT ITEMIZED: The register names BS-A01–BS-A16 from the standalone extract but does not itemize them on disk. The register is therefore a name list, not a code list.
D-A05 — TIER / SIZING / AC 8-FIELD NOT INDEPENDENTLY VERIFIED: The brief does not supply these values. This is a verification limitation of this re-gate, not a demonstrated defect in the record.
6. FINAL VERDICT
BLOCKED_SOURCE-CONFIRMED. The applied fixes are present and correctly bounded as described. The remaining items D-A01 to D-A04 are genuine source absences that cannot be fixed by editing — they require a cited source that does not exist on disk. D-A05 is a limitation of this brief-based re-gate. No REVISE item is raised. The record must not be treated as CONFIRMED for pool admission on the basis of this re-gate alone, because the source gaps remain and the full 8-field AC list was not independently verified here.

GATE-END
