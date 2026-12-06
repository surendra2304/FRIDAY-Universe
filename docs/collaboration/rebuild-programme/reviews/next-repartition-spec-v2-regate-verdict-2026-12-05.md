# RE-GATE VERDICT — NEXT RE-PARTITION BATCH SPECIFICATION v2 (2026-12-05) AGAINST THE V1 GATE VERDICT AND TASK-STANDARD-v1.1

Gate reviewer: Gemini 1, independent gate reviewer, non-author. G1 window 694e46d7, ran 11:32–11:45 IST 2026-12-05.

Documents re-gated in full: spec v2 §§0–18 (6 parts), v1 gate verdict (6 parts, overall REVISE, 39 required changes), TASK-STANDARD-v1.1 Parts A–D plus five v1.1 amendments (2 parts). Method: textual re-gate change by change against the v1 gate verdict's required changes, not the revision log's claim; no live board or UNIVERSAL_TASKS.yaml consulted; no membership, count, container ID, sizing value, host, SHA, or route invented.

Coordinator filing note: this record transcribes the re-gate verdict as delivered in the lane's completion handoff (summary form). The full per-change quoted-evidence text remains in the G1 conversation (gemini.google.com/app/42e60c40512c2f79) and can be re-read from there if a later re-gate needs it. Nothing in this file was reconstructed from memory.

## OVERALL VERDICT: REVISE

Spec v2 is not filing-ready. 35 of 39 changes ADOPTED, 4 PARTIALLY ADOPTED, 0 NOT ADOPTED. Changes not fully adopted: 2-B, 2-E, 4-C, 5-B.

## ADOPTED (35)

1-A, 1-B, 1-C, 1-D, 1-E, 1-F, 2-A, 2-C, 2-D, 2-F, 2-G, 3-A, 3-B, 3-C, 4-A, 4-B, 4-D, 4-E, 4-F, 4-G, 5-A, 5-C, 5-D, 5-E, 6-A, 6-B, 6-C, 6-D, 6-E, 7-A, 7-B, 7-C, 7-D, 7-E, 7-F — each verified against quoted spec v2 section text, including §1.2.1 target_host enum and route binding, §1.2.2 sha256 per target kind, §1.3.4 pre-probe re-read, §4.4.1 receipt fields, §2.2.2 lowest-unused-letter rule, §3.3 fifth-surface and primary-leg rules, §3.4.4 1-member remainder held over, §0.3.1/§14.3.3/§17.1 two-part invariant checks (26 and 6), §0.3.2 counting rule and single-writer window, §14.1.1 step-9 rollback trigger, §7.2.1 independent_verdict, §2.3.1 legacy_source_ids and sizing/scoreboard fields, §2.3.4 notes_for_gemini container-level only, §5.3.2 voice claim cited to TASK-VOI-CERT-B1B-02C canonical_claim, §3.6.3 TO_BE_CITED limits, §13.8 Claim-Header gate check, §9.3 S/M/L/XL bands, §9.4 split re-derivation and single-leg-over-6h disposition, §9.6 2h remainder floor, §3.8 25–30 cap, §15.1.4 gate actor/verdict/transition, §15.3 probe sequence, §15.1.2 four checks, §15.5 contradiction disposition, §15.6 post-gate re-gate, §3.1.1(g) host precondition, §8.2.2 fixture TO_BE_RESOLVED_AT_FILING, §6.2.2 per-member VOI-007 confirmation, §12.1.2 owner-waiver rule, §5.1/§8.2 rule-fixed titles and cited route templates, §3.7.2 frozen-header disposition probe.

## PARTIALLY ADOPTED (4), with evidence

- 2-B: (a), (b), (c) and starting candidate set (all legacy VERIFIED records) are stated in §3.1.1–§3.1.2, but (d)–(f) are only "(d)–(f): as stated in v1, each decided by the live-board / YAML field named for it in the filing record at filing" — no exact check in spec v2 text.
- 2-E and 5-B: §9.5 adopts only the procedural form in TO_BE_RESOLVED_AT_FILING form. It states the gate must recover the Batch 1b sizing method verbatim from reviews/gemini1-batch1b-repartition-gate-2026-12-04.md, reviews/batch1b-repartition-design-extracts-2026-12-05.md and UNIVERSAL_TASKS.yaml lines 4956–5551, record it in full, and that no sizing may be filed until then and the specification must be re-gated — but the method itself is not stated in spec v2 and remains UNKNOWN. Stated explicitly as only adopted in TO_BE_RESOLVED_AT_FILING form.
- 4-C: the v1-enumerated fields are in §2.3.1, but remaining Part A §2 mandatory fields (e.g. recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version, affected_agents, component, task_type, problem_statement, scope_in/out, implementation_approach, rollback_plan) are neither added nor individually mapped; §2.3.3 only promises a mapping will be recorded in repartition_provenance at filing.

## What remains before filing

Complete 2-B by stating exact (d)–(f) checks; complete 2-E/5-B by recording the sizing method verbatim and stating it in §9; complete 4-C by adding the remaining mandatory fields or the per-field mapping itself; then re-gate the specification. Under TASK-STANDARD-v1.1 Part C, APPROVE requires all checks to pass and never approves an UNKNOWN, so overall verdict is REVISE, not BLOCKED_SOURCE — the remaining defects are fixable in spec text / from the named Batch 1b sources without inventing values. Filing posture remains sound: HELD / BLOCKED_SOURCE, claimable: false, NOT READY_FOR_POOL.

— End of re-gate verdict — Gemini 1, 2026-12-05. Overall verdict: REVISE.
