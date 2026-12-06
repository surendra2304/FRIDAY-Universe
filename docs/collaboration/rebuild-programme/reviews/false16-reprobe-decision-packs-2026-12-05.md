RE-PROBE DECISION PACKS — G5 LANE (STALENESS AUDIT DESIGN)
TASK-VYR-034 and TASK-FRG-037
Date of packs: 2026-12-05

Scope and governing rules for both packs
- These packs are drafted solely from the facts supplied in the assignment. Anything not stated in those facts is marked TO_BE_PINNED below and is not assumed, inferred as a value, or treated as established.
- A health check alone never counts as proof, under any option, in either pack.
- V_BASE locks only when all 6 production-verified tasks are PASS or FAIL. Until both gated re-probes below are decided and recorded as PASS or FAIL, V_BASE does not lock.
- The starting URL opened to a signed-out Gemini home page; it supplied no additional task facts, and no facts have been taken from it.

---

DECISION PACK 1 — TASK-VYR-034 (VyralX)

1. Facts as stated
- TASK-VYR-034 is one of the 6 production-verified tasks of record.
- It was verified under the RETIRED VyralX publishing format, described as the pre-subtitle format.
- The current production format is the subtitle-only Shorts lane, ordered 2026-12-03.
- Its staleness re-probe is BLOCKED on this gate decision. No re-probe outcome for TASK-VYR-034 has been recorded in the facts supplied.

2. The options
- Option A — Judge the live behaviour against the ORIGINALLY VERIFIED behaviour. If production no longer exhibits it, the outcome is FAIL under FAIL-STALE-FORMAT and the task leaves the count.
- Option B — Judge the live behaviour against the CURRENT production format. In that case, the probe no longer re-verifies the original claim, and the specification's no-partial-PASS and verbatim-claim rules bear on whether that can count as a PASS at all.

3. Evidence for and against each option

Option A — for:
- It preserves the meaning of a staleness re-probe: it re-verifies the claim that was originally verified, verbatim, against live production.
- It keeps the 6 tasks comparable: every task is judged against what it was verified to do, not against a later replacement for it.
- It gives a clean, auditable outcome: the original behaviour is either exhibited in production or it is not.
- It is consistent with the no-partial-PASS and verbatim-claim rules as stated: a claim is not passed in part, and it is not passed by substituting a different claim.

Option A — against:
- It can record a FAIL for an intentional format change, not for a regression or breakage. The change to the subtitle-only Shorts lane was ordered, so a FAIL under FAIL-STALE-FORMAT would describe staleness of the verified format, not necessarily a failure of current production to work as currently intended.
- It does not, by itself, answer whether current production is working correctly in its current format; that is a different question from whether the original claim still holds.
- If the intent of the audit were to confirm current production health, Option A would be the wrong comparator. That intent is not stated in the facts supplied, so it cannot be assumed.

Option B — for:
- It judges production as it is now, against the format currently in production.
- It avoids penalising an ordered, intentional change of format as if it were a defect.
- It could, in principle, show that the current subtitle-only Shorts lane is functioning, which Option A does not test.

Option B — against:
- By the facts as stated, it no longer re-verifies the original claim. A PASS recorded under Option B would therefore not be a re-verification of TASK-VYR-034 as originally verified.
- The specification's no-partial-PASS and verbatim-claim rules bear directly on this point: it is not established in the facts supplied that a PASS against a different, current-format claim can count as a PASS for the original task at all. Treating it as a PASS would risk counting a task that has not been re-verified.
- It breaks comparability with the other production-verified tasks and with V_BASE: the count would then mix tasks re-verified against their original claims with a task passed against a replacement claim.
- It leaves the original claim's status unresolved. If the original behaviour is gone, recording a PASS under Option B would conceal that staleness rather than record it.

