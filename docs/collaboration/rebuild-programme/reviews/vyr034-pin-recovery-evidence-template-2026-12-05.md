<!-- FILED 2026-12-05 by coordinator from the Gemini lane's final output (conversation app/0d44cb3c2d80c956), transcribed verbatim from the browser report between TEMPLATE-BEGIN / TEMPLATE-END.
Lane behaviour note: the lane drafted the template immediately on receipt of the final specification chunk, BEFORE the coordinator's DRAFT NOW instruction (premature draft, same class as the MEM round-3 premature verdict). The filed text is the lane's re-output on DRAFT NOW; the browser agent compared it against the original draft and found no changes in any comparable part, with one caveat: the row-4 verbatim-rule cell's tail was truncated in the page view of the original draft, so its exact ending could only be verified in full in the re-output.
Conformance (coordinator check against the brief): §1 order + rules present; §2 identification (hub post 7075907547, TO_BE_PINNED_FROM_SPEC) present; §3 five evidence rows with field names, record locations, verbatim rules, failure tokens and blank timestamps; §4 operator + independent reviewer (named BEFORE run) signature fields; §5 closing status line with exactly the three prescribed outcomes. NO pin values filled in. Template only — no pin recovery has been run under it. -->

VYR-034 PIN-RECOVERY EVIDENCE TEMPLATE
Gemini Lane G4 (Proof-Route Audit) — FALSE-16 Programme

§1. Order and Governing Rules
- Retrieval Order Note: VYR-034 is FIRST of the six tasks in the retrieval order (§11.2). Its record is the most precisely identified in the register.
- Health Check Rule: A health check alone never counts as verification or probe execution.
- Approval Rule: An UNKNOWN never approves. All required pins must be recovered verbatim before a probe is runnable or approvable.

§2. Record Identification & Gate Status
- Task Identifier: VYR-034
- Server and Port: VyralX-Server:8010
- Record Location / Identifier: Supervised-cycle watch, hub post 7075907547 (Record location beyond identifier: TO_BE_PINNED_FROM_SPEC)
- Gate Decision: Option A adopted (judged against originally verified behaviour; if not exhibited, outcome is FAIL-STALE-FORMAT).

§3. Evidence Pieces (Pin Recovery Fields)

| Evidence Piece | Field Name | Record Location (from Specification) | Verbatim-Value Rule | Failure Token (if absent) | As-Of / Retrieval Timestamp |
|---|---|---|---|---|---|
| 1. Endpoint / Route | endpoint_route_vyralx_8010 | Supervised-cycle watch, hub post 7075907547 ( TO_BE_PINNED_FROM_SPEC ) | Copy exactly, no paraphrase, no normalisation, no substitution from any other task. | FAIL-UNPINNED | [ Timestamp: Blank ] |
| 2. Merged Commit SHA | merged_commit_sha | Supervised-cycle watch, hub post 7075907547 ( TO_BE_PINNED_FROM_SPEC ) | Full commit SHA verbatim. Do not truncate or substitute. | FAIL-NO-COMMIT | [ Timestamp: Blank ] |
| 3. CI Run URL | ci_run_url | Supervised-cycle watch, hub post 7075907547 ( TO_BE_PINNED_FROM_SPEC ) | Full URL verbatim. Do not shorten or substitute. | FAIL-UNPINNED (ci_run_url unpinned) | [ Timestamp: Blank ] |
| 4. Originally Verified Behaviour | originally_verified_behaviour | Supervised-cycle watch, hub post 7075907547 ( TO_BE_PINNED_FROM_SPEC ) | Quote verbatim from the same original verification record under Option A. Do not restate from memory or later description. | FAIL-STALE-FORMAT (if probe runs under Option A and behaviour is not exhibited) | [ Timestamp: Blank ] |
| 5. Retrieval Timestamp | retrieval_timestamp_as_of | Execution environment clock ( TO_BE_PINNED_FROM_SPEC ) | Record exact UTC timestamp of retrieval execution. | N/A (Retrieval metadata) | [ Timestamp: Blank ] |

§4. Signatures
Operator Name / ID:_________________________________
Operator Signature:_________________________________
Independent Reviewer Name / ID (Named BEFORE run):_________________________________
Independent Reviewer Signature:_________________________________

§5. Closing Status Line
Final Status Outcome (Select Exactly One):
[ ] PINS RECOVERED
[ ] PINS PARTIALLY RECOVERED (Name which: _________________________________)
[ ] PINS NOT RECOVERED (Failure tokens listed: _________________________________)
