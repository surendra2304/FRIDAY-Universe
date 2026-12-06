# GATE — Batch 1b (FRIDAY & voice) — Gemini lane 1 quality gate

- **Gate reviewer:** Gemini lane 1 ("MCP Server Connection Setup", Comet account)
- **Run:** 2026-12-03 20:50–20:58 IST (8m), browser-task:0d273ff5-8879-5dad-bbec-7cd0a2ab4c8d, working tab t5 (stayed alive)
- **Sources gated:** BATCH1B_DESIGNS.md + TASK-STANDARD-v1.md (both attached via the file-upload control, chips confirmed visible in the composer before sending; no paste fallback needed)
- **Standard:** TASK-STANDARD-v1.md (+ v1.1 amendments), the 12-point checklist, and the 8 hard gates
- **Status:** GATE_DELIVERED_PENDING_APPLICATION
- **Headline:** 0 of 13 items READY_FOR_POOL — 2 close cleanly as CLOSE_DEAD, 5 require concrete REVISE edits, and 6 are BLOCKED_SOURCE (1 owner-laptop dependency + 5 blocked by […] display truncations and/or missing full ACs/splits). NOTHING in Batch 1b is claimable until revisions land and the blocked items are re-gated.

## Explicit rulings

### 1. TASK-UI-LIVING-001 & TASK-UI-LIVING-002 → CLOSE_SUPERSEDED into demoted TASK-UI-MINIMAL-001: NOT sound as CLOSE_SUPERSEDED

TASK-UI-MINIMAL-001 is an audit-FALSE demoted record (local static serve only) and cannot stand as a verified successor. However, Surendra explicitly rejected the laggy maximalist Living Universe UI, so both objectives are genuinely dead. Ruling: CLOSE_DEAD for both TASK-UI-LIVING-001 and TASK-UI-LIVING-002, citing historical_replacement_ref: TASK-UI-MINIMAL-001 (audit-FALSE, queued for Batch 2 remediation; successor_verified: false).

### 2. TASK-WF-006-R1 (disposition-table row only, no full AC set): NOT acceptable — ruled BLOCKED_SOURCE

A single truncated table row fails §2 (requires 3–7 atomic Given/When/Then ACs, target_host, live_proof_route, sizing, and 5-key evidence contract), and its §5/§6 cells are cut off by […]. Retrieve untruncated source text and draft a full AC set before re-gating.

### 3. Group sizing raises (FRD-CERT-B1B-01 L 9–10h; VOI-CERT-B1B-02 L 7–8h)

TASK-FRD-CERT-B1B-01 (9–10h) MUST SPLIT: Violates BOTH §4 (XL > 8h must split) and v1.1 Amendment 1 (BATCH_CERTIFY cap 2–6h). Split into two M (4–5h) tasks on FRIDAY-Server (e.g., 01A: 7 chat/routing/concurrency/tool members; 01B: 6 history/restart/memory/Stratex/UI-fonts members). TASK-VOI-CERT-B1B-02 (7–8h) MUST SPLIT or trim to <= 6h: Exceeds v1.1 Amendment 1's 2–6h BATCH_CERTIFY cap and bundles an owner-wait gate (V1-AC-04 Telugu/English real-use) with automated LiveKit probes. Split 3 + 3 (3.5–4h each) or decouple V1-AC-04 so workers aren't blocked waiting on owner availability.

### 4. Host authority & 5-key evidence contract

FRIDAY-Server host authority and deletion of the "no CI run exists" waiver are confirmed PASS at the design level. All 82 […] truncations occur in Part 2; Part 1's 6 recreations are untruncated and fully gated below.

## 12-point gate matrix — all 13 items

Checklist key (P=PASS, F=FAIL, U=UNKNOWN): 1:Lineage 2:Host/Lane 3:Outcome 4:Claim 5:ACs 6:ProofRoute 7:Deps 8:Sizing 9:Safety/Cleanup 10:5-Key 11:Dup/Dead 12:DreamValue.

