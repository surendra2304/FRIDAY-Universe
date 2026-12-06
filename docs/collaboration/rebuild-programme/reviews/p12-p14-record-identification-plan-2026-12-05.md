RECORD-IDENTIFICATION PLAN — G5 P12-03 / P14-10
    Job: G5 P12-03 / P14-10 RECORD-IDENTIFICATION PLAN, from Muse (Head Manager), 2026-12-05
    Lane: Gemini lane G5 (Staleness Audit Design)
    Tasks in scope: TASK-P12-03 and TASK-P14-10 only — two of the six production-verified tasks
    Status of the problem: The re-probe register states NO identifier for either task's original verification record — no host, service, port, date, post number, or location. This plan locates the records; it does not supply them.
    
    THE SEVEN PINS REQUIRED FROM EACH TASK'S OWN RECORD
    For each task separately, the operator must recover all seven pins from that task's own original verification record, and from no other record:
    1. host
    2. service
    3. port
    4. endpoint/route
    5. merged_commit_sha
    6. ci_run_url
    7. deploy_proof source
    No pin value may be borrowed between the two records, and no pin value may be borrowed from any other task. A pin set assembled from two or more records is not a located record. A pin set completed by borrowing, guessing, or resemblance is not a located record.
    
    SOURCES TO BE SEARCHED — AND NO OTHERS FOR IDENTIFICATION
    A. The programme's own verification files.
    B. The work board history: WORK_BOARD.yaml and its archive.
    C. The GitHub hub-issue chain, in chain order: #35 → #1483 → #2045 → #2451 → #2776 → #3204 → #3631, each closed at its comment cap except the current #3631.
    No other source, web search, memory, earlier run, or resemblance may identify a record. If a source is unavailable, record that fact and move to the next source in the sequence; do not substitute another source.
    
    GOVERNING RULES FOR THE WHOLE PLAN
    1. Never invent a location, a date, or an identifier. Do not write a host, service, port, endpoint/route, merged_commit_sha, ci_run_url, deploy_proof source, post number, issue comment number, file path, or date unless it is copied exactly from a source examined in this search and the copy is cited to that source.
    2. A record identified only by resemblance is NOT identified. Resemblance includes: the same or a similar host, service, port, endpoint pattern, deploy-proof type, date window, author, or wording; a record that looks like a verification record; a record that mentions the task in passing; a record that could be the task's record; or a record that is the only plausible candidate left. Resemblance is a reason to log a candidate and reject it, not a reason to accept it.
    3. The two tasks are searched separately, in full, one at a time. Complete the whole sequence for one task, including its stop decision, before starting the other task. Keep a separate search log, a separate candidate register, and a separate BLOCKED / LOCATED decision for each task. Never carry a candidate, a pin, a date, or a location from one task's search into the other's.
    4. The operator records every search step as it is taken, in the order taken, with the exact search key used and the exact result. A search that is not logged did not happen for audit purposes.
    5. No Google sign-in is required or attempted for this plan. Do not sign in to execute it.
    
    DEFINITIONS USED IN THIS PLAN
    - Original verification record: the record made at the time of the task's original production verification, which identifies itself as that task's original verification record.
    - Positive identification: the acceptance test in Section 2.2 / 3.2 is met in full, from the record itself. Nothing less counts.
    - Candidate record: any item found by a search key that mentions, or appears to relate to, the task. Every candidate is logged and either positively identified or rejected with a stated reason. No candidate is silently dropped.
    - Partial find: a candidate or a source entry that supplies some, but not all, of the seven pins, or that supplies pins without meeting the acceptance test. A partial find is recorded; it is not a located record.
    - BLOCKED — PIN RECORD NOT LOCATED: the terminal outcome under the pin-recovery specification when the ordered search sequence has been completed for a task and no record has met the acceptance test. It is a stopped search, not a failure to try, and not permission to keep searching indefinitely.
    
    COMMON SEARCH KEYS — TO BE USED FOR EACH TASK IN TURN
    For the task under search, use these keys in this order at each source, unless a source has no search function, in which case read / scan it in its own order and log that:
    Key 1: The exact task ID as given: TASK-P12-03 for P12-03; TASK-P14-10 for P14-10.
    Key 2: The task ID without the TASK- prefix, exactly as it appears in a source already examined — only if such a form is found verbatim in that source. Copy it verbatim; do not guess a shortened form.
    Key 3: Any legacy or board form of the task ID exactly as it appears in WORK_BOARD.yaml, its archive, or a hub issue already examined — only if such a form is found verbatim there. Copy it verbatim; do not guess, expand, abbreviate, or normalise a form.
    Key 4: Date-bounded search: only after a source examined in this search states a date or date range for that task's verification or board entry. Use exactly the bounds stated in that source, quote the source for the bounds, and log the bounds. If no source states a date for the task, do not impose a date bound; search the whole source. Never assume, estimate, or borrow a date from the other task or from another task.
    At every source, search Key 1 first. Use Keys 2–4 only as additional passes at that source, and log each pass separately.
    
    ---
    SECTION 2 — TASK-P12-03, SEPARATELY
    
    2.1 TASK-P12-03 — Ordered search sequence
    Execute the steps in this order. Do not skip a step, reorder steps, or stop early because a later source looks more promising. Log each step before moving to the next.
    Step P12-1 — Programme's own verification files, first. Search the verification files with Key 1 (TASK-P12-03), then Key 2, then Key 3, then Key 4 if a date bound has been stated in a source already examined. Read every hit in full. For each hit, apply the acceptance test in 2.2 at once and log the result as candidate, positive identification, or rejection. If a verification file names TASK-P12-03 but does not state that it is the original verification record, log it as a candidate and reject it under 2.4 / 2.5; do not carry it forward as identified.
    Step P12-2 — WORK_BOARD.yaml (current). Search with Key 1, then Keys 2–4 in order. Record the exact board entry or entries for TASK-P12-03, copied verbatim, including any location, reference, date, or legacy form the board itself states. A board entry is a pointer to look, not an identification by itself: follow any reference the board entry itself gives, to the exact file, issue, or comment it names, and test that target under 2.2. If the board entry gives no reference, log that fact and continue; do not invent a reference.
    Step P12-3 — Work board archive. Repeat Step P12-2 in the archive, in archive order, oldest to newest as filed. Search with Key 1, then Keys 2–4 in order. Note any change between the current board and the archived entry for TASK-P12-03 — for example, a form of the task ID, a reference, or a date that appears in one and not the other — and log both versions verbatim. Use any date stated in the archive only as a Key 4 bound for later steps, quoted to the archive entry that stated it.
    Step P12-4 — GitHub hub-issue chain, in chain order: #35, then #1483, then #2045, then #2451, then #2776, then #3204, then #3631. At each issue in turn, search with Key 1, then Keys 2–4 in order, including the issue body and every comment up to the comment cap for closed issues, and all comments so far in the current #3631. Do not jump to #3631 first and do not search only the most recent issue. For each issue, log: issue number, whether TASK-P12-03 was found, the exact comment number or body location of each hit, and the acceptance-test result for each hit. A hit in an issue that merely forwards, quotes, or summarises another record is not the original record unless that hit itself meets the acceptance test in 2.2.
    Step P12-5 — Follow-through pass. For every pointer found in Steps P12-1 to P12-4 that names a specific verification file, board entry, issue, or comment for TASK-P12-03, open that exact target and apply the acceptance test in 2.2 to the target itself. Log each follow-through separately. Do not follow a pointer that names TASK-P14-10 or any other task, and do not follow a pointer with no task ID in it.
    Step P12-6 — Re-check pass. Re-read the logged candidates for TASK-P12-03 once, against the acceptance test, to confirm no positive identification was missed and no rejected candidate was wrongly accepted. Log the re-check and its result. Then apply the stop rules in 2.4. There is no second full search, no new source, and no widened search after this step unless a follow-through pointer found in Step P12-5 names a target inside Sources A–C that was not yet examined; in that case examine that one named target, log it, and then stop.
    
    2.2 TASK-P12-03 — What counts as a POSITIVE identification: the acceptance test
    A record is positively identified as TASK-P12-03's original verification record ONLY if ALL of the following are true, in the record itself, and the operator can quote or cite each one:
    (a) Task identity: the record names TASK-P12-03 exactly, in its own heading, body, or metadata — not by a guessed variant, not by proximity, and not only in a surrounding issue or file that contains other tasks.
    (b) Self-identification as the original record: the record states, in its own words, that it is the original verification record, or the production verification record, for TASK-P12-03 — as distinct from a re-probe, a later audit, a plan, a draft, a summary, a board entry about the task, or a comment about the task. A record that does not say what it is does not pass this test.
    (c) All seven pins present in that record: host, service, port, endpoint/route, merged_commit_sha, ci_run_url, and deploy_proof source are each stated in, or directly linked from, that same record, and each is copied exactly as stated. A record with six pins is a partial find, not a positive identification.
    (d) Internal consistency: the seven pins in that record belong together on the face of the record — the endpoint/route, merged_commit_sha, ci_run_url, and deploy_proof source refer to the same verification event the record describes, and none is marked in the record as belonging to another task.
    (e) Provenance that can be checked: the record gives a checkable origin inside Sources A–C — the exact file and section, board entry, or issue and comment where it sits — so a second operator following the citation reaches the same record. A pin set with no citable location is not identified.
    If any of (a)–(e) fails, the record is NOT positively identified. A record identified only by resemblance is NOT identified.
    
    2.3 TASK-P12-03 — Disambiguation rule: proving it is P12-03 and not P14-10 or any other task
    The two records may look alike. Likeness proves nothing. To assign a record to TASK-P12-03, the operator must prove all of the following, and log the proof:
    (i) The record itself names TASK-P12-03 under test (a) above, and does not name TASK-P14-10 as the task it verifies. If a record names both TASK-P12-03 and TASK-P14-10, or names TASK-P14-10 and mentions P12-03 only in passing, reject it for P12-03 as ambiguous; do not assign it to either task on that evidence.
    (ii) The record's pins are not the other task's pins. Compare the candidate's merged_commit_sha and ci_run_url with every candidate logged for TASK-P14-10. If the same merged_commit_sha or the same ci_run_url appears for both tasks, or if a pin value is identical in both candidate sets with no task-specific distinction in the record itself, treat the record as shared / ambiguous and reject it for P12-03. Never resolve the clash by assigning the shared value to P12-03.
    (iii) No borrowed pins. No pin in the P12-03 set may be taken from a P14-10 candidate, from another task's record, or from a general programme default. Each pin must be present in the P12-03 record itself. If a pin is missing from the P12-03 record but present in a P14-10 record, the P12-03 pin is missing; record it as missing.
    (iv) No task inference from content alone. A host, service, port, or endpoint/route that matches what the operator expects for P12-03, or that matches a P14-10 record's values, does not prove the record is P12-03's. Only the record's own task naming under (i), together with (a)–(e) in 2.2, proves it.
    (v) If two different records both appear to pass (a)–(e) for TASK-P12-03, log both, do not choose between them by preference, and treat the identification as unresolved until the records themselves distinguish which is the original — for example, one states it supersedes or corrects the other, in its own words. If neither record does so, reject both as unresolved and proceed to the stop rules in 2.4.
    
    2.4 TASK-P12-03 — Stop rules: when the search ends in BLOCKED — PIN RECORD NOT LOCATED
    Stop the TASK-P12-03 search, and declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P12-03, when ANY of the following is first met. Do not continue indefinitely, do not widen the sources, and do not repeat a completed step to obtain a different answer:
    - Stop Rule P12-A: Steps P12-1 to P12-6 have all been completed and logged, and no record has met the acceptance test in 2.2. Declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P12-03.
    - Stop Rule P12-B: The only finds are partial finds or rejected candidates — records with some pins, records naming TASK-P12-03 without self-identifying as the original verification record, records naming both tasks, or records identified only by resemblance. Declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P12-03, and list the partial finds under 2.5.
    - Stop Rule P12-C: A source in the sequence is inaccessible or has no searchable content for TASK-P12-03 after one logged attempt to reach it in its normal way. Log the attempt, the source, and the failure as observed; move to the next source. If all remaining sources are then completed with no positive identification, declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P12-03. Do not treat inaccessibility as identification, and do not invent the contents of the inaccessible source.
    - Stop Rule P12-D: A disambiguation clash under 2.3 cannot be resolved from the records themselves — for example, shared merged_commit_sha or ci_run_url, or two competing records with no self-stated distinction. Log the clash, reject the affected records, and declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P12-03.
    Partial finds recorded on the way to a BLOCKED decision for TASK-P12-03: for each partial find, record the source and exact location, the exact task reference as found, which of the seven pins were present (copied exactly) and which were absent, and why it is partial and not a located record. A BLOCKED declaration must be accompanied by the completed search log and the candidate register for TASK-P12-03, showing that Steps P12-1 to P12-6 were done. The BLOCKED outcome for TASK-P12-03 does not stop the separate TASK-P14-10 search.
    
    2.5 TASK-P12-03 — What the operator records for each candidate record found and rejected, and why
    For EVERY candidate found for TASK-P12-03, including every candidate later rejected, record all of the following in the TASK-P12-03 candidate register, in the order found:
    - Candidate number for TASK-P12-03, date and time of the find, and operator.
    - Source and exact location: verification file name and section, WORK_BOARD.yaml or archive entry as cited, or hub-issue number and exact comment number or body location.
    - Search key that found it (Key 1, 2, 3, or 4, quoted exactly) and the step number (P12-1 to P12-6) where it was found.
    - The exact task reference as it appears in the candidate, copied verbatim, with the surrounding words that state what the candidate is.
    - Which of the seven pins were present, copied exactly, and which were absent. Do not fill an absent pin from another candidate.
    - Acceptance-test result: which of (a)–(e) in 2.2 passed and which failed, quoted to the candidate's own words.
    - Disambiguation result under 2.3: why this candidate is, or is not, TASK-P12-03's and not TASK-P14-10's or another task's.
    - Disposition: POSITIVELY IDENTIFIED, REJECTED — with the single stated reason (for example: does not self-identify as the original verification record; names both tasks; pins incomplete; pins borrowed or shared; resemblance only), or PARTIAL FIND — with the pins present and absent.
    Why this is recorded: so a second operator can retrace every find without repeating the search, so a rejected candidate is not later mistaken for an identified record, so a partial find is not later completed by borrowing, and so a BLOCKED decision can be audited against the exact evidence that was, and was not, found.
    
    ---
    SECTION 3 — TASK-P14-10, SEPARATELY
    
    3.1 TASK-P14-10 — Ordered search sequence
    Execute the steps in this order, as a fresh search. Do not reuse TASK-P12-03's log, candidates, pins, dates, or locations as findings for TASK-P14-10. Log each step before moving to the next.
    Step P14-1 — Programme's own verification files, first. Search the verification files with Key 1 (TASK-P14-10), then Key 2, then Key 3, then Key 4 if a date bound has been stated in a source already examined in the TASK-P14-10 search. Read every hit in full. For each hit, apply the acceptance test in 3.2 at once and log the result as candidate, positive identification, or rejection. If a verification file names TASK-P14-10 but does not state that it is the original verification record, log it as a candidate and reject it under 3.4 / 3.5; do not carry it forward as identified.
    Step P14-2 — WORK_BOARD.yaml (current). Search with Key 1, then Keys 2–4 in order. Record the exact board entry or entries for TASK-P14-10, copied verbatim, including any location, reference, date, or legacy form the board itself states. A board entry is a pointer to look, not an identification by itself: follow any reference the board entry itself gives, to the exact file, issue, or comment it names, and test that target under 3.2. If the board entry gives no reference, log that fact and continue; do not invent a reference.
    Step P14-3 — Work board archive. Repeat Step P14-2 in the archive, in archive order, oldest to newest as filed. Search with Key 1, then Keys 2–4 in order. Note any change between the current board and the archived entry for TASK-P14-10 — for example, a form of the task ID, a reference, or a date that appears in one and not the other — and log both versions verbatim. Use any date stated in the archive only as a Key 4 bound for later steps, quoted to the archive entry that stated it.
    Step P14-4 — GitHub hub-issue chain, in chain order: #35, then #1483, then #2045, then #2451, then #2776, then #3204, then #3631. At each issue in turn, search with Key 1, then Keys 2–4 in order, including the issue body and every comment up to the comment cap for closed issues, and all comments so far in the current #3631. Do not jump to #3631 first and do not search only the most recent issue. For each issue, log: issue number, whether TASK-P14-10 was found, the exact comment number or body location of each hit, and the acceptance-test result for each hit. A hit in an issue that merely forwards, quotes, or summarises another record is not the original record unless that hit itself meets the acceptance test in 3.2.
    Step P14-5 — Follow-through pass. For every pointer found in Steps P14-1 to P14-4 that names a specific verification file, board entry, issue, or comment for TASK-P14-10, open that exact target and apply the acceptance test in 3.2 to the target itself. Log each follow-through separately. Do not follow a pointer that names TASK-P12-03 or any other task, and do not follow a pointer with no task ID in it.
    Step P14-6 — Re-check pass. Re-read the logged candidates for TASK-P14-10 once, against the acceptance test, to confirm no positive identification was missed and no rejected candidate was wrongly accepted. Log the re-check and its result. Then apply the stop rules in 3.4. There is no second full search, no new source, and no widened search after this step unless a follow-through pointer found in Step P14-5 names a target inside Sources A–C that was not yet examined; in that case examine that one named target, log it, and then stop.
    
    3.2 TASK-P14-10 — What counts as a POSITIVE identification: the acceptance test
    A record is positively identified as TASK-P14-10's original verification record ONLY if ALL of the following are true, in the record itself, and the operator can quote or cite each one:
    (a) Task identity: the record names TASK-P14-10 exactly, in its own heading, body, or metadata — not by a guessed variant, not by proximity, and not only in a surrounding issue or file that contains other tasks.
    (b) Self-identification as the original record: the record states, in its own words, that it is the original verification record, or the production verification record, for TASK-P14-10 — as distinct from a re-probe, a later audit, a plan, a draft, a summary, a board entry about the task, or a comment about the task. A record that does not say what it is does not pass this test.
    (c) All seven pins present in that record: host, service, port, endpoint/route, merged_commit_sha, ci_run_url, and deploy_proof source are each stated in, or directly linked from, that same record, and each is copied exactly as stated. A record with six pins is a partial find, not a positive identification.
    (d) Internal consistency: the seven pins in that record belong together on the face of the record — the endpoint/route, merged_commit_sha, ci_run_url, and deploy_proof source refer to the same verification event the record describes, and none is marked in the record as belonging to another task.
    (e) Provenance that can be checked: the record gives a checkable origin inside Sources A–C — the exact file and section, board entry, or issue and comment where it sits — so a second operator following the citation reaches the same record. A pin set with no citable location is not identified.
    If any of (a)–(e) fails, the record is NOT positively identified. A record identified only by resemblance is NOT identified.
    
    3.3 TASK-P14-10 — Disambiguation rule: proving it is P14-10 and not P12-03 or any other task
    The two records may look alike. Likeness proves nothing. To assign a record to TASK-P14-10, the operator must prove all of the following, and log the proof:
    (i) The record itself names TASK-P14-10 under test (a) above, and does not name TASK-P12-03 as the task it verifies. If a record names both TASK-P14-10 and TASK-P12-03, or names TASK-P12-03 and mentions P14-10 only in passing, reject it for P14-10 as ambiguous; do not assign it to either task on that evidence.
    (ii) The record's pins are not the other task's pins. Compare the candidate's merged_commit_sha and ci_run_url with every candidate logged for TASK-P12-03. If the same merged_commit_sha or the same ci_run_url appears for both tasks, or if a pin value is identical in both candidate sets with no task-specific distinction in the record itself, treat the record as shared / ambiguous and reject it for P14-10. Never resolve the clash by assigning the shared value to P14-10.
    (iii) No borrowed pins. No pin in the P14-10 set may be taken from a P12-03 candidate, from another task's record, or from a general programme default. Each pin must be present in the P14-10 record itself. If a pin is missing from the P14-10 record but present in a P12-03 record, the P14-10 pin is missing; record it as missing.
    (iv) No task inference from content alone. A host, service, port, or endpoint/route that matches what the operator expects for P14-10, or that matches a P12-03 record's values, does not prove the record is P14-10's. Only the record's own task naming under (i), together with (a)–(e) in 3.2, proves it.
    (v) If two different records both appear to pass (a)–(e) for TASK-P14-10, log both, do not choose between them by preference, and treat the identification as unresolved until the records themselves distinguish which is the original — for example, one states it supersedes or corrects the other, in its own words. If neither record does so, reject both as unresolved and proceed to the stop rules in 3.4.
    
    3.4 TASK-P14-10 — Stop rules: when the search ends in BLOCKED — PIN RECORD NOT LOCATED
    Stop the TASK-P14-10 search, and declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P14-10, when ANY of the following is first met. Do not continue indefinitely, do not widen the sources, and do not repeat a completed step to obtain a different answer:
    - Stop Rule P14-A: Steps P14-1 to P14-6 have all been completed and logged, and no record has met the acceptance test in 3.2. Declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P14-10.
    - Stop Rule P14-B: The only finds are partial finds or rejected candidates — records with some pins, records naming TASK-P14-10 without self-identifying as the original verification record, records naming both tasks, or records identified only by resemblance. Declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P14-10, and list the partial finds under 3.5.
    - Stop Rule P14-C: A source in the sequence is inaccessible or has no searchable content for TASK-P14-10 after one logged attempt to reach it in its normal way. Log the attempt, the source, and the failure as observed; move to the next source. If all remaining sources are then completed with no positive identification, declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P14-10. Do not treat inaccessibility as identification, and do not invent the contents of the inaccessible source.
    - Stop Rule P14-D: A disambiguation clash under 3.3 cannot be resolved from the records themselves — for example, shared merged_commit_sha or ci_run_url, or two competing records with no self-stated distinction. Log the clash, reject the affected records, and declare BLOCKED — PIN RECORD NOT LOCATED for TASK-P14-10.
    Partial finds recorded on the way to a BLOCKED decision for TASK-P14-10: for each partial find, record the source and exact location, the exact task reference as found, which of the seven pins were present (copied exactly) and which were absent, and why it is partial and not a located record. A BLOCKED declaration must be accompanied by the completed search log and the candidate register for TASK-P14-10, showing that Steps P14-1 to P14-6 were done. The BLOCKED outcome for TASK-P14-10 does not change the separate decision already made for TASK-P12-03.
    
    3.5 TASK-P14-10 — What the operator records for each candidate record found and rejected, and why
    For EVERY candidate found for TASK-P14-10, including every candidate later rejected, record all of the following in the TASK-P14-10 candidate register, in the order found:
    - Candidate number for TASK-P14-10, date and time of the find, and operator.
    - Source and exact location: verification file name and section, WORK_BOARD.yaml or archive entry as cited, or hub-issue number and exact comment number or body location.
    - Search key that found it (Key 1, 2, 3, or 4, quoted exactly) and the step number (P14-1 to P14-6) where it was found.
    - The exact task reference as it appears in the candidate, copied verbatim, with the surrounding words that state what the candidate is.
    - Which of the seven pins were present, copied exactly, and which were absent. Do not fill an absent pin from another candidate.
    - Acceptance-test result: which of (a)–(e) in 3.2 passed and which failed, quoted to the candidate's own words.
    - Disambiguation result under 3.3: why this candidate is, or is not, TASK-P14-10's and not TASK-P12-03's or another task's.
    - Disposition: POSITIVELY IDENTIFIED, REJECTED — with the single stated reason (for example: does not self-identify as the original verification record; names both tasks; pins incomplete; pins borrowed or shared; resemblance only), or PARTIAL FIND — with the pins present and absent.
    Why this is recorded: so a second operator can retrace every find without repeating the search, so a rejected candidate is not later mistaken for an identified record, so a partial find is not later completed by borrowing, and so a BLOCKED decision can be audited against the exact evidence that was, and was not, found.
    
    ---
    SECTION 4 — CLOSING THE PLAN: LOCATED AND BLOCKED OUTCOMES
    - LOCATED (per task): only when the acceptance test in 2.2 for TASK-P12-03, or 3.2 for TASK-P14-10, is met in full. Record the task ID, the citation to the record, the seven pins copied exactly from that record, and the acceptance-test and disambiguation evidence. Do not add a pin, date, or location that the record does not state.
    - BLOCKED — PIN RECORD NOT LOCATED (per task): when the stop rules in 2.4 for TASK-P12-03, or 3.4 for TASK-P14-10, are met. Record the task ID, the completed search log, the candidate register with every rejection reason, the partial finds with pins present and absent, and the stop rule that ended the search. Do not record a guessed location, date, or identifier as if it were found, and do not record a resemblance candidate as identified.
    - The two outcomes are independent. One task may be LOCATED and the other BLOCKED, or both may be BLOCKED, or both may be LOCATED — each only on its own evidence, from its own record.
    - This plan locates records. It does not create, repair, or certify a verification record, and it does not authorise the operator to fill a missing pin from any other record, task, or source.
    
    WHAT THE OPERATOR MUST NEVER DO UNDER THIS PLAN
    - Never invent a location, a date, or an identifier for either task.
    - Never borrow a pin, a date, a location, or a legacy form between TASK-P12-03 and TASK-P14-10, or from any other task.
    - Never treat a record identified only by resemblance as identified. A record identified only by resemblance is NOT identified.
    - Never accept a board entry, an issue comment, a summary, or a forwarding note as the original verification record unless the target it points to itself meets the acceptance test.
    - Never search outside Sources A–C to identify a record, never repeat a completed search to obtain a different answer, and never continue past a stop rule.
    End of record-identification plan.
