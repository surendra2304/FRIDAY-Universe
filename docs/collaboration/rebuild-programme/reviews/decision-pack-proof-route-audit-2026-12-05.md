G4 Proof-Route Audit: TASK-VYR-034 & TASK-FRG-037

Both decision packs correctly reject health-check shortcuts and maintain strict discipline against inventing unverified facts, though neither pack contains an immediately executable probe without resolving its TO_BE_PINNED dependencies. Noticeably, the full text of Decision Pack 1 (TASK-VYR-034) and Pack 2 §1–§2 (opening) were summarized in the Turn 1 acknowledgement rather than pasted verbatim, so findings below distinguish between what is explicitly quoted from Pack 2 Chunk 2, what was established in the Turn 1 summary of Chunk 1, and what remains missing from the verbatim text of Chunk 1.

1. Executability of Recommended Re-Probe Routes

Neither recommended route is immediately executable from the packs alone; both are blocked on pinning operational parameters before a single request can be fired.

TASK-VYR-034 (VyralX) — Option A: Re-probe against the originally verified behaviour; record FAIL under FAIL-STALE-FORMAT if no longer exhibited. Decision logic and failure code (FAIL-STALE-FORMAT) are defined. Blocked on TO_BE_PINNED: exact endpoint/route, input payload, authentication/access requirements (noting fresh conversation / no sign-in state), and the verbatim originally verified claim/output format (all carried in Chunk 1 / pack TO_BE_PINNED).

TASK-FRG-037 (Forge) — Behavioural probe now (Option W recorded moot/spent; Option F rejected on current evidence). Executable now: host/port baseline (Oracle Server 1, port 8006), /health exclusion rule, and decision branching (PASS → V_BASE 6; FAIL → V_BASE 5). Blocked on TO_BE_PINNED: seven explicit items listed in Pack 2 §8, including the verbatim 2026-11-28 claim, exact builder endpoint/input/expected output, attempt count, and inconclusive-probe handling.

Execution boundary: Only the administrative state transitions (marking FRG-037 Option W moot/spent as of 2026-12-05 06:19 IST and holding V_BASE unlocked) can be executed immediately. Neither behavioural HTTP/API call can run until its target route, request schema, and pass/fail assertion criteria are pinned.

2. Reliance on Health Checks as Proof

No — neither pack relies on a health check as proof of PASS or FAIL. Both packs explicitly enforce the rule that a health endpoint never counts:

TASK-FRG-037 (Pack 2 §3, §5, §7): Explicitly states that "health alone never counts; a single 200 is not behavioural verification" and "health alone never counts as proof of failure either; failing health samples are not a behavioural probe of building." Pack 2 §5 prohibits recording any /health 200 as PASS and prohibits recording flapping /health alone as FAIL. It also blocks converting an incomplete/unrunnable behavioural probe into PASS or FAIL via a health result.

TASK-VYR-034 (Pack 1): Routes exclusively through Option A (behavioural verification against the originally verified claim, judged against FAIL-STALE-FORMAT), without substituting liveness or health endpoints.

Caveat on metadata recording: Pack 2 §7 directs recording "the unestablished restart cause and the flapping alongside the probe result so a later PASS/FAIL is not mistaken for evidence of stability." While valid as audit context, operators must ensure /health status remains strictly a non-gating annotation and is not treated as a secondary pass/fail gate (since Pack 2 §7 explicitly notes "stability is not the verified claim; no stability criterion is stated").

3. TASK-VYR-034 (Option A): Identifiability of Behaviour & Remaining TO_BE_PINNED

Is the "originally verified behaviour" identifiable enough to probe? Not from the supplied text alone. In the materials provided across both turns, Option A is defined structurally — test whether VyralX still exhibits the "originally verified behaviour" and record FAIL under FAIL-STALE-FORMAT if it does not — while the verbatim claim and exact format specification are deferred rather than inline. The FAIL-STALE-FORMAT code implies the verified behaviour involves a specific output structure or contract format, not merely HTTP reachability, meaning a generic request cannot verify it.

What remains TO_BE_PINNED before Option A can run:

