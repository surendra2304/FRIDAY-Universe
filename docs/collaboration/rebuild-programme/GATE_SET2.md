# GATE — SET 2 CANONICAL DESIGNS (Gemini quality gate)

- **Gate reviewer:** Gemini (lane unrecorded in the surviving record — state that plainly: the coordinator's session record of this gate does not name the Gemini lane that delivered it)
- **Delivered:** ~20:00 IST 2026-12-03
- **Sources:** SET2_DESIGNS.md + TASK-STANDARD-v1.md (v1.1 amendments)
- **Status:** GATE_DELIVERED_PENDING_APPLICATION (applied 2026-12-03 ~21:40 IST; see UNIVERSAL_TASKS.yaml `set2_canonical_designs`)
- **Headline:** 6 APPROVE / 5 REVISE / 3 BLOCKED_SOURCE / 1 CLOSE_SUPERSEDED (15 items)

## PROVENANCE CAVEAT — READ FIRST

The verbatim Gemini reply file for this gate could NOT be located in the subagent-output store (searched by ID, by distinctive strings, and by timestamp; the a4739950 files are the TASK-STANDARD creation, fa4575dc is the Set 2 DESIGNS delivery, and no ~20:00 file carries the gate). The gate below is transcribed from the coordinator's own session record of Gemini's delivery. It is accurate in substance (verdicts, counts, and edit directions) but the exact field-level wording is the coordinator's record, not a byte-verbatim copy. The 5 REVISE items go to Gemini for confirmation before release (double-review rule) — that confirmation pass is the check on any transcription drift in the edit directions.

## VERIFICATION AGAINST SET2_DESIGNS.md (by the filing agent, 2026-12-03 ~21:40 IST)

Every verdict below was checked against the filed designs before application. No contradiction found; findings:

- All 15 task IDs in the gate are present in SET2_DESIGNS.md with matching titles, sizes and tiers as designed.
- §18 arithmetic typo CONFIRMED: the designs register says "M: 12 tasks, 59 hours". Summing the 12 M tasks from the register (MEM-01 5h, MEM-03 5h, MEM-04 4h, SEN-01 4h, SEN-02 5h, INF-01 4h, INF-02 5h, COR-01 5h, STR-01 4h, STR-02 5h, STR-03 5h, OBS-004 5h) = 56h. Total 3h (S) + 56h (M) + 16h (L) = 75h. The gate's correction (56h, total 75h) is arithmetically correct.
- Tier corrections CONFIRMED as corrections: MEM-CANON-01, INF-CANON-01, INF-CANON-02 and INF-CANON-03 are filed P0_SCOREBOARD in the designs register; the gate re-tiers all four to P1_UNIVERSE.
- Host discrepancy CONFIRMED: SET2_DESIGNS.md Flag (a) records Sentinel/Cortex units masked/inactive on Oracle Server 2 despite HTTP 200 endpoints; the gate's ruling (a) resolves it as a mapping note (S1 live, S2 = Caddy ingress).
- STR-CANON-01 STR-126 dependency CONFIRMED: the design itself states BLOCKED until TASK-STR-126 completes its gate and deployment requirements.
- COR-CANON-01 / P14-10 relation CONFIRMED: the design lists "Related task: TASK-P14-10".
- MEM-CANON-02 IntelX 503 blocker CONFIRMED: the design states "Current preflight blocker: IntelX HTTP 503".
- INF-CANON-01 framing note: the design frames the task as a ~9,000-token OUTPUT generation; the gate requires rewriting it as a ~9,000-token INPUT prompt crossing the 7,000-token Groq guard. Recorded as a refinement, not a contradiction — the REVISE edit governs.
- MEM-CANON-03 cleanup gap CONFIRMED: the design's proof route records promotion events but specifies no hard-delete of the synthetic lessons; the gate's REVISE edit adds it.
- SEN-CANON-01 AC-02 gap CONFIRMED: the design asserts "exactly one Telegram approval notification is delivered"; the gate's REVISE edit pins the assertion to HTTP 200 + dispatched:true + journal confirmation.

## PROGRAMME RULINGS

(a) Host discrepancy = mapping note only — S1 is live, S2 = Caddy ingress; pin Oracle Server 1 as target_host on board entry.
(b) §18 arithmetic typo in the designs register: 12 M tasks = 56h not 59h; total 75h.
(c) Tier corrections: MEM-CANON-01 + INF-CANON-01/02/03 → P1_UNIVERSE (filed as P0_SCOREBOARD in the designs register).
(d) On board entry normalize target_host enum + target_service + affected_hosts + claim_hub #3204.

Application note (filing agent): ruling (a) is applied as — every record's target_host is normalized to a strict-enum value with the service/port detail moved to target_service and the full host set to affected_hosts. For TASK-MEM-CANON-02 (a multi-host route: FRIDAY-Server → Oracle Server 1 → IntelX-Server) target_host is pinned to Oracle Server 1 per the ruling's literal instruction, with the full route preserved in target_service, affected_hosts [FRIDAY-Server, Oracle Server 1, IntelX-Server], and the existing live_proof_route. If the gate intended a different host for that record, correct it at the REVISE-confirmation pass.

## VERDICTS

### APPROVE — release after normalization (6)

- TASK-MEM-CANON-01 (M 5h, live_service, Oracle Server 1, P1_UNIVERSE)
- TASK-SEN-CANON-02 (M 5h, live_service, Oracle Server 1, P1_UNIVERSE)
- TASK-INF-CANON-02 (M 5h, live_service, FRIDAY-Server, P1_UNIVERSE)
- TASK-INF-CANON-03 (S 3h, live_service, FRIDAY-Server, P1_UNIVERSE)
- TASK-STR-CANON-02 (M 5h, live_service, Stratex-Server, P0_SCOREBOARD)
- TASK-OBS-004 (M 5h, live_service, Oracle Server 1, P1_UNIVERSE)

Entry notes (apply on entry):
- TASK-SEN-CANON-02 — rm disposable invalid manifest fixture.
- TASK-STR-CANON-02 — 60s-poll idle-window check, decl_0044 untouched.
- TASK-OBS-004 — fixture cleanup.

### REVISE — exact edits (5)

- **TASK-MEM-CANON-03:** add cleanup — hard-delete the 3 synthetic lessons, GET-after-404 on S1:8002.
- **TASK-MEM-CANON-04:** add cleanup of the synthetic universal record; name a concrete downstream consumer (e.g. FRIDAY-Server:10000 /api/chat).
- **TASK-SEN-CANON-01:** add cleanup — deny/cancel the synthetic canary, queue to baseline; AC-02 Telegram assertion → HTTP 200 + dispatched:true + journal confirmation.
- **TASK-INF-CANON-01:** rewrite to a ~9,000-token INPUT prompt crossing the 7,000-token Groq guard → Gemini route; assert finish_reason stop + token counts.
- **TASK-OBS-001:** add cleanup — remove canary units, zero leftover artifacts/alerts.

All 5 go to Gemini for confirmation before release (double-review rule) — confirmation owed, not done by this filing.

### CLOSE_SUPERSEDED (1)

- **TASK-COR-CANON-01** → duplicates exempt TASK-P14-10.

### BLOCKED_SOURCE — stay blocked (3)

- **TASK-MEM-CANON-02:** IntelX:8005 503; add synthetic-memory cleanup before release.
- **TASK-STR-CANON-01:** until STR-126 verified; scope = post-cutover zero-drift.
- **TASK-STR-CANON-03:** until decl_0044 deploy/allowlist parity + stale-book cleanup + STR-126 + :8003 responsive; add 0.1%/2% risk read-back.

## GATE OUTCOME APPLIED

- 6 records READY_FOR_POOL, claimable now (hub release post on #3204 — see UNIVERSAL_TASKS.yaml section status for the comment ID).
- 5 records REVISION_REQUIRED, not claimable until revised and Gemini-confirmed.
- 3 records BLOCKED_SOURCE, not claimable until their blockers clear.
- 1 record CLOSE_SUPERSEDED (TASK-COR-CANON-01, duplicate_of TASK-P14-10).
