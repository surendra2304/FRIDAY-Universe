RE-GATE VERDICT — NEXT RE-PARTITION BATCH SPECIFICATION v3 (2026-12-05) AGAINST THE V1 GATE VERDICT AND TASK-STANDARD-v1.1

Gate reviewer: Gemini 1, independent gate reviewer, non-author. G1 window 694e46d7, ran 14:30–14:36 IST 2026-12-05.

Documents re-gated in full: spec v3 §§0–18 (chunks s3-a through s3-g), v2 re-gate verdict gv-a, and TASK-STANDARD-v1.1 (chunks ts-a and ts-b). Method: textual re-gate change by change against the v1 gate verdict's required changes and the v2 partial adoptions, using the spec v3 section text as direct evidence; no live board or UNIVERSAL_TASKS.yaml consulted; no membership, count, container ID, sizing value, host, SHA, or route invented.

OVERALL VERDICT: REVISE

Spec v3 is not filing-ready. 35 of 39 changes remain ADOPTED, 4 previously partially adopted changes (2-B, 2-E, 4-C, 5-B) remain PARTIALLY ADOPTED (each correctly completed in the text with a stated gap and a filing stop / bar, rather than by inventing values or omitting the gap). Under TASK-STANDARD-v1.1 Part C, APPROVE requires all checks to pass and never approves an UNKNOWN or an unclosed gap, so the overall verdict is REVISE. The remaining gaps are correctly flagged as TO_BE_RESOLVED_AT_FILING or requiring gate recovery before filing, and the filing posture remains sound (HELD / BLOCKED_SOURCE, claimable: false, strictly NOT READY_FOR_POOL).

EVALUATION OF THE FOUR PREVIOUSLY PARTIALLY ADOPTED CHANGES IN SPEC v3

Change 2-B (§3.1.2, §18.3): PARTIALLY ADOPTED
Evidence from spec v3 text: §3.1.2 explicitly states: (d)–(f): The exact (d)–(f) checks are NOT stated in specification v2, and they are NOT recoverable from the Batch 1b sources supplied for specification v3... The v1 text in which (d)–(f) were stated was not supplied among the chunks for this revision. This specification therefore does not invent (d)–(f)... The exact gap is: the (d), (e) and (f) checks... are UNKNOWN in this specification until the exact v1 (d)–(f) text is recovered verbatim and this specification is re-gated. Until then, no record may be included or excluded on the basis of (d), (e) or (f)... a record whose eligibility turns on (d), (e) or (f) is a filing stop...
Ruling: PARTIALLY ADOPTED. Conditions (a)–(c) and the starting candidate set are fully adopted, but (d)–(f) are explicitly documented as an uninvented gap with a hard filing stop.

Changes 2-E & 5-B (§9.5, §18.3): PARTIALLY ADOPTED
Evidence from spec v3 text: §9.5 records the Batch 1b sizing method verbatim only to the extent the supplied Batch 1b sources determine it (container totals 01C 5.75h, 01D 5.75h, 01E 2.0h, 02C 5.5h; 02C one shared 5.5h sequential battery; ROOM 0.75h and DISPATCH 1.00h as shares within 02C). Paragraph (e) explicitly details the exact gap: (i) no per-member hours are stated... (ii) no per-battery computation is stated... (iii) no per-container aggregation formula is stated... (iv) no split re-derivation computation is stated... Paragraph (f) establishes the filing bar: Filing bar: no container sizing may be filed on the basis of this section until the gap in (e) is closed by the gate recovering the full method verbatim from the Batch 1b record... recording it in the gate file, and this specification being re-gated.
Ruling: PARTIALLY ADOPTED. The available precedents are recorded verbatim, but the full method remains partially unknown, backed by a strict filing bar.

Change 4-C (§2.3.1, §2.3.3): PARTIALLY ADOPTED
Evidence from spec v3 text: §2.3.1 and §2.3.3 add the remaining Part A §2 mandatory fields (recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version, affected_agents, component, task_type, problem_statement, scope_in, scope_out, implementation_approach, rollback_plan) directly to the container field list. However, §2.3.3 notes: If, at filing, any other Part A §2 mandatory field is found not to be carried on the container, the disposition is a filing stop: the field is not carried by an unrecorded mapping, the filer does not choose a substitute location, and no container is filed until the field is carried or the standard is satisfied by a recorded mapping in repartition_provenance.
Ruling: PARTIALLY ADOPTED. All listed mandatory fields are now carried on the container itself, but a conditional filing stop remains in place for any unlisted legacy omission pending filing-time verification.

CONFIRMATION OF THE 35 ADOPTED CHANGES

Each of the following 35 changes remains fully adopted and verified against spec v3 text: 1-A, 1-B, 1-C, 1-D, 1-E, 1-F, 2-A, 2-C, 2-D, 2-F, 2-G, 3-A, 3-B, 3-C, 4-A, 4-B, 4-D, 4-E, 4-F, 4-G, 5-A, 5-C, 5-D, 5-E, 6-A, 6-B, 6-C, 6-D, 6-E, 7-A, 7-B, 7-C, 7-D, 7-E, 7-F.

— End of re-gate verdict — Gemini 1, 2026-12-05. Overall verdict: REVISE.