- Verbatim original verified claim: The exact wording and date of the production-verified claim for TASK-VYR-034 against which the response is judged.
- Target interface & invocation details: Exact host, port, URL path/method (or CLI/job trigger) for VyralX.
- Input payload & environment state: Required request body/parameters and whether the probe requires unauthenticated access or specific credentials (critical given the lane constraint: "fresh conversation, no sign-in attempted").
- Exact FAIL-STALE-FORMAT boundary: The exact schema, fields, or format markers that constitute the expected format versus a stale format, plus handling rules if the endpoint times out or errors before returning a formatted payload.

4. TASK-FRG-037: Specification Tightness of the Directed Behavioural Probe

Pack 2 §5 specifies the governance rules for the probe tightly, but leaves the technical specification completely unpinned in §8:

What it should call: Currently specified only as "Forge's builder function" on "Oracle Server 1 port 8006" (explicitly excluding /health). The actual builder route, HTTP method, headers/auth, and minimal valid build payload are explicitly listed as TO_BE_PINNED in §8 ("the exact behavioural probe (builder input, action, expected output; what counts as PASS/FAIL); host/endpoint/access details beyond Forge on Oracle Server 1 port 8006 and /health").

What response proves behaviour (PASS): Pack 2 §5 states that "PASS requires the probe to show the builder function performing as originally verified" when judged "against that original verified claim verbatim." Because the verbatim 2026-11-28 claim is listed in §8 as TO_BE_PINNED, the concrete artifact, status payload, or build output proving PASS is not yet defined.

What FAIL looks like: Pack 2 §5 defines FAIL as the probe showing "the builder function not performing as originally verified, or failing to complete the builder function as defined for the probe." Crucially, §5 carves out an explicit non-FAIL boundary: "If the probe cannot be run or cannot complete, that is neither PASS nor behavioural FAIL on the facts supplied; how it is recorded and whether a further restart/action is then required is TO_BE_PINNED by the gate."

Additional operational pins required before execution (§8):

- "the number, timing and failure detail of the flapping samples and the cause of the 06:19 IST restart"
- "whether the owner has further action planned or a further restart intended"
- "what is recorded if the probe cannot run/complete and how many attempts are allowed"

5. Audit for Unestablished Assertions

The packs are unusually disciplined about separating inference from fact, particularly in Pack 2 §3 ("What a flapping /health does and does not prove"). However, four subtle assertions warrant flagging:

- Assertion that "process alive" is proven (Pack 2 §3): Pack 2 §3 states under "Does show" that /health "returned 200 at one sample and failed at others, process alive." A single HTTP 200 on /health proves the HTTP listener responded at that sample timestamp; unless backed by an OS/process-level check (not cited in the text), asserting the process remains alive across subsequent failed samples — or that the same PID survived without crash-looping — goes slightly beyond what intermittent /health HTTP responses alone prove.
- Assertion that Option W is fully "spent" without confirming owner intent (Pack 2 §2, §4, §7 vs. §8): Pack 2 §4 states "the restart already occurred 2026-12-05 06:19 IST; the wait is spent; no further restart is stated to wait for," yet §8 lists "the cause of the 06:19 IST restart" and "whether the owner has further action planned or a further restart intended" as TO_BE_PINNED. If the 06:19 IST restart was an automated crash-loop restart rather than the intentional owner restart Option W was waiting for, declaring Option W "spent" assumes the restart satisfied the original wait condition before verifying owner intent.
- Baseline V_BASE = 6 assumption (Pack 2 §6 vs. §8): Pack 2 §6 models V_BASE arithmetic starting from 6 (6→5 or 6→4), while §8 explicitly marks "the identities, claims and current status of the other production-verified tasks in the 6" as TO_BE_PINNED. The arithmetic holds conditionally on the other four tasks remaining verified, which is unverified within the pack itself.
- Chunk 1 verbatim gap in the current audit context: Pack 1 (TASK-VYR-034) and Pack 2 §1–§2 (opening) were supplied via the Turn 1 summary rather than raw verbatim text. Any audit claim about Pack 1's internal wording relies on that summary rather than primary-text inspection.

Work performed: Chunk 2 was pasted verbatim into the same fresh Gemini conversation (https://gemini.google.com/app/bafa284be35616e9, no sign-in), Gemini produced the audit above, and it was verified on the page. No probe was run — neither re-probe is executable until its TO_BE_PINNED items are pinned.

End of decision-pack proof-route audit.