4. Consequence of each option for V_BASE and the production-verified count
- Under Option A: the re-probe is run against the originally verified behaviour. If that behaviour is still exhibited, TASK-VYR-034 can remain PASS and V_BASE remains 6 on this task. If it is not exhibited, the outcome is FAIL under FAIL-STALE-FORMAT, TASK-VYR-034 leaves the count, and V_BASE falls from 6 to 5 on this task alone. Option A does not by itself predetermine that outcome; the probe has not yet been run, and the facts supplied do not state the probe result.
- Under Option B: the consequence for V_BASE is not determinable from the facts supplied. If a current-format probe passed and that PASS were allowed to count for TASK-VYR-034, V_BASE would remain 6 on this task. If the no-partial-PASS and verbatim-claim rules mean it cannot count as a PASS for the original task, then a current-format pass would not keep TASK-VYR-034 in the count, and the correct recording for the original task under those rules is TO_BE_PINNED by the gate. A current-format FAIL would likewise not, without a gate ruling, be a FAIL of the original claim. Option B therefore cannot be used to lock V_BASE until the gate first rules on what, if anything, a current-format result counts as for the original task.
- Combined effect: a single FAIL among the 6 tasks moves V_BASE from 6 to 5; if both TASK-VYR-034 and TASK-FRG-037 were to FAIL, V_BASE would fall from 6 to 4. V_BASE does not lock while either task remains undecided or unrecorded.

5. Recommendation — Adopt Option A
Recommendation: Record the gate decision as Option A, and run the staleness re-probe for TASK-VYR-034 against the originally verified behaviour.
Reasoning:
- A staleness audit exists to test whether a verified claim is still true in production. Changing the comparator to the current format changes the claim being tested, so the result would no longer be a re-probe of TASK-VYR-034.
- The facts supplied expressly raise the no-partial-PASS and verbatim-claim rules against Option B. No ruling in the facts supplied resolves those rules in Option B's favour, so Option B cannot safely support a PASS that keeps the task in V_BASE.
- Option A is the only option that produces a determinate PASS or FAIL for the original task, which is what V_BASE requires in order to lock. A FAIL under FAIL-STALE-FORMAT, if that is the probe result, is an honest audit outcome for a retired format; it should not be avoided by redefining the test.
- This does not preclude a separate, separately recorded assessment of the current subtitle-only Shorts lane. Such an assessment, if wanted, would be a new verification against a new claim, not a re-probe PASS for TASK-VYR-034. Whether such a new verification is wanted, and what claim it would verify, is TO_BE_PINNED.

6. What would settle TASK-VYR-034 under Option A
- Run the re-probe against the originally verified behaviour, verbatim. If live production exhibits that behaviour, record PASS. If it does not, record FAIL under FAIL-STALE-FORMAT and remove TASK-VYR-034 from the production-verified count, moving V_BASE from 6 to 5 on this task alone.
- Do not record a PASS on the basis of current-format behaviour, partial exhibition of the original behaviour, or a health check.

7. TO_BE_PINNED — TASK-VYR-034
- The verbatim text of the originally verified claim for TASK-VYR-034.
- The specification of the retired pre-subtitle format, and the specification of the current subtitle-only Shorts lane beyond the fact that it was ordered 2026-12-03.
- Who ordered the format change, and any stated reason for it.
- The exact re-probe steps, inputs, and expected outputs for the original behaviour.
- The full text and scope of the no-partial-PASS and verbatim-claim rules.
- Any ruling, if Option B were ever adopted, on what a current-format result would count as for the original task.
- The identities, claims, and current status of the other production-verified tasks in the count of 6.

---

DECISION PACK 2 — TASK-FRG-037 (Forge)

1. Facts as stated
- TASK-FRG-037 (Forge) was production-verified 2026-11-28.
- Forge is the builder agent on Oracle Server 1, port 8006.
- Its re-probe was framed as: Option W — wait for an owner restart of Forge before probing; Option F — record the re-probe as FAIL.
- NEW FACT that changes the framing: Forge was restarted on 2026-12-05 at 06:19 IST (cause unestablished) and its /health now FLAPS — 200 at one sample, failing at others, process alive.
- No behavioural probe result for TASK-FRG-037 has been recorded in the facts supplied.

