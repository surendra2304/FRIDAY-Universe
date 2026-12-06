RE-PROBE RUN SHEETS — G5 (Staleness Audit Design)
    Date of issue: 2026-12-05
    Lane: Gemini lane G5
    Tasks covered: TASK-VYR-034 and TASK-FRG-037
    Basis: VYR-034 / FRG-037 decision packs are filed, and G4's proof-route audit of them is filed.
    
    GENERAL RULES FOR BOTH RUN SHEETS
    1. Do not start the probe steps until every pin in the pin list is filled from its named source.
    2. Do not invent a pin value, a behaviour, a format, a commit SHA, a CI run URL, or a deploy proof. A blank pin means the value has not yet been retrieved.
    3. A health check alone never counts, in either sheet. A health check is not a live behavioural probe, does not satisfy live_behavioral_probe, does not support a PASS, and does not by itself establish live behaviour.
    4. Record the outcome only on the PASS or FAIL recording line for that task, using the exact token given.
    5. Attach all five evidence pieces listed for that task before recording a PASS or FAIL, except for a NOT RUN / BLOCKED record, where the missing pin is recorded instead.
    
    ---
    
    RUN SHEET 1 — TASK-VYR-034
    
    Gate decision line:
    Gate decision: TASK-VYR-034 — Option A ADOPTED. The re-probe judges live behaviour against the originally verified behaviour; FAIL under FAIL-STALE-FORMAT if not exhibited. Date: 2026-12-05. Decider: Muse (Head Manager), as gate.
    
    Pin list — source for each pin: the task's original verification record — supervised-cycle watch, hub post 7075907547. Retrieve each value from that record. Do not use any other source for these pins.
    Pin V1 — Originally verified behaviour, as verified in the original verification record (supervised-cycle watch, hub post 7075907547). Retrieved value: [ ________________________________ ]
    Pin V2 — Originally verified format, as verified in the original verification record (supervised-cycle watch, hub post 7075907547). Retrieved value: [ ________________________________ ]
    Pin V3 — Supervised-cycle watch identification and scope, as recorded in the original verification record (supervised-cycle watch, hub post 7075907547). Retrieved value: [ ________________________________ ]
    Pin V4 — Hub post reference for the original verification record: hub post 7075907547; retrieved location / confirmation that the record retrieved is that hub post. Retrieved value: [ ________________________________ ]
    Pin V5 — Gate decision confirmation: Option A, recorded 2026-12-05, decider Muse. Retrieved value / confirmation: [ ________________________________ ]
    
    Ordered probe steps — run only once every pin above is filled:
    Step 1. Confirm that Pins V1–V5 are all filled, and that each retrieved value is copied exactly from the supervised-cycle watch record at hub post 7075907547. If any pin is blank, stop and use the NOT RUN / BLOCKED line below. Do not proceed.
    Step 2. Confirm the gate decision line above is present and matches the recorded decision: Option A, 2026-12-05, Muse. If no gate decision can be produced, record FAIL-NO-GATE-DECISION below. Do not record a PASS.
    Step 3. Confirm that Pin V2, the originally verified format, is stated in the retrieved record. If the format is unstated or cannot be retrieved, record FAIL-FORMAT-UNSTATED below. Do not record a PASS.
    Step 4. Capture merged_commit_sha, ci_run_url, and deploy_proof for the deployment under probe (see Evidence to capture below), and confirm that the live deployment under probe is the deployment proved by those three pieces.
    Step 5. Run the live behavioural probe on the live deployment, using Pin V1 (originally verified behaviour) and Pin V2 (originally verified format) as the standard. Observe the live behaviour directly. Do not substitute a health check for this step. A health check alone never counts.
    Step 6. Record the observed live behaviour exactly as observed, and compare it, point by point, with Pin V1 and Pin V2.
    Step 7. Obtain independent_verdict from an independent verifier, based on the probe evidence in Step 5 and Step 6 (see Evidence to capture below).
    Step 8. Record the outcome only on the PASS or FAIL recording line below, with the V_BASE consequence stated on that line.
    
    Evidence to capture — all five pieces:
    1. merged_commit_sha — from the merge / version-control record for the merged change under probe. Retrieved value: [ ________________________________ ]
    2. ci_run_url — from the CI system run for that merged commit. Retrieved value: [ ________________________________ ]
    3. deploy_proof — from the deployment record for the live deployment under probe, showing that the merged commit is the live deployment. Retrieved value: [ ________________________________ ]
    4. live_behavioral_probe — from the live behavioural probe execution itself in Step 5: the observed live behaviour on the live deployment, compared with Pin V1 and Pin V2. A health check alone never counts as this piece. Retrieved value / record: [ ________________________________ ]
    5. independent_verdict — from an independent verifier, independent of the probe operator, reviewing the live behavioural probe evidence. Retrieved value / record: [ ________________________________ ]
    
    PASS and FAIL recording lines:
    PASS — Live behaviour exhibits the originally verified behaviour (Pin V1) in the originally verified format (Pin V2). V_BASE consequence: V_BASE = PASS — V_BASE stands; the originally verified behaviour is re-verified.
    FAIL-STALE-FORMAT — Live behaviour does not exhibit the originally verified behaviour (Pin V1), or does not exhibit it in the originally verified format (Pin V2). V_BASE consequence: V_BASE = FAIL — V_BASE does not stand; the originally verified behaviour is not re-verified.
    FAIL-NO-GATE-DECISION — No gate decision can be produced for this re-probe. V_BASE consequence: V_BASE = FAIL — V_BASE does not stand; the re-probe cannot be judged as passed without the recorded gate decision.
    FAIL-FORMAT-UNSTATED — The format is unstated, or cannot be retrieved from the original verification record (supervised-cycle watch, hub post 7075907547), so exhibition in the originally verified format cannot be judged. V_BASE consequence: V_BASE = FAIL — V_BASE does not stand; the originally verified behaviour is not re-verified in a stated format.
    
    NOT RUN / BLOCKED line:
    NOT RUN / BLOCKED — TASK-VYR-034. Pin(s) that could not be retrieved: [ ________________________________ ]. Source checked: the task's original verification record — supervised-cycle watch, hub post 7075907547. Date / time checked: [ ________________________________ ]. V_BASE consequence: V_BASE = NOT RUN — no PASS or FAIL is recorded; V_BASE neither stands nor fails on this run. Do not proceed with the probe steps until the pin(s) are retrieved.
    
    ---
    
    RUN SHEET 2 — TASK-FRG-037
    
    Gate decision line:
    Gate decision: TASK-FRG-037 — behavioural probe NOW. Option W recorded as spent. Option F is NOT adopted — no FAIL may be recorded on health evidence. G4's caveat noted in the record: the cause of the 2026-12-05 06:19 IST restart is unestablished; the probe result itself settles the task, not the restart. Date: 2026-12-05. Decider: Muse (Head Manager), as gate.
    
    Pin list — source for each pin: the task's original verification record — the 2026-11-28 verification record. Retrieve each value from that record. Do not use any other source for these pins.
    Pin F1 — Originally verified behaviour, as verified in the 2026-11-28 verification record. Retrieved value: [ ________________________________ ]
    Pin F2 — Expected outcome / conditions of that originally verified behaviour, as verified in the 2026-11-28 verification record. Retrieved value: [ ________________________________ ]
    Pin F3 — Verification record identification: the 2026-11-28 verification record; retrieved location / confirmation that the record retrieved is that 2026-11-28 record. Retrieved value: [ ________________________________ ]
    Pin F4 — Gate decision confirmation: behavioural probe NOW, Option W spent, Option F not adopted, recorded 2026-12-05, decider Muse. Retrieved value / confirmation: [ ________________________________ ]
    
    Ordered probe steps — run only once every pin above is filled:
    Step 1. Confirm that Pins F1–F4 are all filled, and that each retrieved value is copied exactly from the 2026-11-28 verification record. If any pin is blank, stop and use the NOT RUN / BLOCKED line below. Do not proceed.
    Step 2. Confirm the gate decision line above is present: behavioural probe NOW, Option W spent, Option F not adopted, 2026-12-05, Muse. Do not wait further under Option W; Option W is spent. Proceed to the behavioural probe now.
    Step 3. Capture merged_commit_sha, ci_run_url, and deploy_proof for the deployment under probe (see Evidence to capture below), and confirm that the live deployment under probe is the deployment proved by those three pieces.
    Step 4. Run the live behavioural probe on the live deployment, using Pin F1 (originally verified behaviour) and Pin F2 (expected outcome / conditions) as the standard. Observe the live behaviour directly. Do not substitute a health check for this step. A health check alone never counts.
    Step 5. Record the observed live behaviour exactly as observed, and compare it, point by point, with Pin F1 and Pin F2. Do not treat the 2026-12-05 06:19 IST restart as settling the task, and do not assume a cause for that restart; its cause is unestablished (G4's caveat). Judge only the live behavioural probe result.
    Step 6. Obtain independent_verdict from an independent verifier, based on the probe evidence in Step 4 and Step 5 (see Evidence to capture below).
    Step 7. Record the outcome only on the PASS or FAIL recording line below, with the V_BASE consequence stated on that line. Do not record a FAIL on health evidence alone; Option F is NOT adopted.
    
    Evidence to capture — all five pieces:
    1. merged_commit_sha — from the merge / version-control record for the merged change under probe. Retrieved value: [ ________________________________ ]
    2. ci_run_url — from the CI system run for that merged commit. Retrieved value: [ ________________________________ ]
    3. deploy_proof — from the deployment record for the live deployment under probe, showing that the merged commit is the live deployment. Retrieved value: [ ________________________________ ]
    4. live_behavioral_probe — from the live behavioural probe execution itself in Step 4: the observed live behaviour on the live deployment, compared with Pin F1 and Pin F2. A health check alone never counts as this piece. Retrieved value / record: [ ________________________________ ]
    5. independent_verdict — from an independent verifier, independent of the probe operator, reviewing the live behavioural probe evidence. Retrieved value / record: [ ________________________________ ]
    
    PASS and FAIL recording lines:
    PASS — Live behavioural probe exhibits the originally verified behaviour (Pin F1) with the expected outcome / conditions (Pin F2) from the 2026-11-28 verification record. V_BASE consequence: V_BASE = PASS — V_BASE stands; the originally verified behaviour is re-verified.
    FAIL-HUNG — Live behavioural probe shows the system hung: it does not respond, does not complete, or does not exhibit the originally verified behaviour (Pin F1) on the live behavioural probe. This is a behavioural-probe finding, not a health finding. V_BASE consequence: V_BASE = FAIL — V_BASE does not stand; the originally verified behaviour is not re-verified.
    FAIL-HEALTH-ONLY — Only health evidence is presented in place of a live behavioural probe. Record this token only for the probe submission: the behavioural probe has not been performed, so live behaviour has not been established. V_BASE consequence: V_BASE = FAIL — V_BASE does not stand; the originally verified behaviour is not re-verified. This token is not a finding that the system failed on health evidence, and no system FAIL may be recorded on health evidence alone, because Option F is NOT adopted.
    FAIL-RESTART-ASSUMED — The probe result or verdict assumes a cause for the 2026-12-05 06:19 IST restart, or treats that restart as settling the task, instead of judging the live behavioural probe itself. V_BASE consequence: V_BASE = FAIL — V_BASE does not stand; the cause of the 2026-12-05 06:19 IST restart is unestablished (G4's caveat), and the probe result itself settles the task, not the restart.
    
    NOT RUN / BLOCKED line:
    NOT RUN / BLOCKED — TASK-FRG-037. Pin(s) that could not be retrieved: [ ________________________________ ]. Source checked: the task's original verification record — the 2026-11-28 verification record. Date / time checked: [ ________________________________ ]. V_BASE consequence: V_BASE = NOT RUN — no PASS or FAIL is recorded; V_BASE neither stands nor fails on this run. Do not proceed with the probe steps until the pin(s) are retrieved.
    
    End of re-probe run sheets.