| Item | Verdict | READY_FOR_POOL | Checklist (1–12) | Gate reason |
|---|---|---|---|---|
| TASK-VOI-004-R1 | REVISE | NO | 1:P 2:P 3:P 4:P 5:F 6:F 7:F 8:P 9:F 10:P 11:P 12:P | Missing implementation code/commit ref; missing VOI-003 mandatory forget-then-recall-negative AC; missing safe fault trigger & rollback. |
| TASK-VOI-005-R1 | REVISE | NO | 1:P 2:P 3:P 4:F 5:F 6:F 7:P 8:P 9:F 10:P 11:F 12:P | Self-contradiction: notes say remove provider-cooldown to REL-010, yet AC-04 keeps it; AC-02/03 invalid/exhausted key probes lack safe isolation/rollback. |
| TASK-FRD-017-R1 | REVISE | NO | 1:P 2:P 3:P 4:P 5:P 6:F 7:P 8:P 9:F 10:P 11:P 12:P | Missing synthetic Memora cleanup (GET-404 on Oracle Server 1:8002); missing concrete /api/chat + cross-host route & deterministic primary-miss trigger. |
| TASK-VOI-009-R1 | REVISE | NO | 1:P 2:P 3:P 4:P 5:P 6:F 7:P 8:P 9:F 10:P 11:P 12:P | Missing safe request-scoped/reversible Gemini outage trigger & restore check so AC-02/03 cannot break live voice globally. |
| TASK-WEB-002-R1 | REVISE | NO | 1:P 2:F 3:P 4:P 5:F 6:F 7:P 8:P 9:P 10:P 11:P 12:P | AC-01 "documented performance budget" is unquantified; missing live production URL & Oracle Server 2 Caddy ingress + FRIDAY-Server voice route. |
| TASK-LAP-001-R1 | BLOCKED_SOURCE | NO | 1:P 2:P 3:P 4:P 5:P 6:P 7:F 8:P 9:P 10:P 11:P 12:P | Dependency-blocked: owner's laptop is CLOSED by Surendra's order. Stays non-claimable; zero workarounds. |
| TASK-FRD-CERT-B1B-01 | BLOCKED_SOURCE | NO | 1:P 2:P 3:U 4:U 5:U 6:U 7:P 8:F 9:U 10:P 11:P 12:P | Truncated […] in claim, proof route, 11/13 member ACs & all 4 shared gates; sizing 9–10h (XL) MUST split into two 4–5h tasks. |
| TASK-VOI-CERT-B1B-02 | BLOCKED_SOURCE | NO | 1:P 2:P 3:U 4:U 5:U 6:U 7:P 8:F 9:U 10:P 11:P 12:P | Truncated […] in claim, all 6 member ACs & 4/5 shared gates; sizing 7–8h exceeds v1.1 BATCH_CERTIFY 2–6h cap (split 3+3 or trim <=6h). |
| TASK-WEB-001 → WEB-002 | BLOCKED_SOURCE | NO | 1:P 2:P 3:U 4:P 5:U 6:N/A 7:P 8:N/A 9:P 10:P 11:P 12:P | Rationale & closure conditions truncated with […]. Substantively sound CLOSE_SUPERSEDED once untruncated text is verified. |
| TASK-VOI-003 → VOI-004 | BLOCKED_SOURCE | NO | 1:P 2:P 3:U 4:P 5:F 6:N/A 7:F 8:N/A 9:P 10:P 11:P 12:P | Closure & forget coverage-condition text truncated with […]; mandatory forget AC is absent from TASK-VOI-004-R1. |
| TASK-WF-006-R1 | BLOCKED_SOURCE | NO | 1:P 2:U 3:U 4:U 5:F 6:F 7:U 8:F 9:U 10:U 11:P 12:P | Truncated […] table row only — no full AC set, target_host, live_proof_route, sizing, or 5-key contract. |
| TASK-UI-LIVING-001 | CLOSE_DEAD | NO | 1:P 2:P 3:P 4:P 5:N/A 6:N/A 7:P 8:N/A 9:P 10:P 11:P 12:P | Owner rejected maximalist UI; override CLOSE_SUPERSEDED → CLOSE_DEAD (do not point to demoted FALSE UI-MINIMAL-001 as verified successor). |
| TASK-UI-LIVING-002 | CLOSE_DEAD | NO | 1:P 2:P 3:P 4:P 5:N/A 6:N/A 7:P 8:N/A 9:P 10:P 11:P 12:P | Owner rejected Round 2 laggy UI; override CLOSE_SUPERSEDED → CLOSE_DEAD (same ruling; track UI-MINIMAL-001 remediation in Batch 2). |

## Exact field-level required modifications

### For the 5 REVISE recreations