2. Reassessment: is Option W now moot?
Yes. Option W is now moot as a precondition.
- Option W was to wait for an owner restart before probing. That restart has now occurred, on 2026-12-05 at 06:19 IST. Waiting for an event that has already happened cannot be a further precondition for probing.
- The cause of the restart is unestablished in the facts supplied, and no owner action is stated to be still outstanding. No further wait is justified on the basis of Option W as originally framed.
- This does not mean the re-probe is now straightforward. The restart did not produce a stable, passing service: /health now flaps. The mooting of Option W removes the reason to wait; it does not remove the need for a behavioural probe, and it does not by itself justify a FAIL.

3. What a flapping /health does and does not prove
What it does show:
- That the /health endpoint was reachable and returned 200 at one sample, and failed at other samples, with the process alive. That is evidence of intermittency or instability in the health endpoint's responses across the samples taken.
- That the restart at 06:19 IST on 2026-12-05 did not, on the evidence supplied, leave /health consistently passing.

What it does not prove:
- It does not prove that Forge's builder behaviour passes. A health check alone never counts as proof, and a single 200 sample is not a behavioural verification.
- It does not prove that Forge's builder behaviour fails. A health check alone never counts as proof of failure either, and failing health samples are not a behavioural probe of building.
- It does not prove why /health is flapping, what is failing, whether the builder function is affected, or whether a behavioural probe would succeed or fail. The number and timing of the health samples, the nature of the failures, and any error detail are TO_BE_PINNED.
- It does not establish that the process being alive is the same as Forge being able to perform its builder function. Liveness and builder behaviour are different things, and only a behavioural probe can settle the latter.

4. The options, reassessed

Option W — wait for an owner restart before probing
- For, as originally framed: it avoided probing a service known to need a restart, and avoided recording a FAIL that a restart might have prevented.
- Against, now: the restart has already occurred on 2026-12-05 at 06:19 IST, so the wait it proposed is spent. There is no stated further restart to wait for, and no stated owner instruction to wait again. Continuing to wait under Option W would leave TASK-FRG-037 undecided and would prevent V_BASE from locking, without a stated event to wait for.

Option F — record the re-probe as FAIL
- For: /health is flapping after a restart, which suggests the service is not reliably up; recording FAIL would close the task, allow V_BASE to move, and reflect that the service is not in a stable verified state.
- Against: no behavioural probe has been recorded. A FAIL must be a FAIL of the verified builder behaviour, not a FAIL of a health endpoint. Health alone never counts as proof, so flapping /health, a single 200, and a live process together do not establish that the builder function fails. Recording FAIL now would conflate liveness with builder behaviour, would be premature if the builder function in fact still works, and would be difficult to distinguish in the record from a genuine behavioural failure. The cause of the restart and of the flapping is also unestablished, so a FAIL now would not be an explained FAIL.

Revised path — proceed to a behavioural probe now (Option W spent; Option F not yet justified)
- This is not a new fact; it is the consequence of the reassessment above. The restart has happened, so the barrier that Option W imposed is gone, and the evidence available does not yet justify Option F.
- For: it tests the thing that was actually verified on 2026-11-28 — Forge's builder behaviour — rather than its health endpoint. It can settle TASK-FRG-037 either way on evidence, which neither waiting nor a health-based FAIL can do.
- Against: a behavioural probe may itself be affected by the same instability that makes /health flap, and may therefore be inconclusive on a single attempt. That risk is a reason to define, in advance, what counts as a behavioural PASS or FAIL, and what happens if the probe cannot complete — those definitions are TO_BE_PINNED, and are not to be invented in this pack. It is not a reason to return to waiting, or to record a FAIL without a behavioural result.

5. What behavioural probe would settle FRG-037 either way
- The probe must exercise Forge's builder function as originally verified on 2026-11-28, and judge the result against that original verified claim, verbatim.
- A PASS would require the behavioural probe to show the builder function performing as originally verified. A health result, including any 200 from /health, would not be sufficient for a PASS, and must not be recorded as one.
- A FAIL would require the behavioural probe to show the builder function not performing as originally verified, or to fail to complete the builder function in the way defined for the probe. Flapping /health alone would not be sufficient for a FAIL, and must not be recorded as one.
- If the behavioural probe cannot be run or cannot complete, that outcome is neither a PASS nor a behavioural FAIL on the facts supplied; how it is to be recorded, and whether a further restart or other action is then required, is TO_BE_PINNED by the gate. It must not be converted into a PASS or a FAIL by treating a health result as a substitute.