- **TASK-VOI-004-R1:** (a) Attach the actual merged implementation code path & commit SHA on FRIDAY-Server before pool entry; (b) add AC-05 — Forget-then-recall negative control (closing TASK-VOI-003's coverage condition: remember fact → forget → recall returns honest not-found); (c) add safety_constraints & rollback_plan specifying how the primary voice failure is triggered safely on FRIDAY-Server without disrupting other calls and restored cleanly.
- **TASK-VOI-005-R1:** (a) Delete AC-04 (cooldown) and remove "cooldown/keeper" from Claim/evidence notes so it stops contradicting its own scoping note (cooldown belongs strictly to TASK-REL-010); (b) add safety_constraints & rollback_plan for AC-02/AC-03 requiring an isolated/request-scoped candidate list (or atomic .env backup + restore) so live Groq serving is never broken; (c) attach the deployed key-resolver file path & SHA on FRIDAY-Server.
- **TASK-FRD-017-R1:** (a) Add cleanup_procedure: hard-delete all synthetic Memora probe facts on Oracle Server 1:8002 and assert GET-after-404; (b) add affected_hosts: [FRIDAY-Server, Oracle Server 1] and pin entrypoint: POST /api/chat on FRIDAY-Server:10000; (c) specify the deterministic phrasing/fixture that guarantees a primary miss before the subject-shaped retry runs.
- **TASK-VOI-009-R1:** (a) Add safety_constraints & rollback_plan specifying a reversible/request-scoped Gemini outage simulation on FRIDAY-Server (never globally breaking production voice without an announced window and verified post-probe restoration); (b) pin entrypoint: FRIDAY/voice/server.py + LiveKit call trigger and deployed config SHA.
- **TASK-WEB-002-R1:** (a) Replace "within the documented performance budget" in AC-01 with a concrete numeric threshold (e.g., LCP/load < Xs from the actual repo budget file, naming the file); (b) pin the actual production URL, Oracle Server 2 Caddy ingress, and FRIDAY-Server voice backend (affected_hosts: [FRIDAY-Server, Oracle Server 2]); (c) add console_errors == 0 to AC-01 and clean session-close confirmation to AC-03.

## To unblock the 5 truncated/underspecified BLOCKED_SOURCE items

Export the untruncated text of Part 2 from ChatGPT's chat (zero […] ellipses) for FRD-CERT-B1B-01, VOI-CERT-B1B-02, WEB-001, VOI-003, and WF-006-R1. Split FRD-CERT-B1B-01 into two 4–5h certification tasks (<= 6h each); split or trim VOI-CERT-B1B-02 to <= 6h (decoupling owner-wait V1-AC-04). Draft a full 3–7 AC spec + target_host + live_proof_route + 5-key contract for TASK-WF-006-R1.

## Application record

- Applied to UNIVERSAL_TASKS.yaml `sections.batch_1b_friday_voice` 2026-12-03 ~21:0x IST (see the `gemini_gate` block on each of the 13 gated records and the section `design_pass.gate` block).
- 0 items released to READY_FOR_POOL. 2 CLOSE_DEAD (UI-LIVING-001, UI-LIVING-002 — the design's CLOSE_SUPERSEDED into demoted TASK-UI-MINIMAL-001 was overridden by the gate). 5 REVISION_REQUIRED. 6 BLOCKED_SOURCE (LAP-001 laptop dependency + 5 truncation/underspecification blocks).
- The 19 certify member records (TASK-REL-010-R1, TASK-REL-012-R1, TASK-REL-025-R1, TASK-REL-027-R1, TASK-REL-029-R1, TASK-REL-039-R1, TASK-REL-040-R1, TASK-REL-041-R1, TASK-REL-044-R1, TASK-FRD-006-R1, TASK-FRD-014-R1, TASK-FRD-021-R1, TASK-UI-FONTS-001-R1, TASK-VOICE-ROOM-001-R1, TASK-VOICE-DISPATCH-001-R1, TASK-VOI-006-R1, TASK-VOI-007-R1, TASK-VOI-008-R1, TASK-FRD-015-R1) were NOT individually gated — the gate gated only the two group containers (FRD-CERT-B1B-01, VOI-CERT-B1B-02), both BLOCKED_SOURCE. The members keep design_status DESIGNED_PENDING_GEMINI_GATE until the groups are unblocked, split, and re-gated.