6. Consequence of each option for V_BASE and the production-verified count
- Under the revised path (probe now): if the behavioural probe passes, TASK-FRG-037 remains PASS and V_BASE remains 6 on this task. If the behavioural probe fails as defined above, TASK-FRG-037 is recorded FAIL, leaves the count, and V_BASE falls from 6 to 5 on this task alone.
- Under Option F as originally framed (record FAIL now, without a behavioural probe): V_BASE would fall from 6 to 5 on this task alone, but that FAIL would not be supported by a behavioural result, for the reasons in section 4.
- Under Option W continued (wait further): TASK-FRG-037 would remain undecided, the production-verified count would remain unresolved for this task, and V_BASE would not lock, because V_BASE locks only when all 6 tasks are PASS or FAIL.
- Combined effect: a single FAIL among the 6 tasks moves V_BASE from 6 to 5; if both TASK-FRG-037 and TASK-VYR-034 were to FAIL, V_BASE would fall from 6 to 4. V_BASE does not lock while either task remains undecided or unrecorded.

7. Recommendation — Probe now; do not wait further and do not record FAIL on health alone
Recommendation: Record Option W as moot/spent following the restart on 2026-12-05 at 06:19 IST; do not adopt Option F on the current evidence; proceed to the behavioural re-probe of Forge's builder function now.
Reasoning:
- The only stated reason to wait — an owner restart — has already occurred. Further waiting has no stated trigger and would keep V_BASE unlocked indefinitely.
- The only stated evidence against Forge since the restart is a flapping /health endpoint. Health alone never counts as proof, so that evidence cannot support either a PASS or a FAIL. Recording a FAIL on it would misrecord the reason for failure and would close a task that may still perform its builder function.
- A behavioural probe is the only route supplied that can settle TASK-FRG-037 either way on the terms on which it was verified. Proceeding to it now is therefore the least-assumptive, most auditable course, and it preserves the possibility of either a justified PASS or a justified FAIL.
- The restart's cause is unestablished and /health is flapping; both facts should be recorded alongside the probe result, so that a later PASS or FAIL is not mistaken for evidence that the service is stable. Stability itself is not the verified claim, and no stability criterion is stated in the facts supplied.

8. TO_BE_PINNED — TASK-FRG-037
- The verbatim text of the claim production-verified for Forge on 2026-11-28.
- The exact behavioural probe for that claim: what builder input, action, and expected output are to be used, and what counts as PASS or FAIL.
- The host, endpoint, and access details for the probe beyond what is stated (Forge is the builder agent on Oracle Server 1, port 8006; /health is the health endpoint referred to in the facts). No host, URL, commit, or CI run is to be invented.
- The number, timing, and failure detail of the /health samples that showed flapping, and the cause of the restart on 2026-12-05 at 06:19 IST.
- Whether the owner has any further action planned, and whether any further restart is intended.
- What is to be recorded if the behavioural probe cannot be run or cannot complete, and how many probe attempts, if any, are to be allowed.
- The identities, claims, and current status of the other production-verified tasks in the count of 6.

---

Cross-pack summary
- TASK-VYR-034: adopt Option A — judge against the originally verified behaviour; FAIL under FAIL-STALE-FORMAT if that behaviour is no longer exhibited.
- TASK-FRG-037: Option W is moot following the 2026-12-05 06:19 IST restart; do not record FAIL on flapping /health alone; proceed to a behavioural probe of the builder function now.
- Until both re-probes are recorded as PASS or FAIL, V_BASE does not lock. One FAIL moves V_BASE from 6 to 5; two FAILs move it from 6 to 4.
End of VYR-034 / FRG-037 decision packs.
