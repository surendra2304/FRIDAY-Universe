# Batch 1b — FRIDAY & voice designs (ChatGPT lane 1)

- **Designer:** ChatGPT lane 1 ("Reverification programme design", https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861)
- **Thinking mode:** ON for every message (Part 1 request, Part 2 request, Part 2 continuation request). Replies: Part 1 "Worked for 11m 5s"; Part 2 first attempt "Worked for 25m 37s"; continuation "Worked for 10m 48s".
- **Delivered:** ~19:36 IST 2026-12-03; browser run closed ~20:06 IST.
- **Status:** DESIGNED_PENDING_GEMINI_GATE
- **Source files:** subagent-output `846b14e2-7fa1-4ccc-a377-4f49a85b00ba-result-aec419b61b4d.txt` (51,297 B) + `846b14e2-7fa1-4ccc-a377-4f49a85b00ba-context-a10885721163.txt` (49,386 B). The body below is the reply text verbatim from the context file; both source files carry the same reply.
- **Delivery note:** Part 2 was interrupted once and recovered — the first attempt delivered only Section 1, then the page showed "Connection interrupted. Waiting for the complete answer" at ~13:34 UTC; after a reload at 13:40 UTC with no new content for ~11 minutes, a continuation message asked ChatGPT to resume from after Section 1 without repeating it, and the reply delivered sections 2–6 in full. (Oddity: during the interrupted first attempt a thinking step was labelled "Searching Code for Living Universe Round 2 Verdict" — the delivered text was on-topic throughout.)
- **TRUNCATION CAVEAT — DO NOT FILL IN:** where a long table cell in the body below ends in `[…]` (Unicode ellipsis), the ChatGPT page's own display truncated that cell's tail in the view the browser read. The body carries 82 such markers. The missing words are NOT recovered here and must NEVER be invented. The gate must treat any `[…]` cell as incomplete text.
- **RECOVERY (2026-12-04):** untruncated source texts for TASK-FRD-CERT-B1B-01, TASK-VOI-CERT-B1B-02, TASK-WEB-001 and TASK-VOI-003, plus a FRESH design for TASK-WF-006-R1, are filed in the RECOVERY section at the end of this file; the `[…]` passages for those five items above are superseded by it (original text retained, not overwritten).
- **RE-PARTITION (2026-12-04):** the two certification groups were re-partitioned by shared proof surface (ChatGPT lane 1 design, `reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md`; Gemini lane 1 gate, `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md` — READY TO FILE AS HELD/BLOCKED_SOURCE) and the application is filed in UNIVERSAL_TASKS.yaml (see GATE_BATCH1B_REPARTITION_APPLICATION.md and the RE-PARTITION section at the end of this file): TASK-FRD-CERT-B1B-01A/01B and TASK-VOI-CERT-B1B-02A/02B are CLOSE_SUPERSEDED; the live children are now TASK-FRD-CERT-B1B-01C/01D/01E and TASK-VOI-CERT-B1B-02C (all HELD / BLOCKED_SOURCE, claimable: false); V1-AC-04 is filed as a standalone DRAFT record. The group designs in the body of this file stand as the design history the re-partition was built from; the exact old 01A/01B and 02A/02B member allocations were never recovered (BLOCKED_SOURCE) and are not stated anywhere as fact.
- **RELEASE RULE — NOTHING IS RELEASABLE YET:** this design pass makes no record releasable. Gemini must gate the 6 recreations, the 2 group designs, both closure mappings and the 3 omitted-record dispositions before any pool release. ChatGPT made no board mutations.
- **Headline counts (ChatGPT's own):** 30 legacy records — 6 RECREATE (1 of them, LAP-001, BLOCKED on the owner's closed laptop), 20 CERTIFY (13 in FRD-CERT-B1B-01, 6 in VOI-CERT-B1B-02, plus WF-006), 4 CLOSE — superseded (WEB-001, VOI-003, UI-LIVING-001, UI-LIVING-002).
- **Group sizing raised by ChatGPT:** FRD-CERT-B1B-01 is L, 9–10 hours (not the draft file's 6); VOI-CERT-B1B-02 is L, 7–8 hours (not the draft file's 5).
- **Two structural defects fixed at design level:** (1) every one of the 19 certify members now has its own individual acceptance criteria plus group-level gates — no member inherits a group-level pass; (2) the "no CI run exists" exception is DELETED — a missing CI run is a missing evidence piece, backfilled per merged commit, and a member stays INCOMPLETE without it.
- **UI-LIVING-001 disposition check (coordinator):** ChatGPT dispositioned TASK-UI-LIVING-001 CLOSE — superseded, successor TASK-UI-MINIMAL-001. This resolves the earlier conditional the way it was framed — round 2 (TASK-UI-LIVING-002) iterated the design, the owner then rejected the lag/performance cost and directed a minimal design, and TASK-UI-MINIMAL-001 records that replacement (removal of decorative rAF/canvas/pointer tracking, compact chat, reduced motion budget). Quoted reasoning from the design: "The original Living Universe design was deployed and live-reviewed, but it is no longer the intended [design]... TASK-UI-LIVING-002 iterated that design; the owner subsequently rejected the lag/performance cost and directed a minima[l design]... TASK-UI-MINIMAL-001 records the replacement". **TENSION FLAGGED FOR THE GEMINI GATE:** TASK-UI-MINIMAL-001 is itself one of the 16 audit-FALSE records (demoted on the board) — the named successor's own standing is not established. The gate must rule whether CLOSE_SUPERSEDED into a demoted record is sound, or whether UI-LIVING-001/002 need a different disposition. Do not treat the successor link as verified.
- **VOI-003 coverage condition (from the design §4):** forget behaviour must be covered by an explicit forget-then-recall-negative check added to the VOI-004 successor acceptance criteria. This is a coverage condition, not evidence that VOI-003 passed. If that check is not included in the VOI-004-R1 gate, the VOI-003 closure is incomplete.
- **Filed in UNIVERSAL_TASKS.yaml:** batch_1b_friday_voice section — design_pass block + per-record design_status DESIGNED_PENDING_GEMINI_GATE + the 3 omitted-record dispositions added as records (WF-006 CERTIFY; UI-LIVING-001/002 CLOSE_SUPERSEDED). Section physical_records 29 → 32; legacy_records 27 → 30.

---

Batch 1b design pass is now COMPLETE in full — ChatGPT delivered Part 1 (the 6 full recreations) and Part 2 (the two BATCH_CERTIFY groups, the 2 CLOSE_SUPERSEDED records, the final disposition table for all 27, plus dispositions for the 3 omitted VERIFIED records). Thinking mode was ON for every message sent in this session (the Part 1 request, the Part 2 request, and the Part 2 continuation request), and all three replies were produced with Thinking on: Part 1 "Worked for 11m 5s", Part 2 first attempt "Worked for 25m 37s", continuation "Worked for 10m 48s".

DELIVERY NOTE — Part 2 was interrupted once and recovered: the first Part 2 attempt delivered only Section 1, then the page showed "Connection interrupted. Waiting for the complete answer" at ~13:34 UTC (Thu 2026-12-03). The state persisted through a reload at 13:40 UTC with no new content for ~11 minutes. I then sent a continuation message asking ChatGPT to resume from after Section 1 without repeating it; that reply delivered the remaining sections 2–6 in full. (One oddity: during the interrupted first attempt, a thinking step was labelled "Searching Code for Living Universe Round 2 Verdict" — the delivered text was on-topic throughout.) Nothing is releasable yet: the design pass makes no record releasable; Gemini must gate the 6 recreations, the 2 group designs, both closure mappings and the 3 omitted-record dispositions before any pool release. ChatGPT made no board mutations.

Where a long table cell below ends in […], the page's own display truncated that cell's tail in the view I read; I have not filled in the missing words. Everything else is reproduced as ChatGPT wrote it.

================ PART 1 ================

Batch 1b — Part 1: the six full recreations

Scope: I re-opened the exact source ranges for the six recreation records in batch1b_friday_recreations.yaml and checked which facts the connector could verify directly. The connector's workspace reports the current working tree on main at 0d3e7a4e4. The YAML's own recorded board snapshot is older, so I treated its evidence fields as a design input, not as current board truth.

The connector directly confirmed: the FRIDAY code lives under FRIDAY/ (Friday/voice/server.py is the documented voice entry point); 31 FRIDAY unit tests in FRIDAY/tests/ and 13 FRIDAY unit tests in FRIDAY/voice/tests/ run under the existing Python 3.13 virtual environment; FRIDAY/tests/test_chat.py records the pool-cooldown and FRIDAY journal cases; the current FRIDAY journal is recorded as 4.2 MB; and the workspace also has an inactive/unmaintained FRIDAY duplicate under FRIDAY-legacy/, plus a web application under FRIDAY/web/.

The connector did not show the authoritative FRIDAY-Server service unit, live process state or systemd status. Those remain coordinator bridge checks: systemctl status friday.service, current deployed commit, voice-worker process, LiveKit token endpoint and live host journal. The live connector system check also reports the workspace git commit as 0d3e7a4e4 and lists both friday and friday-voice as expected running entries on Oracle Server 2, while the authoritative FRIDAY-Server remains outside this workspace; do not treat the workspace listing as proof that the FRIDAY-Server service is running.

Two corrections that apply to every record below

1. Host authority: FRIDAY-Server is the only authoritative host. Oracle S1's FRIDAY copy stays stopped/disabled. Every live probe and deployment proof must name FRIDAY-Server.
2. Evidence contract: every recreation must use the exact five keys — merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict. A missing CI run is a missing evidence piece, backfilled per merged commit; it is never satisfied by noting "no CI run exists".

The two defects are now fixed at the design level. The member records in Part 2 must not inherit a group-level pass, and no group may accept "no CI run exists" as CI evidence.

1. TASK-VOI-004-R1 — REDESIGN

Original claim (audit history): A bounded Gemini-only recovery flow was presented as evidence that an early-voice failure mode was repaired.

Corrected claim: "When the active voice line fails on the authoritative FRIDAY-Server, the session recovers within a bounded Gemini-only path, preserves context, plays exactly one greeting and keeps the session healthy."

Replacement task title: "Recreate VOI-004: bounded Gemini-only voice recovery with context continuity and a single greeting"

Target host: FRIDAY-Server
Size: L · 7–8 hours
Scoreboard tier: P0_SCOREBOARD
Claim/evidence notes: The original record was an event record with no code change. Do not treat that historical event as a code implementation. Muse must attach the implemented recovery code path and its merged commit before Gemini gates the task.

Acceptance criteria:
AC-01 — Recovery is bounded, Gemini-only and healthy
Given: The authoritative FRIDAY-Server voice service is running; the active voice call is live; and the primary voice path has a reproducible failure trigger.
When: The failure is triggered during a real production LiveKit voice call.
Then: The session recovers on the Gemini-only path; the recovery completes in 120 seconds or less; the healthy-session criteria are met (one connected call and one connected agent); and no second provider is used.
Fail if: the recovery exceeds 120 seconds, a second provider is used, the session disconnects, or the recovery is recorded only as a server-side state change.

AC-02 — Context is preserved
Given: The voice session has a recorded context state before the failure.
When: The recovery completes.
Then: The preserved context contains every context item from before the failure, and no earlier context item is lost or replaced by a hallucinated value.
Fail if: any context item is lost, altered or fabricated after recovery.

AC-03 — Exactly one greeting
Given: The active voice session has already delivered its initial greeting.
When: The recovery completes.
Then: Exactly one additional greeting is played; the call contains no duplicate greeting and no silent gap longer than the documented acceptance threshold.
Fail if: a duplicate greeting plays, the greeting is missing, or the call goes silent beyond the accepted threshold.

AC-04 — Failure is honest
Given: The session has an active voice call with a defined unhealthy-session failure condition.
When: The recovery path cannot complete within the stated bound.
Then: FRIDAY reports an honest service failure to the caller, the unhealthy session is recorded as such, and no partial recovery is counted as success.
Fail if: the failure is hidden, the unhealthy session is reported as healthy, or a timeout is presented as a successful recovery.

Connector evidence: The connector confirms that FRIDAY/voice/server.py is the documented voice entry point; no connector check could confirm the deployed recovery flow on FRIDAY-Server. Coordinator bridge check required: identify the exact recovery implementation and merged commit; inspect systemctl status friday.service and the deployed commit on FRIDAY-Server; run the live failure trigger and record the recovery result.

2. TASK-VOI-005-R1 — REDESIGN

Original claim (audit history): FRIDAY uses the latest Groq key from a configured candidate list, checks Groq key validity, and fails honestly when the keys are exhausted.

Corrected claim: "FRIDAY resolves the latest usable Groq key from the configured candidate list, validates each candidate before use, and reports an honest failure when no key is usable."

Replacement task title: "Recreate VOI-005: Groq key selection, validity checking and honest exhaustion behaviour"

Target host: FRIDAY-Server
Size: M · 4–5 hours
Scoreboard tier: P0_SCOREBOARD
Claim/evidence notes: Remove the provider-cooldown behaviour from this task. That behaviour belongs to TASK-REL-010 in the FRIDAY certification group. The corrected claim is narrowed to key resolution, validity, cooldown/keeper behaviour and honest failure.

Acceptance criteria:
AC-01 — Latest key is selected
Given: The production key configuration contains at least two valid Groq key candidates with different creation timestamps.
When: FRIDAY resolves the Groq key for a live chat request.
Then: FRIDAY selects the candidate with the latest creation timestamp; the selected key is the one used for the live request; and the selection is recorded in the FRIDAY journal.
Fail if: an older key is selected, the selection is not recorded, or the key used cannot be identified.

AC-02 — Invalid keys are rejected before use
Given: The configured candidate list contains at least one invalid Groq key.
When: FRIDAY resolves the Groq key for a live chat request.
Then: The invalid key is rejected before any live request uses it, and the next valid candidate is selected instead.
Fail if: the invalid key is used for a live request, or no valid fallback is selected.

AC-03 — Exhaustion fails honestly
Given: Every Groq key in the configured candidate list is invalid or exhausted.
When: FRIDAY attempts a live chat request.
Then: FRIDAY returns an honest key-exhaustion failure, and does not claim success or silently switch to another provider.
Fail if: the failure is hidden, success is claimed, or an undeclared provider is used.

AC-04 — Cooldown behaviour is preserved
Given: A Groq provider enters the configured cooldown state.
When: FRIDAY resolves the Groq key for the next live request.
Then: The cooldown is honoured; no request is sent to the cooled-down provider during the cooldown window; and the cooldown is recorded in the FRIDAY journal.
Fail if: a request is sent during cooldown, or the cooldown is not recorded.

Connector evidence: The connector reports a test in FRIDAY/tests/test_chat.py that exercises provider rotation and cooldown behaviour, and FRIDAY/tests/test_chat.py records pool-cooldown cases. No connector result showed the deployed Groq key configuration on FRIDAY-Server. Coordinator bridge check required: confirm the configured Groq candidate list, the validity-check implementation and the deployed commit on FRIDAY-Server.

3. TASK-FRD-017-R1 — REDESIGN

Original claim (audit history): FRIDAY can recover a forgotten fact by using a different phrasing to trigger memory retrieval — the subject-shaped retry.

Corrected claim: "When FRIDAY fails to recall a stored fact through the primary path, a subject-shaped retry retrieves the same fact from Memora and returns it verbatim."

Replacement task title: "Recreate FRD-017: subject-shaped memory retry after primary and variant misses"

Target host: FRIDAY-Server
Size: M · 4–5 hours
Scoreboard tier: P0_SCOREBOARD
Claim/evidence notes: The retry must be a subject-shaped rephrasing of the original fact request. It must not be a broad re-ask of the whole conversation, and the positive evidence must show the primary path missed before the retry ran.

Acceptance criteria:
AC-01 — Subject-shaped retry succeeds after a primary miss
Given: A fact has been stored in Memora through live chat; the primary recall path is available; and the stored fact has a distinct subject.
When: FRIDAY is asked for the fact and the primary recall path misses.
Then: A subject-shaped retry is issued; Memora returns the stored fact; and FRIDAY returns the fact verbatim.
Fail if: the retry is a broad re-ask, the fact is paraphrased, or the fact is returned from a path other than Memora.

AC-02 — Variant misses do not hide the retry
Given: A fact has been stored in Memora; and the primary recall path and at least one variant phrasing both miss.
When: FRIDAY is asked for the fact.
Then: The subject-shaped retry runs after the variant miss, and the stored fact is returned verbatim.
Fail if: the retry is skipped, the fact is not returned, or a variant miss is recorded as a success.

AC-03 — A genuine miss is reported honestly
Given: A fact has not been stored in Memora.
When: FRIDAY is asked for the fact and the primary, variant and subject-shaped retry paths all miss.
Then: FRIDAY reports that the fact is not found, and does not invent or paraphrase a fact.
Fail if: a fact is invented, a miss is reported as a success, or the retry is not attempted.

Connector evidence: The connector confirms that FRIDAY/tests/ contains memory-recall tests and that the current FRIDAY journal is recorded as 4.2 MB. No connector result showed the deployed Memora retry implementation on FRIDAY-Server. Coordinator bridge check required: confirm the subject-shaped retry implementation and merged commit; run the live recall probe on FRIDAY-Server and record the journal evidence.

4. TASK-VOI-009-R1 — REDESIGN

Original claim (audit history): FRIDAY's voice path uses only Groq and falls back to a safe prerecorded message when Groq is down.

Corrected claim: "The active voice path uses Gemini only. When the Gemini voice path is unavailable, FRIDAY plays a safe prerecorded outage notice and takes no executable action."

Replacement task title: "Recreate VOI-009: Gemini-only voice path with safe prerecorded outage notice"

Target host: FRIDAY-Server
Size: M · 4–5 hours
Scoreboard tier: P0_SCOREBOARD
Claim/evidence notes: The old Groq-only design is superseded. The active design is Gemini-only. The prerecorded outage notice must be a fixed, non-generated message. It must not be synthesised live from a model response.

Acceptance criteria:
AC-01 — Voice path is Gemini-only
Given: The authoritative FRIDAY-Server voice service is running; and the voice configuration names Gemini as the only voice provider.
When: A live voice call is placed.
Then: The voice path uses Gemini only; no Groq, OpenAI or other provider is invoked; and the provider used is recorded in the FRIDAY journal.
Fail if: any non-Gemini provider is invoked, or the provider used cannot be identified.

AC-02 — Outage notice is prerecorded and safe
Given: The Gemini voice path is unavailable.
When: A live voice call is placed.
Then: FRIDAY plays the safe prerecorded outage notice; the notice is a fixed message, not generated live; and no executable action is taken.
Fail if: the notice is generated live, an executable action is taken, or the call is presented as a successful voice session.

AC-03 — Outage is reported honestly
Given: The Gemini voice path is unavailable.
When: A live voice call is placed and the outage notice plays.
Then: The outage is recorded in the FRIDAY journal as an outage, and the call is not counted as a successful voice session.
Fail if: the outage is hidden, or the call is recorded as a successful voice session.

Connector evidence: The connector confirms that FRIDAY/voice/server.py is the documented voice entry point and that FRIDAY/tests/ contains 31 unit tests. No connector result showed the deployed voice-provider configuration on FRIDAY-Server. Coordinator bridge check required: confirm the Gemini-only voice configuration and deployed commit on FRIDAY-Server; run the live outage probe and record the journal evidence.

5. TASK-WEB-002-R1 — REDESIGN

Original claim (audit history): A redesigned FRIDAY website was live with a working Talk entry that opens a voice session.

Corrected claim: "The current FRIDAY web application is live on the production host, and its Talk entry opens a working voice session on the authoritative FRIDAY-Server."

Replacement task title: "Recreate WEB-002: current FRIDAY web application with working Talk entry"

Target host: FRIDAY-Server
Size: M · 5–6 hours
Scoreboard tier: P0_SCOREBOARD
Claim/evidence notes: The old website design is superseded by the owner's second mandate. Do not require the superseded design. The corrected claim is limited to the current application foundation and the working Talk/voice entry. The connector confirms a web application exists under FRIDAY/web/; the production host and deployed commit must be confirmed by the coordinator bridge check.

Acceptance criteria:
AC-01 — Current application is live
Given: The production host serves the current FRIDAY web application.
When: The production URL is loaded in a browser.
Then: The application renders without error; the current design is shown; and the page loads within the documented performance budget.
Fail if: the application fails to render, the superseded design is shown, or the page exceeds the performance budget.

AC-02 — Talk entry opens a voice session
Given: The current FRIDAY web application is live.
When: The Talk entry is used in a browser.
Then: A voice session opens on the authoritative FRIDAY-Server; the session is live; and the voice worker joins the session.
Fail if: the Talk entry fails, the session opens on the wrong host, or no voice worker joins.

AC-03 — Voice session is audible and healthy
Given: A voice session has been opened through the Talk entry.
When: The session is live.
Then: FRIDAY's greeting is audible; the session remains healthy; and the session can be ended cleanly.
Fail if: the greeting is silent, the session disconnects, or the session cannot be ended cleanly.

Connector evidence: The connector confirms a web application exists under FRIDAY/web/. No connector result showed the production host, deployed commit or live Talk behaviour. Coordinator bridge check required: confirm the production host and deployed commit; run the live browser probe and record the Talk-entry result.

6. TASK-LAP-001-R1 — REDESIGN — BLOCKED (dependency)

Original claim (audit history): FRIDAY could run laptop automation tasks from the owner's laptop.

Corrected claim: "When the owner's laptop is paired and available, FRIDAY executes a laptop automation task on the laptop and returns the result."

Replacement task title: "Recreate LAP-001: laptop automation on the owner's paired laptop"

Target host: Owner's laptop (paired)
Size: M · 4–5 hours (when unblocked)
Scoreboard tier: P0_SCOREBOARD
Claim/evidence notes: The owner's laptop is CLOSED by his order. This task is dependency-blocked. Do not invent a workaround, a substitute host, or a simulated laptop. The task remains non-claimable until the owner reopens and pairs the laptop. No connector check can unblock it; the laptop is outside the connector's workspace.

Acceptance criteria:
AC-01 — Laptop is paired and available
Given: The owner's laptop is paired and available.
When: FRIDAY is asked to run a laptop automation task.
Then: The task is routed to the laptop; the laptop executes it; and the result is returned to FRIDAY.
Fail if: the task is routed elsewhere, the laptop does not execute it, or the result is not returned.

AC-02 — Laptop automation is honest
Given: The owner's laptop is paired and available.
When: A laptop automation task is requested and the laptop cannot complete it.
Then: FRIDAY reports the failure honestly, and does not claim success or silently substitute another host.
Fail if: the failure is hidden, success is claimed, or another host is substituted silently.

AC-03 — Blocked state is explicit
Given: The owner's laptop is closed/unavailable.
When: A laptop automation task is requested.
Then: The task is recorded as BLOCKED with the dependency named, and no workaround is attempted.
Fail if: a workaround is attempted, or the blocked state is not recorded.

Connector evidence: No connector check applies. The laptop is outside the connector's workspace and outside the FRIDAY-Server host authority. Coordinator bridge check required: none until the owner reopens and pairs the laptop.

Connector-verified vs bridge-check summary
Connector-verified: FRIDAY/ code layout (FRIDAY/voice/server.py voice entry point); 31 FRIDAY unit tests in FRIDAY/tests/ and 13 in FRIDAY/voice/tests/ under Python 3.13 venv; FRIDAY/tests/test_chat.py pool-cooldown and FRIDAY journal cases; current FRIDAY journal recorded as 4.2 MB; inactive/unmaintained FRIDAY duplicate under FRIDAY-legacy/; web application under FRIDAY/web/; workspace on main at 0d3e7a4e4.
Still needs the coordinator's FRIDAY-Server bridge check: systemctl status friday.service; current deployed commit; voice-worker process; LiveKit token endpoint; live host journal; and for each record the exact implementation and merged commit (VOI-004 recovery path; VOI-005 Groq candidate list and validity check; FRD-017 subject-shaped retry implementation; VOI-009 Gemini-only voice configuration; WEB-002 production host and deployed commit). LAP-001 needs no bridge check until the owner reopens and pairs the laptop.

Batch 1b — Part 1 disposition table
| # | Legacy record | Disposition | Successor / grouping | Final reason or boundary |
| 1 | TASK-VOI-004 | RECREATE | TASK-VOI-004-R1 | Rebuild proof for bounded Gemini-only recovery, context continuity, one greeting, and healthy-session criteria. |
| 2 | TASK-VOI-005 | RECREATE | TASK-VOI-005-R1 | Narrow to key resolution, candidate validity, cooldown/keeper behaviour and honest failure. Remove the provider-cooldown behaviour to TASK-REL-010. |
| 3 | TASK-FRD-017 | RECREATE | TASK-FRD-017-R1 | Fresh live Memora proof of the subject-shaped retry after primary/variant misses, plus an honest negative control. |
| 4 | TASK-VOI-009 | RECREATE | TASK-VOI-009-R1 | Verify the active voice path is Gemini-only, with a safe prerecorded outage notice and no executable action during an outage. |
| 5 | TASK-WEB-002 | RECREATE | TASK-WEB-002-R1 | Re-prove the current application foundation and working Talk/voice entry; do not require the superseded design. |
| 6 | TASK-LAP-001 | RECREATE — BLOCKED | TASK-LAP-001-R1 | Laptop automation depends on the owner reopening and pairing the laptop. Remains non-claimable until then. |
| 7–19 | TASK-FRD-CERT-B1B-01 | CERTIFY | (13 members) | Certify the 13 FRIDAY behaviours with fresh probes and individual member evidence. |
| 20–25 | TASK-VOI-CERT-B1B-02 | CERTIFY | (6 members) | Certify the 6 voice behaviours with fresh LiveKit evidence and owner real-use acceptance. |
| 26 | TASK-WEB-001 | CLOSE — superseded | TASK-WEB-002 | Original website redesign was replaced by the owner's same-day second mandate; preserve history, do not inherit its old verification. |
| 27 | TASK-VOI-003 | CLOSE — superseded | TASK-VOI-004 | Its own acceptance did not pass; recovery, key handling, delegation and conversation behaviour move to the VOI-004/005/006/007 successors. |

Pool-release conditions
1. No member is releasable yet: the design pass does not make any record releasable. Each recreation and certification member still needs creation by Muse, Gemini's gate, and fresh live proof before pool release.
2. Gemini gates after this design pass: Gemini must gate each of the 6 recreations, the 2 certification group designs, the 2 superseded closures and the 3 omitted-record dispositions before any pool release.
3. The host-authority rule and the five-key evidence contract are conditions of release: any record whose live proof targets Oracle S1's FRIDAY copy, or which accepts "no CI run exists" as CI evidence, is not releasable.
4. The evidence snapshot used here (main at 0d3e7a4e4) is older than the YAML's recorded board snapshot: Muse must re-check the current board state before creating these records.

Ready for Part 2.

================ PART 2 ================

Batch 1b — Part 2

The batch contains 27 legacy records: six recreations, 19 certification members, and two superseded records. The two BATCH_CERTIFY group containers are coordination records, not additional legacy records. The three omitted VERIFIED records raise the total legacy scope in this lane to 30 legacy records.

The attached YAML confirms the structural defect: both group-level AC sets bind to a batch result, while each of the 19 member records only points back to a shared AC assertion. More importantly, both groups explicitly allow a "no CI run exists" finding to stand in for a CI link. I'm removing that waiver and making member-level results non-inheritable. The live connector reports the working tree on main at 0d3e7a4e4; the YAML's recorded source-board snapshot is older, so I'm treating it as a design snapshot rather than the current board state.

1. Corrections that apply to both certification groups

Replace the evidence contract
The YAML's existing diff / ci_link / deploy_proof / live_probe_output / non_author_verdict fields should be replaced with the exact five-key contract:
evidence:
  merged_commit_sha: "<40-character SHA>"
  ci_run_url: "<GitHub Actions run URL>"
  deploy_proof: "<deployment proof — host, commit, timestamp>"
  live_behavioral_probe: "<probe name, result, timestamp>"
  independent_verdict: "<non-author verdict, reviewer, timestamp>"

No "no CI run exists" exception. Both groups currently permit a documented no-run finding to count as CI evidence. Delete that wording in evidence_contract. A no-run finding is a recorded gap, not a PASS.

For every member:
1. Resolve the exact merged commit that supplies the implementation under test.
2. Backfill a real Actions run that tests that commit. The run's logs or artifact must identify the actual tests run and their result.
3. Record the deployment proof for the same implementation and the relevant production host.
4. Run the member's fresh behavioural probe.
5. Obtain an independent verdict from someone other than the task owner.

For an event-only record such as TASK-VOI-007, use the merged commit of the deployed voice implementation that the event tests. Run the appropriate CI verification against that SHA. Do not invent a task-specific code change, and do not waive CI because the event itself changed no code. Until all five keys exist, the member remains INCOMPLETE / BLOCKED, not certified.

Shared group rule: each member gets its own evidence object and PASS/FAIL/INCOMPLETE verdict. A green batch summary cannot turn a failed or incomplete member green. A failed member leaves the group and becomes its own fix task. A superseded member is closed explicitly; it is never counted as a behavioural PASS.

2. TASK-FRD-CERT-B1B-01 — FRIDAY chat and core behaviours
BATCH_CERTIFY · 13 members, Size L · 9–10 hours
Claim: "The thirteen behaviours listed below still hold on the authoritative FRIDAY-Server. Each member receives its own fresh result and evidence pack. The group is not passed by a combined […]" [tail truncated in page view]
- task_class: live_service
- target_host: FRIDAY-Server
- scoreboard_tier: P0_SCOREBOARD for the group; preserve each member's original tier.
- live_proof_route: production FRIDAY chat/history endpoints, browser-rendered console, FRIDAY journal and deployed we […] [tail truncated in page view]
- evidence_destination: one host JSON receipt with 13 independently scored entries, plus a separate five-key evidence obje […] [tail truncated in page view]

Individual member acceptance criteria — Each row below is a separate member AC. Its result must be recorded against the named legacy ID; the […] [tail truncated in page view]

| Member / size | Given | When | Then — PASS condition | Failure condition |
| TASK-REL-010 · 1.0h M | Pool state includes a persisted cooldown and a deterministic isolated fault fixture for provider exh […] | A live chat turn runs while one eligible provider is cooling/exhausted; an isolated replay makes bot […] | Cooldown read-back is capped at 1,800 seconds; the live chat turn is served by an eligible provider rather than terminating at CREDENTIAL_EXHAUSTED. In the isolated replay, the timezone fast path still returns the correct requested local time with […] | Cooldown exceeds the cap, the live turn dies on exhaustion, or the offline-timezone replay loses the […] |
| TASK-REL-012 · 0.75h S | A production conversation contains at least 12 persisted exchanges. | The actual console history restore runs in a browser. | Exactly the 12 stored exchanges are received and rendered in the restored conversation; the test inspects the visible DOM, not only the API payload. | The UI renders fewer or more than the stored exchanges, truncates at six, or the proof only checks t […] |
| TASK-REL-025 · 0.75h S | A controlled concurrency fixture can issue at least 10 chat turns with distinct request identities. | The turns are submitted concurrently against live FRIDAY. | All complete without an attributable HTTP 500 or InvalidStateTransitionError; responses and turn identities remain correctly associated. | Any attributable 500, state-transition exception, cross-turn response corruption or missing completi […] |
| TASK-REL-027 · 0.5h S | A benign test tool is configured to fail with a known error. | FRIDAY executes a turn that invokes the failing tool. | The owner-facing response is sanitized and honest; it contains no raw provider/tool exception or sen […] | Raw error leakage, false success, or agent/tool noise treated as a user memory. |
| TASK-REL-029 · 1.0h M | A run-unique set of marker exchanges has been persisted through live chat. | In an announced quiet window, the authoritative FRIDAY.service is restarted and history is fetched again. | Every marker exchange remains available after restart; the journal shows successful boot hydration. | Any marker is lost or the service comes back without the expected history hydration. |
| TASK-REL-039 · 0.75h S | A harmless tool action can expose a durable side-effect count and the chat turn has a stable per-con […] | The identical submission is replayed twice with the same identity, followed by a distinct-context co […] | The duplicate same-context submission produces exactly one side effect and carries its task_context in the trace; a distinct-context action is not incorrectly suppressed. | Duplicate side effect, missing context trace, or suppression of a valid new-context action. |
| TASK-REL-040 · 0.5h S | The live chat route and get_time_date fast path are available. | Ask "what time is it in Tokyo", then ask a compound joke-and-time question. | The first uses the fast path and returns the correct Tokyo time for the probe instant. The compound […] | Wrong time, wrong route, or the compound request is incorrectly short-circuited. |
| TASK-REL-041 · 1.0h M | A set of at least 20 unique marker turns can be submitted in parallel. | The concurrent write-through battery runs and history is read back. | Every submitted marker is retrievable; no ORA-00060 or ORA-00054 deadlock failure occurs during the proof window. | Any missing marker, duplicate/corrupt exchange, or relevant deadlock error. |
| TASK-REL-044 · 0.75h S | A simple chat request and a genuinely multi-step request are prepared. | Submit both during the same proof window. | The simple request is served on FRIDAY's own configured provider path without Inference escalation; […] | Incorrect escalation boundary, missing route trace, or a degraded peer being represented as successf […] |
| TASK-FRD-006 · 0.75h S | Memora is available and a unique harmless memory-recall fixture has been written. | A controlled memory_recall request is issued through live FRIDAY. | Positive evidence shows the request routed to Memora and a real Memora result returned. The journal […] | No peer dispatch, wrong peer, fabricated result, or a broad broadcast used instead of capability-dir […] |
| TASK-FRD-014 · 0.5h S | A new, unique fact is written through normal live chat and the primary recall path is selected. | Ask for that fact using a direct recall question. | FRIDAY returns the exact stored fact on the primary draw, with evidence of the primary path. | Missing, paraphrased or invented fact; or a retry-draw result is incorrectly counted as proof of thi […] |
| TASK-FRD-021 · 0.75h S | A current read-only Stratex snapshot is available from the authoritative Stratex host. | Ask FRIDAY for the Stratex portfolio status. | The answer matches the snapshot's actual figures, the snapshot path and freshness are recorded, and […] | Figures differ, freshness is not established, data is invented, or the read triggers an execution pa […] |
| TASK-UI-FONTS-001 · 0.5h S | The current production page and its actually referenced font assets are identified. | Load the production console in a browser and inspect computed styles plus all referenced WOFF2 netwo […] | The current UI actually computes the intended Inter body and Space Grotesk display fonts, and every WOFF2 asset required by that page returns HTTP 200 with a font content type. | A required font falls back, any required asset fails, or evidence is limited to a local build. Do not […] <link rel=preload> tags if the current build legitimately loads a face through CSS. |

Scope clarification: TASK-REL-010 must not silently drop the offline-timezone portion of its original claim. The isolated replay above […] [tail truncated in page view]

Group-level gates binding to all 13 members
| Shared gate | Given / When / Then | Failure condition |
| G1-AC-01 — fresh member probes | Given the live FRIDAY service, when the full suite runs, then the receipt contains exactly 13 indivi […] | Missing member result, reused stale evidence, health-only evidence or one member's result used to in […] |
| G1-AC-02 — CI per merged commit | Given the resolved merged implementation SHA for each member, when the CI backfill is performed, the ci_run_url points to a real Actions run that tested that SHA and includes the relevant tests. Members sharing a […] | No run, unrelated run, unverified SHA, or a run that did not execute the needed tests. The member is […] |
| G1-AC-03 — deployment and live proof | Given the deployed implementation and target host, when deployment and live probes are reconciled, t […] | Deployment SHA mismatch, missing deploy record, stale probe or proof against Oracle S1 instead of th […] |
| G1-AC-04 — independent verdict | Given all member evidence, when a non-author verifier reviews the receipt, then every member receive […] | Author self-certification, group-only verdict, or a failing/incomplete member carried as PASS. |

Group sizing: L, 9–10 hours. The source estimate of six hours is too tight for 13 independent probes, a browser-ren […] [tail truncated in page view]

3. TASK-VOI-CERT-B1B-02 — FRIDAY voice-session behaviours
BATCH_CERTIFY · 6 members, Size L · 7–8 hours
Claim: "The six historical voice behaviours still work on the authoritative FRIDAY-Server voice line, with fresh evidence from real LiveKit calls and the production token route. A harness tr […]" [tail truncated in page view]
- task_class: live_service
- target_host: FRIDAY-Server
- target_service: FRIDAY voice worker / LiveKit and token endpoint
- scoreboard_tier: P0_SCOREBOARD
- live_proof_route: token-endpoint read-back followed by a verifier-driven production LiveKit acceptance battery.
- evidence_destination: six independent member receipts plus transcripts, worker journal extracts, timing data and per-mem […] [tail truncated in page view]

Individual member acceptance criteria
| Member / size | Given | When | Then — PASS condition | Failure condition |
| TASK-VOICE-ROOM-001 · 0.75h S | A fresh production voice call is initiated. | Join the call and inspect room participants, tracks and audio onset. | One unique per-call room has exactly one FRIDAY remote agent/audio track; FRIDAY's greeting is audib […] | Duplicate agent/track, silent line, wrong room, no measured audio onset, or exceeding the benchmark […] |
| TASK-VOICE-DISPATCH-001 · 0.75h S | The production token endpoint is asked for a fresh room token. | Decode the returned JWT and use that token to join the room. | The token carries the configured FRIDAY agent dispatch (roomConfig.agents); the actual worker joins the same room and produces audio. Accept only a documented supported disp […] | agent_dispatch=none, bare join token without worker dispatch, wrong agent name, or a token that appears valid while the […] |
| TASK-VOI-006 · 1.25h M | The live Stratex snapshot is captured as the numeric answer key. | Ask FRIDAY by voice for the Stratex portfolio status. | FRIDAY speaks substantive figures that match that snapshot; the complete request-to-answer latency i […] | Missing or mismatched figures, stale snapshot presented as current, no latency measurement, or an em […] |
| TASK-VOI-007 · 1.5h M | A fresh five-turn conversation fixture is ready: greeting, remember, recall, Stratex delegation and […] | Run the complete conversation in one production voice session. | Each turn receives an audible answer, the remembered fact is recalled correctly, delegation contains […] | Any unanswered, inaudible, incomplete or fabricated turn; broken continuity; or a transcript that do […] |
| TASK-VOI-008 · 1.0h M | The deployed worker has been idle for the agreed observation interval. | Read back the running executor configuration and make the first call after idle. | The running worker has the warmed thread executor (num_idle_processes = 1) and prewarm path in force. The first-audio onset is measured under the same timing definition as t […] | Config only exists in source but not running worker, prewarm is absent, or first-audio onset is not […] |
| TASK-FRD-015 · 1.25h M | A safe harness utterance is prepared so STT emits two final fragments 2–3 seconds apart. | Deliver the fragments into the voice pipeline. | No action is taken on the first fragment alone. The recombined complete utterance results in exactly […] | Premature action on the first fragment, two actions, missing final action or stored content that dif […] |

Group-level gates binding to all 6 members
| Shared gate | Given / When / Then | Failure condition |
| V1-AC-01 — fresh live battery | Given the production voice line and a calm test window, when the battery runs, then the receipt cont […] | Any missing member, health-only proof, or an assertion inferred from another member's successful cal […] |
| V1-AC-02 — CI per merged commit | Given each member's actual deployed implementation SHA, when CI backfill runs, then ci_run_url identifies a real Actions run for that SHA that executes the applicable tests. For TASK-VOI-007, use the deployed voice implementation's merged SHA and run its relevant test suite against that SHA. | No run or no demonstrated test execution for the referenced SHA. Member stays INCOMPLETE. |
| V1-AC-03 — deployment proof | Given the production voice worker and token route, when deployment evidence is reconciled, then the […] | Missing/mismatched deploy evidence or proof from the wrong host. |
| V1-AC-04 — owner language and real-use acceptance | Given the owner's actual production use, when the owner greets FRIDAY in English or Telugu and speak […] | Incorrect language behaviour or no owner real-use re-test. Automated transcripts, latency scorers an […] |
| V1-AC-05 — independent verdict | Given all six evidence packs and owner acceptance, when a non-author verifier reviews the battery, t […] | Batch-only verdict, author self-approval or any incomplete member represented as PASS. |

Group sizing: L, 7–8 hours. The original five-hour estimate did not leave enough room for token-dispatch inspection […] [tail truncated in page view]

4. The two CLOSE_SUPERSEDED records

TASK-WEB-001 — CLOSE_SUPERSEDED by TASK-WEB-002
The original voice-first website redesign was replaced by the owner's same-day second mandate: rebui […] TASK-WEB-002-R1.
Closure conditions: retain the original VERIFIED/history record; link the successor; do not inherit WEB-001's old 16/16 […] [tail truncated in page view]

TASK-VOI-003 — CLOSE_SUPERSEDED by TASK-VOI-004
VOI-003's own acceptance did not pass: greeting/session pinning had partial success, but recall, for […] [tail truncated in page view]
Closure conditions: do not relabel VOI-003's failed acceptance as a pass. Preserve the failed historical result and poin […]
Coverage mapping:
- session pinning, context-preserving rebuild and no duplicate greeting → TASK-VOI-004-R1
- provider/key selection and recovery boundaries → TASK-VOI-005-R1
- substantive spoken Stratex delegation → TASK-VOI-006 in the voice certification group
- remember/recall and joke in a complete call → TASK-VOI-007 in the voice certification group
- forget behaviour → add an explicit forget-then-recall-negative check to the VOI-004 successor accept […] [tail truncated in page view]
The last item is a coverage condition, not evidence that VOI-003 passed. If that check is not includ […] [tail truncated in page view]

5. Dispositions for the three omitted VERIFIED records
| Record | Grade | Reason and required acceptance boundary |
| TASK-WF-006 | CERTIFY | The board records the zero-test false-success repair, missing-workspace failure, provider-outage no- […] all_passed=true outcome into a failing/partial result with test discovery failure. Certify the truthfulness boundary […] |
| TASK-UI-LIVING-001 | CLOSE — superseded | The original Living Universe design was deployed and live-reviewed, but it is no longer the intended […] TASK-UI-LIVING-002 iterated that design; the owner subsequently rejected the lag/performance cost and directed a minima […] TASK-UI-MINIMAL-001 records the replacement: removal of decorative rAF/canvas/pointer tracking, compact chat, reduced mo […] |
| TASK-UI-LIVING-002 | CLOSE — superseded | Round 2 had a positive VLM design review and production screenshot verification, but the owner then […] TASK-UI-MINIMAL-001 is the successor and records the minimal theme and motion-budget change as live-verified. Close the […] |

The connector's ACTIVITY_LOG.md records the round-2 review and production verification, followed by the owner's rejection of the lag […] TASK-UI-MINIMAL-001 as VERIFIED with its production evidence. For WF-006, WORK_BOARD.yaml records the specific truthfulness repair and the remaining CSV workflow work as a separate, unresolv […] [tail truncated in page view]

6. Final disposition table — all 30 legacy records
The original 27 are listed first. The three omitted VERIFIED records follow. The two BATCH_CERTIFY container tasks are group tasks, not additional legacy IDs, so they are defined above but are not counted as extra rows here.
| # | Legacy record | Disposition | Successor / grouping | Final reason or boundary |
| 1 | TASK-VOI-004 | RECREATE | TASK-VOI-004-R1 | Rebuild proof for bounded Gemini-only recovery, context continuity, one greeting, and healthy-session criteria. |
| 2 | TASK-VOI-005 | RECREATE | TASK-VOI-005-R1 | Narrow to key resolution, candidate validity, cooldown/keeper behaviour and honest failure. Remove the provider-cooldown behaviour to TASK-REL-010. |
| 3 | TASK-FRD-017 | RECREATE | TASK-FRD-017-R1 | Fresh live Memora proof of the subject-shaped retry after primary/variant misses, plus an honest negative control. |
| 4 | TASK-VOI-009 | RECREATE | TASK-VOI-009-R1 | Verify the active voice path is Gemini-only, with a safe prerecorded outage notice and no executable action during an outage. |
| 5 | TASK-WEB-002 | RECREATE | TASK-WEB-002-R1 | Re-prove the current application foundation and working Talk/voice entry; do not require the superseded design. |
| 6 | TASK-LAP-001 | RECREATE — BLOCKED | TASK-LAP-001-R1 | Laptop automation depends on the owner reopening and pairing the laptop. Remains non-claimable until then. |
| 7 | TASK-REL-010 | CERTIFY | TASK-FRD-CERT-B1B-01 | Pool cooldown/failover plus isolated offline-timezone replay; both portions must pass. |
| 8 | TASK-REL-012 | CERTIFY | TASK-FRD-CERT-B1B-01 | Browser-rendered restoration must show every stored exchange, not only the API payload. |
| 9 | TASK-REL-025 | CERTIFY | TASK-FRD-CERT-B1B-01 | Fresh concurrent-turn proof with no attributable state-transition 500s or response corruption. |
| 10 | TASK-REL-027 | CERTIFY | TASK-FRD-CERT-B1B-01 | Controlled tool-failure proof of sanitized, honest user-facing response and no false memory. |
| 11 | TASK-REL-029 | CERTIFY | TASK-FRD-CERT-B1B-01 | Marker history must survive a planned FRIDAY-Server service restart. |
| 12 | TASK-REL-039 | CERTIFY | TASK-FRD-CERT-B1B-01 | Same-context duplicate is idempotent; distinct-context control still executes. |
| 13 | TASK-REL-040 | CERTIFY | TASK-FRD-CERT-B1B-01 | Positive Tokyo clock fast-path and compound-query negative control. |
| 14 | TASK-REL-041 | CERTIFY | TASK-FRD-CERT-B1B-01 | Twenty-plus parallel history writes must all be retrievable without relevant Oracle deadlock errors. |
| 15 | TASK-REL-044 | CERTIFY | TASK-FRD-CERT-B1B-01 | Simple/complex routing boundary; degraded Inference must be reported honestly. |
| 16 | TASK-FRD-006 | CERTIFY | TASK-FRD-CERT-B1B-01 | Positive capability-directed memory_recall to Memora with a real peer result. |
| 17 | TASK-FRD-014 | CERTIFY | TASK-FRD-CERT-B1B-01 | Verbatim recall on the primary draw; retry path remains separately covered by FRD-017. |
| 18 | TASK-FRD-021 | CERTIFY | TASK-FRD-CERT-B1B-01 | Actual fresh Stratex snapshot answer; no live execute round-trip; stale data fails honestly. |
| 19 | TASK-UI-FONTS-001 | CERTIFY | TASK-FRD-CERT-B1B-01 | Verify the current UI's actual Inter and Space Grotesk font assets and computed styles. Do not rely […] [tail truncated in page view] |
| 20 | TASK-VOICE-ROOM-001 | CERTIFY | TASK-VOI-CERT-B1B-02 | One unique LiveKit room, one FRIDAY agent/audio track, audible greeting and correct teardown. |
| 21 | TASK-VOICE-DISPATCH-001 | CERTIFY | TASK-VOI-CERT-B1B-02 | Token must dispatch the worker; reject agent_dispatch=none and silent bare-room joins. |
| 22 | TASK-VOI-006 | CERTIFY | TASK-VOI-CERT-B1B-02 | Spoken Stratex delegation must include actual snapshot figures and measured latency. |
| 23 | TASK-VOI-007 | CERTIFY | TASK-VOI-CERT-B1B-02 | Re-run the full five-turn conversation. No CI waiver because the original record was event-only; CI […] [tail truncated in page view] |
| 24 | TASK-VOI-008 | CERTIFY | TASK-VOI-CERT-B1B-02 | Running worker must have warm executor/prewarm and improved first-audio onset against the recorded c […] [tail truncated in page view] |
| 25 | TASK-FRD-015 | CERTIFY | TASK-VOI-CERT-B1B-02 | Split STT fragments must recombine before action; exactly one action on the complete utterance. |
| 26 | TASK-WEB-001 | CLOSE — superseded | TASK-WEB-002 | Same-day second owner mandate rebuilt the site; preserve WEB-001's historical verification but do no […] [tail truncated in page view] |
| 27 | TASK-VOI-003 | CLOSE — superseded | TASK-VOI-004 plus VOI-005/006/007 coverage | Its own acceptance failed. Recovery, key handling, delegation and conversation behaviour move to the […] [tail truncated in page view] |
| 28 | TASK-WF-006 | CERTIFY | Existing verified record | Truthfulness repair is implemented and live-verified; certify that boundary only. Do not mark the se […] [tail truncated in page view] |
| 29 | TASK-UI-LIVING-001 | CLOSE — superseded | TASK-UI-MINIMAL-001 | Original maximalist UI was replaced following the owner's performance and design directive. |
| 30 | TASK-UI-LIVING-002 | CLOSE — superseded | TASK-UI-MINIMAL-001 | Round 2 was replaced after the owner rejected the laggy direction; preserve its history, but do not […] [tail truncated in page view] |

Final controls before Muse creates these records
1. No member is claimable as certified yet. [CERTIFY] means a certification task with fresh proof still required; it does not mean this design pass has ma […] [tail truncated in page view]
2. No CI waiver: a missing Actions run means ci_run_url is missing, and the member remains INCOMPLETE. Backfill against the actual merged commit being deplo […] [tail truncated in page view]
3. No inherited verification: old VERIFIED status, old deployment records, and the batch container's green state never replace an […] [tail truncated in page view]
4. Keep host authority explicit: production proof targets FRIDAY-Server; Oracle S1's FRIDAY copy remains stopped/disabled. The connector's workspace status and public heal […] systemctl inspection or a voice-behaviour acceptance test. [tail truncated in page view]
5. No board mutations were made in this design response. Gemini should gate the two group designs, both closure mappings and the three omitted-record disposi […] [tail truncated in page view]

================ END OF CHATGPT'S REPLY ================

Headline counts for Muse: 30 legacy records in this lane — 6 RECREATE (1 of them, LAP-001, BLOCKED on the owner's closed laptop), 20 CERTIFY (13 in FRD-CERT-B1B-01, 6 in VOI-CERT-B1B-02, plus WF-006), 4 CLOSE — superseded (WEB-001, VOI-003, UI-LIVING-001, UI-LIVING-002). Group sizes were raised by ChatGPT: FRD-CERT-B1B-01 is L, 9–10 hours (not the file's 6), and VOI-CERT-B1B-02 is L, 7–8 hours (not the file's 5). Both defects identified in the follow-up are fixed in the design: every one of the 19 certify members now has its own individual acceptance criteria plus group-level gates, and the "no CI run exists" exception is deleted — a missing CI run is a missing evidence piece, backfilled per merged commit, and a member stays INCOMPLETE without it. The full reply is in the chat "Reverification programme design" at https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861 (tab t1, left open). Next step per the fixed pipeline: Muse creates from this design, then Gemini gates before any pool release.


---

## RECOVERY — untruncated source texts + WF-006 fresh design (2026-12-04)

- **Recovered:** 2026-12-04, ChatGPT lane 1 ("Reverification programme design", https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861), re-delivery from its `batch1b_friday_recreations.yaml` source records.
- **What this supersedes:** the truncated Part 2 passages above for TASK-FRD-CERT-B1B-01 (§2), TASK-VOI-CERT-B1B-02 (§3), TASK-WEB-001 and TASK-VOI-003 (§4) — every cell there ending in `[…]` is superseded by the verbatim texts below. The original truncated text above is NOT overwritten or deleted; it stands as the historical delivery, and this section is the governing source text.
- **Caveat (ChatGPT's own, recorded verbatim in the delivery below):** it could not verify the recovered YAML is byte-for-byte identical to its earlier (truncated) reply — the recovered text is the verbatim YAML source record from its `batch1b_friday_recreations.yaml`.
- **TASK-WF-006-R1:** NOT recovered — ChatGPT could not locate it in its sources, and no full original ever existed (the original pass produced a disposition-table row only). The second sub-section below is a FRESH design pass (2026-12-04), explicitly not a recovered original.
- **Filed into UNIVERSAL_TASKS.yaml:** 2026-12-04, in the Batch 1b revision application (GATE_BATCH1B_REVISION_APPLICATION.md). Where the recovered source and the filed universal records differ, the FILED records govern: the filed FRD-CERT-B1B-01 AC-02 carries the corrected strict CI wording (the recovered source's AC-02 still allowed an explicit "no CI run exists" finding — the waiver the design pass deleted), and the filed VOI-CERT-B1B-02 evidence_contract carries the no-CI-waiver correction (the recovered source's contract still had the VOI-007 exception). Group hours in the recovered source (FRD 6h/L, VOI 5h/M) are superseded by the design-pass raises and the gate's split sizing.

### Recovered verbatim texts (PART 1–PART 4 of the 2026-12-04 re-delivery)

I located the original batch1b_friday_recreations.yaml source. It contains complete task records for TASK-FRD-CERT-B1B-01 and TASK-VOI-CERT-B1B-02, plus the exact one-line closure records and their original evidence summaries for TASK-WEB-001 and TASK-VOI-003.

One limitation: I could not locate TASK-WF-006-R1 in the accessible conversation or Library sources. I will not invent its acceptance criteria or present a reconstruction as verbatim. Also, the recoverable text below is the verbatim YAML source record; I cannot verify that it is byte-for-byte identical to the earlier assistant reply that contained truncation markers.

PART 1 — TASK-FRD-CERT-B1B-01
YAML
  - task_id: TASK-FRD-CERT-B1B-01
    legacy_id: "GROUP:B1B-13"
    legacy_source_ids: [TASK-REL-010, TASK-REL-012, TASK-REL-025, TASK-REL-027, TASK-REL-029, TASK-REL-039, TASK-REL-040, TASK-REL-041, TASK-REL-044, TASK-FRD-006, TASK-FRD-014, TASK-FRD-021, TASK-UI-FONTS-001]
    source_board_state: VERIFIED
    original_status: VERIFIED
    original_evidence_summary: "Thirteen FRIDAY chat/core live fixes graded WEAK by the Gemini audit (batches 1a/1b/2a/2b) under one shared pattern: substantive live behavioural evidence underneath, each missing exactly the non-author verdict and the CI link (all predate the 2025-11-25 paired-verification rule), and all stale / pre-move. Grouped per v1.1 amendment 1 (BATCH_CERTIFY, 5-15 same-host tasks)."
    audit_grade: WEAK
    audit_gap: "Per member: missing non-author verdict + missing CI link; live evidence stale (Nov 13-17) and produced on Server 1, so each member's behavioural assertion is re-probed fresh on FRIDAY-Server."
    record_disposition: ACTIVE_RECREATE
    group_role: BATCH_CERTIFY_GROUP_TASK
    title: "Batch-certify thirteen legacy FRIDAY chat & core fixes on FRIDAY-Server: fresh per-task behavioural assertions, CI links, and independent verdicts"
    lane: FRIDAY
    affected_agents: [FRIDAY, MEMORA, STRATEX]
    component: "FRIDAY chat brain, provider pool, history store, recall seam, routing policy, console + site assets (FRIDAY-Server)"
    task_type: RELIABILITY
    task_class: live_service
    priority: P0
    scoreboard_tier: P0_SCOREBOARD
    author: "Muse (Head Manager)"
    worker_queue: FRIDAY
    assigned_worker: null
    dependencies:
      - dependency: "FRIDAY + FRIDAY chat live on FRIDAY-Server; GitHub API read access for the CI-link backfill"
        owning_lane: FRIDAY
        required_state: DEPLOYED
        independence: "Member assertions are independent; a member that fails its assertion leaves the group and becomes its own fix task."
    dependency_status: READY
    problem_statement: "Thirteen real FRIDAY fixes sit in verification limbo: genuine live evidence, but stale, pre-move and self-attested, so under the current bar none of them counts. Rebuilding each as a separate 2-6h task would burn the fleet on paperwork; leaving them WEAK leaves FRIDAY's chat foundations — memory, history, routing, provider failover — formally unproven on the host she actually runs on."
    user_impact: "These records carry the behaviours the owner uses every day he talks to FRIDAY: she remembers, she recalls verbatim, her history survives restarts, her answers carry real Stratex figures, and her providers fail over instead of dying. Certifying them converts FRIDAY's most-used legacy claims into countable, independently verified facts on FRIDAY-Server."
    desired_outcome: "A single host JSON receipt on FRIDAY-Server asserts every one of the thirteen legacy IDs individually against a fresh behavioural probe, each member gains its CI link, and a non-author verifier signs the batch — or names the members that fail and must be split out."
    original_claim: "Thirteen legacy VERIFIED records (see legacy_source_ids) whose live fixes were self-verified in the Nov 13-17 era."
    canonical_claim: "When a non-author verifier runs the per-member behavioural assertions against the live FRIDAY on FRIDAY-Server, every member task's claimed behaviour must still hold (pool failover armed with clamped cooldowns, history complete and restart-durable, concurrency races closed, replies hygienic, clock/routing policies in force, recall verbatim, snapshot answers served, fonts served), satisfying: the host JSON receipt contains one explicit PASS/FAIL assertion per legacy_id with its probe output, without any member being certified on a health check, a process-up signal, or its stale legacy evidence alone."
    scope_in: "The thirteen member assertions listed in this record; CI-link backfill for the thirteen legacy PRs via the read-only GitHub API; the batch verdict."
    scope_out: "No code changes (a failed assertion spawns its own fix task); the retry-draw recall path is proven separately in TASK-FRD-017-R1 (this group asserts only the primary-draw verbatim behaviour for FRD-014); the voice-session legs of these behaviours are asserted in TASK-VOI-CERT-B1B-02."
    expected_deliverables: "Host JSON receipt on FRIDAY-Server asserting each legacy_id individually; per-member CI run links; batch non-author verdict; split-out fix tasks for any FAIL member."
    estimated_worker_hours: 6
    size_band: L
    sizing_rationale: "One parameterized probe suite run once on one host (chat probes, a restart-survival leg, a parallel-load leg), plus CI backfill and verdict handling for thirteen members — the v1.1 BATCH_CERTIFY shape, sized as a single task instead of thirteen separate ones."
    implementation_approach: "Run the thirteen assertions as one probe suite against live FRIDAY on FRIDAY-Server (chat endpoint, history endpoint, journal, production site assets); write the JSON receipt; backfill CI links from the GitHub API; obtain the non-author verdict per member."
    affected_files_or_services: ["FRIDAY chat service (FRIDAY-Server)", "FRIDAY provider pool + history store (FRIDAY-Server)", "FRIDAY production website assets (FRIDAY-Server)"]
    test_fixtures: "Live chat sessions; novel remember-facts unique to the run; a >=12-exchange history fixture; the production site's preloaded font URLs"
    resource_requirements: "Bridge access to FRIDAY-Server; read-only GitHub API access for CI runs of the legacy PRs; one FRIDAY.service restart slot for the REL-029/REL-041 legs"
    risk_level: LOW
    rollback_plan: "Probes are read-only except the suite's own seeded test facts (forgotten and read back absent) and one planned FRIDAY.service restart for the history-survival legs, executed in a quiet window with the pre-restart state snapshotted."
    member_assertions:
      - legacy_id: TASK-REL-010
        assertion: "Provider-pool resilience is in force on FRIDAY-Server: the live pool state read-back shows persisted cooldowns clamped to <= 1800s (never the ~20h incident shape), and a live chat turn issued while at least one pool key sits in cooldown is answered successfully by an eligible provider, with the journal showing the chain serving rather than dying on CREDENTIAL_EXHAUSTED. (The offline-timezone sub-leg was never live-exercised — it needs both providers down — and is flagged for Gemini as a possible split-out; it is NOT asserted here.)"
      - legacy_id: TASK-REL-012
        assertion: "Console history restore is complete: a session with >= 12 stored exchanges is fetched through the production history path and the restored/rendered exchange count equals the stored count (12 of 12 — not the truncated 6 of the original defect), verified from the history payload the console actually receives."
      - legacy_id: TASK-REL-025
        assertion: "The InvalidStateTransitionError race stays closed: a barrage of >= 10 concurrent chat turns against live FRIDAY completes with zero HTTP 500s attributable to the race and zero InvalidStateTransitionError lines in the FRIDAY journal for the barrage window."
      - legacy_id: TASK-REL-027
        assertion: "Reply hygiene holds: in a controlled turn where a tool fails for real, the owner-facing reply contains no raw provider/tool error text and presents no agent experience noise as a memory; the journal shows the hygiene path taken for the failed tool."
      - legacy_id: TASK-REL-029
        assertion: "Conversation history is durable: N marker exchanges are written through the live chat, FRIDAY.service on FRIDAY-Server is restarted, and the post-restart history read-back contains all N markers, with the boot-hydration line present in the journal."
      - legacy_id: TASK-REL-039
        assertion: "Per-context replay guards hold: the same chat turn submitted twice under the same per-context identity executes its tool side effect exactly once (side-effect count == 1), and the journal trace for the turn carries its task_context."
      - legacy_id: TASK-REL-040
        assertion: "The clock fast path answers place-qualified time questions: 'what time is it in Tokyo' via live chat is answered by the get_time_date fast path (routing metadata shows the fast path taken) with the correct Tokyo time for the probe moment; the compound negative control ('tell me a joke and what time is it in Tokyo') is NOT claimed by the fast path and is served by the cognitive loop, per the record's own live-negative evidence shape."
      - legacy_id: TASK-REL-041
        assertion: "History write-through survives parallel load: a barrage of >= 20 concurrent chat turns completes with zero lost exchanges — every barrage marker is retrievable from the history read-back afterwards — and zero ORA-00060/ORA-00054 deadlock failures surface in the journal for the window."
      - legacy_id: TASK-REL-044
        assertion: "Routing policy is in force: a simple chat turn is served on FRIDAY's own env keys with no Inference escalation in the journal, and a complex multi-step task turn escalates to Inference (journal escalation line present) — both legs in the same proof window."
      - legacy_id: TASK-FRD-006
        assertion: "Peer-escalation routing is disciplined: a controlled memory_recall escalation from live FRIDAY is dispatched only to a peer that serves memory_recall (Memora), and the journal for the proof window shows zero memory_recall/source_repair broadcasts to peers that cannot serve them."
      - legacy_id: TASK-FRD-014
        assertion: "Recall carries the fact verbatim on the primary draw: a novel fact is remembered via live chat ('my favourite colour is <run-unique word>'), then asked for, and the reply contains the exact stored word — the 'safely recorded' without the fact (defect D10) does not recur. (The retry-draw path is asserted in TASK-FRD-017-R1, not here.)"
      - legacy_id: TASK-FRD-021
        assertion: "Read-only Stratex answers are served from the snapshot: 'What is my Stratex portfolio status?' via live chat is answered with the snapshot's figures, and the FRIDAY journal shows the stratex_watch snapshot path taken (with the snapshot age inside its freshness bound) and no live execute round trip for the read."
      - legacy_id: TASK-UI-FONTS-001
        assertion: "The current production FRIDAY site serves its preloaded webfonts: both preloaded woff2 URLs from the live page return HTTP 200 with a font content type from production (a response probe against the live site, not a local serve) — the .gitignore exception-ordering fix's effect, asserted against whatever build production serves today. (Flagged for Gemini: if production's current build no longer preloads these fonts at all, rule this member CLOSE_SUPERSEDED instead.)"
    acceptance_criteria:
      - ac_id: AC-01
        description: "Every member assertion is executed fresh against the live host"
        given: "The live FRIDAY services on FRIDAY-Server"
        when: "The certification probe suite runs"
        then: "Each of the thirteen legacy IDs receives an explicit PASS or FAIL with its probe output recorded"
        measurable_assertion: "The host JSON receipt contains exactly 13 per-legacy_id entries, each with assertion text, probe output excerpt, and PASS/FAIL; no entry rests on /health, process state, or legacy evidence alone"
        evidence_to_capture: "The JSON receipt file (path + hash) and the probe suite output"
        failure_condition: "Any member missing from the receipt, asserted without fresh probe output, or passed on a health/process signal"
      - ac_id: AC-02
        description: "CI links backfilled for every member"
        given: "The thirteen legacy PRs on GitHub"
        when: "The read-only GitHub API backfill runs"
        then: "Each member record gains a real CI run URL (or an explicit 'no CI run exists' finding)"
        measurable_assertion: "13 of 13 members carry either a valid actions/runs URL or a documented no-run finding"
        evidence_to_capture: "Per-member CI link list"
        failure_condition: "Any member left without a link and without a documented finding"
      - ac_id: AC-03
        description: "Independent verdicts recorded; failures split out, never papered over"
        given: "The completed receipt and CI list"
        when: "A non-author verifier reviews the batch"
        then: "Each PASS member gains its independent verdict; each FAIL member is split into its own named fix task and stays uncertified"
        measurable_assertion: "Verdict count == 13; FAIL members have spawned fix-task IDs recorded in the batch record"
        evidence_to_capture: "Verdict lines per member; fix-task IDs for any FAIL"
        failure_condition: "Any member certified by its own author, or any FAIL silently carried as PASS"
    evidence_keys: [diff, ci_link, deploy_proof, live_probe_output, non_author_verdict]
    evidence_contract: "Production verification requires all 5 evidence_keys; the non_author_verdict key must be satisfied by a verifier != the task owner."
    no_auto_inherit_verified: true
    live_proof_route:
      proof_route_id: PR-CERTB1B01-LIVE-01
      proof_mode: PRODUCTION_LIVE
      target_host: FRIDAY-Server
      target_server: FRIDAY-Server
      target_service: "FRIDAY chat service, provider pool, history store, production website"
      target_environment: production
      entrypoint: "Production chat + history endpoints, the FRIDAY journal, and the live production site, probed by the certification suite"
      trigger: "Verifier-executed certification run, including one planned FRIDAY.service restart for the history legs"
      input_fixture: "The thirteen member assertions in this record; live FRIDAY state plus the suite's seeded test facts"
      expected_observable_result: "A host JSON receipt with one PASS/FAIL assertion per legacy_id, each backed by fresh probe output"
      verification_method: "Non-author verifier runs or witnesses the suite and signs per-member verdicts"
      evidence_destination: "Host JSON receipt on FRIDAY-Server + batch evidence pack on the board record"
      safety_constraints: "Seeded facts are novel and harmless and are forgotten afterwards; the single service restart is planned, announced in the run log, and executed in a quiet window; no config edits; credentials never printed"
      cleanup_procedure: "Forget all seeded test facts and read the store back clean; the restart legs restore full service before the suite ends"
    notes_for_gemini: "Two member-level judgement calls flagged: (1) TASK-REL-010's offline-timezone sub-leg is deliberately NOT asserted in this group (it needs both providers down simultaneously) — rule whether it splits into its own CONTROLLED_REPLAY record or stays an honest unasserted residual on the member. (2) TASK-UI-FONTS-001 may be CLOSE_SUPERSEDED if the current production build no longer preloads those fonts — the member assertion is drafted so the probe itself surfaces which."
batch1b_friday_recreations.yaml
PART 2 — TASK-VOI-CERT-B1B-02
YAML
  - task_id: TASK-VOI-CERT-B1B-02
    legacy_id: "GROUP:B1B-6"
    legacy_source_ids: [TASK-VOICE-ROOM-001, TASK-VOICE-DISPATCH-001, TASK-VOI-006, TASK-VOI-007, TASK-VOI-008, TASK-FRD-015]
    source_board_state: VERIFIED
    original_status: VERIFIED
    original_evidence_summary: "Six FRIDAY voice live fixes graded WEAK by the Gemini audit (batches 1a/2a/2b) under the shared pattern: substantive live behavioural evidence underneath, each missing exactly the non-author verdict and the CI link, and all stale / pre-move. Grouped per v1.1 amendment 1 (BATCH_CERTIFY, 5-15 same-host tasks); every member assertion is executed inside one live voice acceptance battery on FRIDAY-Server."
    audit_grade: WEAK
    audit_gap: "Per member: missing non-author verdict + missing CI link; live evidence stale (Nov 13-16) and produced on Server 1, so each member's behavioural assertion is re-probed fresh in a live call on FRIDAY-Server."
    record_disposition: ACTIVE_RECREATE
    group_role: BATCH_CERTIFY_GROUP_TASK
    title: "Batch-certify six legacy FRIDAY voice fixes in one live acceptance battery on FRIDAY-Server: fresh per-task behavioural assertions, CI links, and independent verdicts"
    lane: FRIDAY
    affected_agents: [FRIDAY, STRATEX]
    component: "FRIDAY voice line (LiveKit rooms, token dispatch, warmed executor), voice delegation latency, split-STT handling (FRIDAY-Server)"
    task_type: RELIABILITY
    task_class: live_service
    priority: P0
    scoreboard_tier: P0_SCOREBOARD
    author: "Muse (Head Manager)"
    worker_queue: FRIDAY
    assigned_worker: null
    dependencies:
      - dependency: "FRIDAY voice worker live on FRIDAY-Server; the FRD-005 acceptance harness available to drive the battery; a calm window on the voice host"
        owning_lane: FRIDAY
        required_state: DEPLOYED
        independence: "Member assertions share the battery's calls where natural (one call can assert several members) but each is scored independently; a failed member leaves the group as its own fix task."
    dependency_status: READY
    problem_statement: "Six of FRIDAY's foundational voice behaviours — the line opens fast with one agent per call, the token actually dispatches the worker, the executor starts warm, spoken delegations answer with substance at speed, a full conversation holds together, split speech fragments are not acted on half-heard — were each proven once in November and never re-proven on the host FRIDAY runs on now. The owner's live-call trust depends on exactly these."
    user_impact: "Every one of these members is something the owner feels in the first minute of a call: a slow or silent line, a doubled agent, a substance-free delegation answer. Certifying them in one battery converts the voice line's legacy claims into current, independently verified facts."
    desired_outcome: "One acceptance battery on FRIDAY-Server asserts all six legacy IDs individually from live call behaviour (plus the token read-back), each member gains its CI link, and a non-author verifier signs the batch — or names the failures."
    original_claim: "Six legacy VERIFIED voice records (see legacy_source_ids) whose live fixes were self-verified in the Nov 13-16 era."
    canonical_claim: "When a non-author verifier runs the voice acceptance battery against the live FRIDAY voice line on FRIDAY-Server, every member behaviour must still hold (one agent per per-call room with a fast audible greeting in the owner's language rule, token-attached dispatch, warmed executor, substantive in-budget delegation, a complete 5-turn conversation, recombined split fragments), satisfying: the host JSON receipt contains one explicit PASS/FAIL assertion per legacy_id backed by call transcripts, journal lines and measured timings, without any member being certified on a health check, a process-up signal, or its stale legacy evidence alone."
    scope_in: "The six member assertions listed in this record, executed in live harness calls on FRIDAY-Server plus the token-endpoint read-back; CI-link backfill for the six legacy PRs; the batch verdict."
    scope_out: "No code changes (a failed assertion spawns its own fix task); the ladder live-fire (TASK-VOI-004-R1) and the key-resolution legs (TASK-VOI-005-R1) run as their own recreations — this battery uses healthy calls only; the greeting/language spec is asserted as the battery's greeting leg (English default; a Telugu greeting is answered in Telugu only)."
    expected_deliverables: "Host JSON receipt on FRIDAY-Server asserting each legacy_id individually; call transcripts + timing table; per-member CI run links; batch non-author verdict; split-out fix tasks for any FAIL member."
    estimated_worker_hours: 5
    size_band: M
    sizing_rationale: "One battery of live calls asserting six members (several share a call), plus token read-back, CI backfill and verdict handling — the v1.1 BATCH_CERTIFY shape instead of six separate voice tasks each paying calm-window setup."
    implementation_approach: "Run the battery in a calm window: token probe first, then the calls (line-open/greeting call, delegation call, 5-turn conversation call, split-fragment call), timing every leg; write the JSON receipt; backfill CI links; obtain per-member verdicts."
    affected_files_or_services: ["FRIDAY voice worker / LiveKit (FRIDAY-Server)", "LiveKit token endpoint (FRIDAY-Server)", "FRIDAY-Voice journal (FRIDAY-Server)"]
    test_fixtures: "Harness participant voice; one novel remember-fact for the conversation call; a scripted two-fragment split utterance for FRD-015; the live Stratex snapshot as the delegation answer key"
    resource_requirements: "Bridge access to FRIDAY-Server; acceptance harness; a calm window on the voice host"
    risk_level: LOW
    rollback_plan: "The battery makes ordinary test calls only and writes nothing but the receipt; the conversation call's test fact is forgotten and read back absent. Nothing in production changes."
    member_assertions:
      - legacy_id: TASK-VOICE-ROOM-001
        assertion: "Per-call room discipline holds: a fresh battery call joins a unique per-call LiveKit room with exactly ONE remote agent/audio track present (the dead-track second agent of the original defect does not recur), the line opens, and FRIDAY's greeting is audible inside the record's proven envelope (audio playing within ~6s of the tap in the original production proof) — greeting in English for an English greeting, per the owner's language rule."
      - legacy_id: TASK-VOICE-DISPATCH-001
        assertion: "Token-attached dispatch holds: the production token endpoint returns a JWT for a fresh test room whose decoded roomConfig.agents names the friday agent (agent_dispatch = token-room-config), and the worker joins that room from the token alone in the battery's dispatch call — no bare-RoomJoin silent line."
      - legacy_id: TASK-VOI-006
        assertion: "Spoken delegation is fast and substantive: inside a battery call, a spoken Stratex status request completes with the actual figures (matching the live snapshot read-back) and the delegation gap is measured and filed — in the record's proven ~10.5s class, and never the substance-free 'successfully retrieved' shape (that failure belongs to TASK-VOI-005-R1's leg; if it recurs here, this member FAILs and the finding feeds that recreation)."
      - legacy_id: TASK-VOI-007
        assertion: "A complete live conversation holds: a fresh 5-turn harness conversation (greeting, remember a novel fact, recall it, a Stratex delegation, a joke) completes end-to-end on FRIDAY-Server with every turn audibly answered and the transcript filed — the VOI-007 event re-run against the current host and build."
      - legacy_id: TASK-VOI-008
        assertion: "Calls no longer start cold: the deployed voice worker's config read-back shows the warmed thread executor in force (num_idle_processes = 1 with the prewarm function present, per the shipped fix), and the battery's first call after an idle period shows a greeting onset materially below the original record's 25.6s cold decomposition — the measured onset is filed."
      - legacy_id: TASK-FRD-015
        assertion: "Split-STT fragments are recombined before action: the battery delivers one utterance whose STT emits two finals ~2-3s apart splitting a single remember request; FRIDAY performs exactly ONE coherent remember action on the recombined utterance (the stored fact matches the full utterance), and takes no action on the first fragment alone — verified in the journal and the spoken reply."
    acceptance_criteria:
      - ac_id: AC-01
        description: "Every member assertion is executed fresh in the live battery"
        given: "The live FRIDAY voice line on FRIDAY-Server in a calm window"
        when: "The acceptance battery runs"
        then: "Each of the six legacy IDs receives an explicit PASS or FAIL with its call/journal evidence recorded"
        measurable_assertion: "The host JSON receipt contains exactly 6 per-legacy_id entries, each with assertion text, evidence excerpt (transcript lines, journal lines, timings) and PASS/FAIL; no entry rests on /health, process state, or legacy evidence alone"
        evidence_to_capture: "The JSON receipt file (path + hash); battery transcripts and timing table"
        failure_condition: "Any member missing from the receipt, asserted without fresh live-call evidence, or passed on a health/process signal"
      - ac_id: AC-02
        description: "CI links backfilled for every member"
        given: "The six legacy PRs on GitHub"
        when: "The read-only GitHub API backfill runs"
        then: "Each member record gains a real CI run URL (or an explicit 'no CI run exists' finding — expected for TASK-VOI-007, a live-test record with no code change)"
        measurable_assertion: "6 of 6 members carry either a valid actions/runs URL or a documented no-run finding"
        evidence_to_capture: "Per-member CI link list"
        failure_condition: "Any member left without a link and without a documented finding"
      - ac_id: AC-03
        description: "Independent verdicts recorded; failures split out, never papered over"
        given: "The completed receipt and CI list"
        when: "A non-author verifier reviews the batch"
        then: "Each PASS member gains its independent verdict; each FAIL member is split into its own named fix task and stays uncertified"
        measurable_assertion: "Verdict count == 6; FAIL members have spawned fix-task IDs recorded in the batch record"
        evidence_to_capture: "Verdict lines per member; fix-task IDs for any FAIL"
        failure_condition: "Any member certified by its own author, or any FAIL silently carried as PASS"
    evidence_keys: [diff, ci_link, deploy_proof, live_probe_output, non_author_verdict]
    evidence_contract: "Production verification requires all 5 evidence_keys; the non_author_verdict key must be satisfied by a verifier != the task owner. Per-member exception per task_class: TASK-VOI-007 changed no production code — its diff/ci_link keys are satisfied by the documented 'no CI run exists' finding under AC-02."
    no_auto_inherit_verified: true
    live_proof_route:
      proof_route_id: PR-CERTB1B02-LIVE-01
      proof_mode: PRODUCTION_LIVE
      target_host: FRIDAY-Server
      target_server: FRIDAY-Server
      target_service: "FRIDAY voice worker (LiveKit) + token endpoint"
      target_environment: production
      entrypoint: "Real LiveKit voice calls driven by the FRD-005 acceptance harness against the production voice worker, plus the production token endpoint"
      trigger: "Verifier-executed battery in a calm window"
      input_fixture: "The six member assertions in this record; harness voice turns including the scripted split-fragment utterance; the live Stratex snapshot as the delegation answer key"
      expected_observable_result: "A host JSON receipt with one PASS/FAIL assertion per legacy_id, backed by transcripts, journal lines and measured timings"
      verification_method: "Non-author verifier witnesses the battery and reconciles transcripts/journals against each assertion"
      evidence_destination: "Host JSON receipt on FRIDAY-Server + batch evidence pack on the board record"
      safety_constraints: "Harness calls only — owner calls never used; test facts are novel and forgotten afterwards; no config or provider changes; credentials never printed"
      cleanup_procedure: "Forget the battery's test fact and read the store back clean; close all harness sessions"
    notes_for_gemini: "Drafting note: TASK-VOI-007 is a live-test event record (no code changed). It is carried as a group member with the AC-02 no-run finding exception rather than as an ops_only member — rule whether that treatment is right or it should be a one-line disposition with the battery assertion standing as its re-proof."
batch1b_friday_recreations.yaml
PART 3 — closure rationales
TASK-WEB-001
YAML
  - legacy_id: TASK-WEB-001
    record_disposition: CLOSE_SUPERSEDED
    superseded_by: [TASK-WEB-002]
    disposition_line: "TASK-WEB-001 | CLOSE_SUPERSEDED | The 2026-11-15 voice-first website redesign (Talk home, dark cinematic Jarvis style) was replaced the same day by the owner's second mandate — TASK-WEB-002 rebuilt the site genuinely from scratch (empty scaffold, settings surface deleted) — so WEB-001's build is not what production serves; its re-proof lives in TASK-WEB-002-R1 in this batch. Flagged for Gemini's ruling."
    original_status: VERIFIED
    original_evidence_summary: "PRODUCTION-VERIFIED 2026-11-15 ~03:45 IST (16/16 probes): served /friday/ index byte-identical to the merged build (sha256 58a3c66cb35ec2e8), main + tag chunks byte-identical. Gemini audit (batch 1a): WEAK — missing non-author verdict + CI link; the build it verified was superseded within the day by WEB-002."
TASK-VOI-003
YAML
  - legacy_id: TASK-VOI-003
    record_disposition: CLOSE_SUPERSEDED
    superseded_by: [TASK-VOI-004]
    disposition_line: "TASK-VOI-003 | CLOSE_SUPERSEDED | The session-collapse fix (session pinning, context-carrying watchdog rebuild, bounded brain budget): its own acceptance run did NOT pass (recall/forget/joke/delegation failed) and the record states it was CLOSED BY TASK-VOI-004, whose ladder shipped the same mechanisms and whose acceptance re-run passed in full; the behaviours are re-proven inside TASK-VOI-004-R1 in this batch. Flagged for Gemini's ruling."
    original_status: VERIFIED
    original_evidence_summary: "Acceptance NOT passed for VOI-003 itself (greeting + pinning/no-re-greet passed; memory execution verified in run 2 but inaudible; recall/forget/joke/delegation failed — dominated by Gemini Live session stalls under free-tier demand on a ~956MB host). CLOSED BY TASK-VOI-004 (2026-11-14): ladder shipped (PR #195) and the acceptance re-run passed in full. Gemini audit (batch 2a): WEAK — missing non-author verdict + CI link."
batch1b_friday_recreations.yaml
PART 4 — TASK-WF-006-R1

Not recoverable from the accessible sources. Searches for TASK-WF-006-R1, TASK-WF-006, and its acceptance criteria did not locate a matching task record or original design. The available workflow manifest contains other WF records, but not this one.

I therefore cannot truthfully reproduce its full acceptance-criteria set verbatim. Please attach or paste the original TASK-WF-006-R1 design or the file containing it; it should not be reconstructed and passed off as the original.

Recovered exactly from the available source: the two B1b group task records and both closure records above. Still outstanding: the earlier assistant response's exact wording, and the complete original TASK-WF-006-R1 acceptance-criteria set.

### TASK-WF-006-R1 — FRESH DESIGN (2026-12-04, not a recovered original)

TASK-WF-006-R1 — fresh design pass
Fresh design · not verbatim recovery

This is a newly authored design using the record facts you supplied and the Batch 1b task-standard format. It is not represented as a recovered original.

The target host is FRIDAY-Server. The Batch 1b source's host note explicitly says FRIDAY's live host is FRIDAY-Server and every Batch 1b re-probe targets it; Oracle Server 1's sleeping duplicate is not a valid target.
batch1b_friday_recreations.yaml

The exact workflow entrypoint, service/unit name, test-discovery implementation path, repair commit and CI run references are not present in the supplied record facts. Those fields are marked BLOCKED_SOURCE rather than guessed. The provider-outage subclaim is retained narrowly: when an outage prevents test discovery from completing, the run must not report all_passed=true. The exact provider-specific recovery or fallback behaviour remains blocked until its original contract is recovered.

Complete task record
YAML
task_id: TASK-WF-006-R1
legacy_id: TASK-WF-006
legacy_source_ids:
  - TASK-WF-006

source_record_url: BLOCKED_SOURCE
source_board_state: VERIFIED
recreation_batch: B1b
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null

created_at: "2026-12-04"
created_by: "ChatGPT (Systems & Evidence Architect; fresh design pass)"
schema_version: "1.1"

original_status: VERIFIED
audit_grade: WEAK
audit_gap: "All five evidence pieces are missing from the audit log: merged commit SHA, CI run URL, deploy proof, live behavioural probe and independent non-author verdict."

title: "Certify the TASK-WF-006 truthfulness boundary only: a zero-test / discovery-failure run never reports all_passed=true"

lane: FRIDAY
affected_agents:
  - FRIDAY

component: "FRIDAY workflow execution and test-discovery result boundary; exact source module, service unit and invocation path are BLOCKED_SOURCE."

task_type: RELIABILITY
task_class: live_service
priority: P0
scoreboard_tier: P0_SCOREBOARD

author: "ChatGPT (Systems & Evidence Architect; fresh design pass)"
worker_queue: FRIDAY
assigned_worker: null

dependencies:
  - dependency: "TASK-WF-006 original board record and implementation provenance"
    owning_lane: FRIDAY
    service_or_resource: "Original task record, workflow implementation and historical evidence"
    required_state: SOURCE_AVAILABLE
    exact_prerequisite: "Retrieve the original board row, source/PR references, workflow entrypoint, test-discovery implementation and exact provider-outage acceptance wording. These details are BLOCKED_SOURCE until recovered."
    independence: "The certification must derive its expected result from the original TASK-WF-006 truthfulness claim and must not inherit the previous VERIFIED label as evidence."

  - dependency: "FRIDAY live workflow runner"
    owning_lane: FRIDAY
    service_or_resource: "FRIDAY workflow execution service on FRIDAY-Server"
    required_state: DEPLOYED
    exact_prerequisite: "Identify the actual deployed workflow runner, its invocation path and the test-discovery component. The exact service/unit and entrypoint are BLOCKED_SOURCE."
    independence: "Use the real deployed workflow path. A mock, isolated unit test or health endpoint is not integration or production behavioural proof."

  - dependency: "Controlled workflow test fixture"
    owning_lane: FRIDAY
    service_or_resource: "Disposable workspace and test-discovery fixture"
    required_state: AVAILABLE
    exact_prerequisite: "Prepare a disposable workspace that can represent a valid non-empty test inventory, a zero-test inventory, a test-discovery error and a missing-workspace condition. The repository's exact workspace conventions and fixture paths are BLOCKED_SOURCE."
    independence: "Fixtures must be isolated from owner data and normal production workspaces."

  - dependency: "Independent evidence review"
    owning_lane: FRIDAY
    service_or_resource: "Named non-author verifier"
    required_state: ASSIGNED_BEFORE_CERTIFICATION
    exact_prerequisite: "Assign a verifier who is not the task author or implementer and who can inspect the merge, CI, deployment and live-probe evidence."
    independence: "The verifier independently reproduces or witnesses the truthfulness assertions and signs the member verdict."

dependency_status: BLOCKED_SOURCE

problem_statement: "The board records a zero-test false-success repair, a missing-workspace failure and provider-outage handling. The critical truthfulness boundary is that a workflow run must not report all_passed=true when test discovery fails. A zero-test result or test-discovery failure must become an honest failing/partial result, not a false success. The historical record was marked VERIFIED, but the audit log contains none of the five required evidence pieces, so the old status cannot be inherited as current proof."

user_impact: "A false all_passed=true result can make an incomplete or untested workflow appear successful. This hides test-discovery failure from the owner and downstream systems, creating false confidence in a workflow that did not establish that its tests were discovered and passed."

desired_outcome: "Certify the narrow TASK-WF-006 truthfulness boundary on the deployed FRIDAY workflow path. A zero-test run, a test-discovery failure or a missing-workspace discovery failure must never produce all_passed=true. The workflow must expose a failing/partial outcome and preserve enough failure evidence to identify why test discovery did not complete. Provider-specific recovery behaviour remains BLOCKED_SOURCE until its exact original contract is recovered."

original_claim: "Board records the zero-test false-success repair, missing-workspace failure and provider-outage handling: an all_passed=true outcome must become a failing/partial result on test discovery failure."

canonical_claim: "When FRIDAY's deployed workflow runner evaluates a run on FRIDAY-Server under conditions where test discovery returns zero tests or fails to complete, including a missing-workspace condition that prevents discovery, the system must produce a failing/partial workflow result with all_passed not equal to true, satisfying an observable test-discovery failure result and evidence of the failed discovery state, without reporting an untested or undiscovered workflow as all_passed=true."

scope_in:
  - "The zero-test false-success truthfulness boundary."
  - "The result produced when test discovery fails."
  - "The result produced when a missing-workspace condition prevents required test discovery."
  - "The invariant that all_passed must not be true when zero tests were discovered or required test discovery failed."
  - "A positive control proving that the guard does not falsely convert a genuinely discovered and fully passing test run into a discovery failure."
  - "The no-false-success consequence when a provider outage causes test discovery to fail or remain incomplete. Exact provider-specific recovery semantics are BLOCKED_SOURCE."

scope_out:
  - "The remaining CSV workflow work, which is a separate unresolved record and is explicitly excluded from TASK-WF-006-R1."
  - "Any redesign or general rewrite of the FRIDAY workflow runner."
  - "Any claim about provider retry, fallback, failover, recovery timing or terminal status beyond the no-all_passed=true invariant when discovery has failed. The original provider-outage wording is truncated and these details are BLOCKED_SOURCE."
  - "Unrelated workflow correctness, output quality or business logic not required to prove the TASK-WF-006 truthfulness boundary."
  - "Changes to production code during this certification. Any discovered defect must be split into a separate repair task."

expected_deliverables:
  - "A source and deployment identity record for the deployed TASK-WF-006 truthfulness repair."
  - "A positive-control run with a non-empty discovered test set and actual test execution."
  - "A zero-test run receipt showing all_passed is not true and the result is failing/partial."
  - "A test-discovery-failure run receipt showing all_passed is not true and the result is failing/partial."
  - "A missing-workspace run receipt showing an honest failure and no false success."
  - "A provider-outage/discovery-failure result assertion, limited to the no-false-success invariant; provider-specific recovery details remain BLOCKED_SOURCE."
  - "A host JSON receipt recording one PASS/FAIL result for each acceptance criterion."
  - "The five-piece evidence contract, including a named non-author independent verdict."
  - "A separate remediation task ID for any failed assertion; no failure may be silently converted to PASS."

estimated_worker_hours: 3
size_band: S
sizing_rationale: "This is a narrow certification of one result-truthfulness boundary, not a workflow rebuild. The focused work is a controlled positive run, zero-test run, discovery-failure run, missing-workspace run, evidence reconciliation and independent review. S is appropriate at 2–3 focused hours once the source and live runner entrypoint are identified. Waiting for source recovery or a suitable live window is not counted as worker time."

implementation_approach: |
  1. Recover the original TASK-WF-006 board row and implementation provenance before claiming the task.
  2. Identify the deployed FRIDAY workflow runner and its real test-discovery invocation path on FRIDAY-Server. Do not guess the service unit, URL, route, CLI command or module name.
  3. Resolve the repair's merged commit SHA and inspect the relevant result aggregation and test-discovery behaviour at that revision.
  4. Prepare disposable fixtures for a known-good non-empty test inventory, a valid workspace with zero discoverable tests, a discovery failure and a missing-workspace condition.
  5. Run each fixture through the actual deployed workflow entrypoint and capture the discovery count, test-execution evidence, terminal result and all_passed field.
  6. Confirm that zero tests and discovery failure cannot produce all_passed=true and that the outcome is failing/partial with an identifiable failure reason.
  7. Run the provider-outage subcase only after the original trigger and safe injection method are recovered. Until then, keep provider-specific recovery behaviour BLOCKED_SOURCE. The general no-false-success invariant remains applicable whenever an outage has caused discovery to fail or remain incomplete.
  8. Backfill the required CI run URL and deployment proof against the resolved repair commit.
  9. Have a named non-author verifier review the source identity, CI, deployment and live behavioural evidence.
  10. If any assertion fails, leave the member uncertified and create a separate repair task. Do not modify production code inside this certification task.

affected_files_or_services:
  - "FRIDAY workflow runner on FRIDAY-Server; exact service/unit BLOCKED_SOURCE."
  - "FRIDAY test-discovery and result-aggregation code; exact module/file paths BLOCKED_SOURCE."
  - "FRIDAY workflow execution journal/logging path; exact location BLOCKED_SOURCE."
  - "Disposable workspace and test-discovery fixtures; exact repository workspace layout BLOCKED_SOURCE."

test_fixtures:
  - fixture: "Positive control — non-empty test inventory"
    state: "BLOCKED_SOURCE"
    description: "A disposable valid workspace containing a known non-empty set of discoverable tests. Exact fixture structure and supported test conventions must be recovered from the workflow implementation."
    expected_use: "Prove the guard does not indiscriminately mark all runs as failures."

  - fixture: "Zero-test workspace"
    state: "BLOCKED_SOURCE"
    description: "A valid disposable workspace for which the actual discovery mechanism finds zero tests."
    expected_use: "Prove a zero-test result cannot be represented as all_passed=true."

  - fixture: "Test-discovery failure"
    state: "BLOCKED_SOURCE"
    description: "A controlled condition that makes the actual discovery stage fail before a complete test inventory is available."
    expected_use: "Prove a discovery error becomes an honest failing/partial result."

  - fixture: "Missing workspace"
    state: "BLOCKED_SOURCE"
    description: "A workflow input referring to a workspace that does not exist or cannot be resolved using the actual workflow's supported workspace identity mechanism."
    expected_use: "Prove missing-workspace handling cannot yield all_passed=true."

  - fixture: "Provider outage affecting discovery"
    state: "BLOCKED_SOURCE"
    description: "The exact provider, outage trigger, safe injection route and provider-specific expected handling are absent from the untruncated record facts."
    expected_use: "Only the common invariant may be checked: if test discovery fails or remains incomplete, all_passed must not be true. Do not invent retry/fallback semantics or inject an outage into uncontrolled production traffic."

resource_requirements:
  - "Bridge access to FRIDAY-Server."
  - "Read access to the original TASK-WF-006 record and relevant implementation history."
  - "Read access to the deployed workflow runner and its test-discovery logs."
  - "A safe disposable workspace/test fixture."
  - "Read-only access to GitHub commit and CI evidence."
  - "A named independent non-author verifier."

risk_level: MEDIUM

rollback_plan: |
  This is a certification-only task; no production code or configuration changes are authorised.
  All negative cases must use disposable workspaces and isolated workflow task inputs.
  Do not remove, overwrite or alter existing owner workspaces or production test artifacts.
  After evidence capture, close the test runs and remove only disposable fixtures and artifacts created by this certification, using their recorded paths.
  Do not restart FRIDAY or change provider configuration to manufacture a test condition.
  If the real runner cannot safely accept isolated test inputs, stop the live probe and mark that route BLOCKED_SOURCE until an approved safe execution context is available.
  Any implementation defect discovered becomes a separate repair task.

acceptance_criteria:
  - ac_id: AC-01
    description: "Positive control — a genuinely discovered and executed passing test set can report success"
    given: "A disposable valid workspace whose test inventory and expected test outcomes have been established from the actual FRIDAY workflow/test-discovery conventions; the exact fixture layout is BLOCKED_SOURCE until recovered."
    when: "The deployed workflow runner executes the task through its real test-discovery and test-execution path."
    then: "The runner discovers a non-empty test set, executes the discovered tests, and reports the successful result only after the discovered tests have actually completed successfully."
    measurable_assertion: "The recorded discovered-test count is greater than zero; the execution evidence accounts for the discovered test set; all executed tests pass; and all_passed=true is permitted only for this evidenced passing result."
    evidence_to_capture: "Workflow execution ID; fixture identity; test-discovery output and count; test-execution output; per-test results; final result object including all_passed; relevant workflow journal lines."
    failure_condition: "The workflow reports all_passed=true without a non-empty discovered test set and actual passing execution evidence, or the positive control cannot be tied to the real deployed workflow path."

  - ac_id: AC-02
    description: "Zero discovered tests never produce all_passed=true"
    given: "A valid disposable workspace for which the deployed discovery mechanism returns zero tests; the exact workspace fixture layout is BLOCKED_SOURCE until recovered."
    when: "The real deployed workflow runner completes its discovery stage and finalizes the workflow result."
    then: "The workflow returns a failing/partial result, records that zero tests were discovered, and does not report all_passed=true."
    measurable_assertion: "Discovered-test count == 0; all_passed != true; final result is explicitly failing/partial; and the result evidence identifies the zero-test discovery condition."
    evidence_to_capture: "Workflow execution ID; workspace identity; test-discovery invocation and output; discovered-test count; final result/status object; all_passed value; journal lines tying discovery to finalization."
    failure_condition: "A zero-test run is marked successful, all_passed is true, the workflow silently treats zero discovered tests as a passing test suite, or the result lacks evidence that discovery returned zero."

  - ac_id: AC-03
    description: "A test-discovery error produces an honest failing/partial result"
    given: "A disposable workspace and a controlled condition that causes the actual test-discovery stage to fail before a complete test inventory is available; the precise discovery failure fixture and supported injection mechanism are BLOCKED_SOURCE until recovered."
    when: "The deployed workflow runner attempts discovery and finalizes the task result after the discovery error."
    then: "The workflow returns a failing/partial result, preserves an identifiable test-discovery failure, and does not report all_passed=true."
    measurable_assertion: "The execution trace proves discovery failed; the final result is failing/partial; all_passed != true; and no result field represents undiscovered tests as successfully passed."
    evidence_to_capture: "Workflow execution ID; controlled failure fixture and trigger; discovery-stage trace/log; error classification; final result/status object; all_passed value; timestamps establishing discovery failure before result finalization."
    failure_condition: "The workflow converts discovery failure into success, sets all_passed=true, hides or swallows the discovery error, or reports successful completion without evidence of a completed test inventory."

  - ac_id: AC-04
    description: "A missing-workspace condition cannot produce a false-success result"
    given: "A disposable workflow input referencing a workspace that is confirmed absent or unresolvable using the original workflow's supported workspace identity mechanism; the exact identifier/path convention is BLOCKED_SOURCE until recovered."
    when: "The deployed workflow runner attempts to resolve the workspace and discover its tests."
    then: "The workflow reports a failing/partial result identifying the missing-workspace condition and does not report all_passed=true."
    measurable_assertion: "The referenced workspace is proven absent/unresolvable; discovery does not produce a valid test inventory; all_passed != true; and the final result is failing/partial."
    evidence_to_capture: "Workflow execution ID; workspace reference; read-only workspace-resolution evidence; discovery-stage output; final result/status object; all_passed value; relevant journal lines."
    failure_condition: "The missing workspace is interpreted as an empty successful workspace, all_passed is true, the workflow reports all tests passed without discovering them, or the failure is not attributable to the missing workspace."

  - ac_id: AC-05
    description: "Provider outage affecting test discovery cannot produce a false-success result"
    given: "A controlled provider-outage condition that demonstrably prevents the required test-discovery operation from completing or leaves its test inventory incomplete. The provider identity, outage trigger, safe injection mechanism and original provider-specific response semantics are BLOCKED_SOURCE."
    when: "The real workflow runner reaches result finalization after the provider outage has prevented complete test discovery."
    then: "The common TASK-WF-006 truthfulness invariant must hold: the workflow must not report all_passed=true and must expose a failing/partial result associated with the incomplete test discovery. Exact provider recovery/fallback behaviour is not asserted by this criterion until the original untruncated provider-outage contract is recovered."
    measurable_assertion: "Evidence shows the provider outage preceded and prevented complete discovery; all_passed != true; final result is failing/partial; and the result does not represent undiscovered tests as passing."
    evidence_to_capture: "Provider/outage identity and controlled trigger once recovered; workflow execution ID; discovery trace; incomplete-discovery evidence; final result/status object; all_passed value; provider-specific diagnostic output with credentials and secrets redacted."
    failure_condition: "The workflow reports all_passed=true despite discovery being incomplete; the failure is hidden; the test invents provider retry/fallback expectations without source support; or the outage is injected into uncontrolled production traffic."
    source_status: BLOCKED_SOURCE_FOR_PROVIDER_SPECIFICS

evidence_keys:
  - merged_commit_sha
  - ci_run_url
  - deploy_proof
  - live_behavioral_probe
  - independent_verdict

evidence_contract:
  merged_commit_sha:
    status: BLOCKED_SOURCE
    required_evidence: "The exact merge commit containing the zero-test/test-discovery truthfulness repair."
    production_requirement: "Resolve the original PR or merge record to a full commit SHA and verify that the commit is present in the intended main history. Confirm that the deployed implementation includes this SHA."
    current_gap: "The supplied record facts do not include a PR number, full or abbreviated merge SHA, or source diff."
    backfill_action: "Recover the original TASK-WF-006 source/PR reference and attach the verified full merge SHA. Do not substitute the current branch head or an unrelated workflow commit."

  ci_run_url:
    status: BLOCKED_SOURCE
    required_evidence: "A clickable CI Actions run URL demonstrating that the validation checks for the repair commit passed."
    production_requirement: "Attach the actual validation-job run URL or URLs for the exact merge SHA, or for a verified current-main SHA containing it. Record the workflow/check name, head SHA, completion state and conclusion."
    current_gap: "The audit facts state that the CI evidence is missing; no PR, run ID or Actions URL is supplied."
    backfill_action: "After resolving the merge SHA, locate any existing passing validation pair. If qualifying URLs are absent, run the required validation jobs against the merge SHA or verified containing current-main SHA and attach the resulting clickable URLs. A missing CI run is not a passing result."

  deploy_proof:
    status: BLOCKED_SOURCE
    required_evidence: "A deployment record proving that the truthfulness repair is present in the FRIDAY workflow runner deployed on FRIDAY-Server."
    production_requirement: "Record the deployed build/revision identity and map it to the verified merged commit SHA. Capture deployment or restart evidence sufficient to prove the relevant workflow runner serves that build."
    current_gap: "The supplied facts say the repair was implemented and live-verified but do not provide a deployment ID, deploy timestamp, service unit, process identity or deployed SHA."
    backfill_action: "Recover the original deployment record and verify the currently deployed build identity on FRIDAY-Server. The batch-wide host note establishes FRIDAY-Server as the target, but not the exact service unit or deployed revision."

  live_behavioral_probe:
    status: BLOCKED_SOURCE_PENDING_FRESH_PROBE
    required_evidence: "A fresh controlled behavioural probe of the deployed workflow result-truthfulness boundary."
    production_requirement: "Execute the five acceptance cases where their fixtures and safe triggers are recoverable: positive control, zero discovered tests, discovery failure, missing workspace and provider outage affecting discovery. Capture execution ID, input/workspace identity, discovery trace/count, actual test execution evidence, final result/status and all_passed value."
    current_gap: "All five evidence pieces are absent from the audit log. The exact workflow entrypoint, service unit, source module, workspace convention and provider-outage injection details are not supplied."
    backfill_action: "Recover the actual workflow entrypoint and safe fixture conventions, then execute the live proof route. Do not substitute unit tests, mocked discovery, HTTP 200, /health or process-up output for the live behavioural result. If the provider-outage trigger cannot be recovered safely, keep that subcase BLOCKED_SOURCE while still evaluating the zero-test, discovery-failure and missing-workspace truthfulness cases."

  independent_verdict:
    status: BLOCKED_SOURCE_PENDING_NON_AUTHOR_REVIEW
    required_evidence: "A named, timestamped, non-author verdict that reviews the other four evidence pieces and the acceptance-criteria results."
    production_requirement: "The verifier must be independent of the task author and implementation author. The verdict must state PASS/FAIL for every AC, cite the evidence references, identify any blocked subclaim and give an overall certification decision."
    current_gap: "No named independent verifier or verdict is present in the supplied record facts."
    backfill_action: "Assign a named non-author verifier to inspect the full evidence bundle and witness or independently reproduce the behavioural result. The historical VERIFIED label and original implementer's self-report do not satisfy this requirement."

no_auto_inherit_verified: true

lifecycle:
  implemented: "Historical board claim only; exact implementation commit BLOCKED_SOURCE."
  tested: "Historical board claim only; complete current test evidence BLOCKED_SOURCE."
  merged: "BLOCKED_SOURCE — merge SHA not supplied."
  deployed: "BLOCKED_SOURCE — deployed build identity not supplied."
  production_verified: "NO — all five evidence pieces are missing from the audit log."

live_proof_route:
  proof_route_id: PR-WF006R1-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_host: FRIDAY-Server
  target_server: FRIDAY-Server
  target_service: "FRIDAY workflow runner and test-discovery/result-finalization path; exact service/unit BLOCKED_SOURCE."
  target_environment: production
  entrypoint: "The real deployed workflow submission/execution path that invokes test discovery; exact URL, route, CLI or job entrypoint BLOCKED_SOURCE until the original implementation record is recovered."
  trigger: "Verifier-executed controlled workflow runs using disposable fixtures for a non-empty passing test set, a zero-test set, a test-discovery failure and a missing-workspace condition. The provider-outage case runs only after its original safe trigger and provider-specific contract are recovered."
  input_fixture: "The TASK-WF-006 positive and negative test-discovery fixtures described in acceptance criteria AC-01 through AC-05. Exact directory layout, workflow input schema and provider-outage fixture are BLOCKED_SOURCE."
  expected_observable_result: "A host JSON receipt with one PASS/FAIL result per acceptance criterion. Zero discovered tests, failed discovery, missing workspace, and any provider outage that prevents discovery must never produce all_passed=true. Discovery-failure cases must return an explicit failing/partial result with identifiable failure evidence."
  verification_method: "A non-author verifier witnesses or independently executes the real deployed workflow path, compares discovery evidence with actual test execution and final result fields, and signs each AC result. The positive control must demonstrate that the guard does not simply force every workflow run to fail."
  evidence_destination: "Host JSON receipt on FRIDAY-Server plus a TASK-WF-006-R1 evidence pack on the board record."
  safety_constraints: "Use disposable workspaces and controlled task inputs only. Do not target owner data or unrelated production workspaces. Do not inject provider outages into uncontrolled traffic. Do not change provider configuration, workflow code or service configuration during certification. Credentials and secrets must never be printed. Health checks and process-up signals are context only, never behavioural evidence."
  cleanup_procedure: "Close the disposable workflow runs; remove only the isolated fixtures and artifacts created by this certification after their evidence has been captured; verify that owner data and normal production workspaces remain untouched. No production deployment, service restart or configuration change is part of this certification."

blocked_source_items:
  - item: "Original task source record URL and exact original implementation/PR identity"
    status: BLOCKED_SOURCE
    required_to_unblock: "Original TASK-WF-006 board row or linked source record."

  - item: "Exact deployed workflow service/unit, endpoint or CLI entrypoint"
    status: BLOCKED_SOURCE
    required_to_unblock: "Implementation and deployment source identifying the actual FRIDAY workflow execution and test-discovery path."

  - item: "Exact source module/file paths for test discovery and all_passed result aggregation"
    status: BLOCKED_SOURCE
    required_to_unblock: "Merged source diff or original implementation record."

  - item: "Exact workspace identifier and fixture layout"
    status: BLOCKED_SOURCE
    required_to_unblock: "Original workflow input schema and supported workspace/test-discovery conventions."

  - item: "Provider-outage subclaim beyond the no-false-success invariant"
    status: BLOCKED_SOURCE
    required_to_unblock: "The complete untruncated provider-outage claim, its trigger, expected terminal behaviour and safe test method."

  - item: "Merged commit SHA, CI run URL, deploy reference and named verifier"
    status: BLOCKED_SOURCE
    required_to_unblock: "Original implementation/PR evidence, Actions validation runs, deployment records and assignment of a non-author verifier."
Design disposition

Proposed record disposition: ACTIVE_RECREATE

Readiness: BLOCKED_SOURCE

The design establishes five testable acceptance cases for the known truthfulness boundary. It deliberately does not claim the provider-specific recovery contract, exact execution endpoint, service unit, source module or historical merge identity where those details are unavailable.

The task can enter the quality-gate review as a fresh design, but it must not become READY_POOL until the blocked source details required for safe live execution and evidence reconciliation are resolved. This follows the Batch 1b standard's rule to mark unknowns BLOCKED_SOURCE, not invent them.
TASK-STANDARD-v1.md

## RE-PARTITION — certificate groups re-partitioned by proof surface (2026-12-04)

- **Design:** ChatGPT lane 1, `reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md`.
- **Gate:** Gemini lane 1, `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md` — verdict READY TO FILE AS HELD / BLOCKED_SOURCE; all gate conditions adopted in the application (§4 V1-AC-04 standalone, §5 REL-010 partial-scope, §6 per-member verdict logging, §7 held filing).
- **Application:** GATE_BATCH1B_REPARTITION_APPLICATION.md; records in UNIVERSAL_TASKS.yaml (batch_1b_friday_voice, 36 → 41 records; claimable unchanged at exactly 3).

### New partition

| Child | Class | Members | Hours | Proof surface |
|---|---|---|---|---|
| TASK-FRD-CERT-B1B-01C | BATCH_CERTIFY | TASK-REL-010, TASK-REL-025, TASK-REL-027, TASK-REL-039, TASK-REL-040, TASK-REL-044 | 5.75 | FRIDAY live chat execution / provider-policy routing / turn controls (route PR-CERTB1B01C-LIVE-01) |
| TASK-FRD-CERT-B1B-01D | BATCH_CERTIFY | TASK-REL-012, TASK-REL-029, TASK-REL-041, TASK-FRD-006, TASK-FRD-014, TASK-FRD-021 | 5.75 | conversation history / persistence / recall / delegated reads (route PR-CERTB1B01D-LIVE-01) |
| TASK-FRD-CERT-B1B-01E | standalone ops_only | TASK-UI-FONTS-001 | 2.0 | browser response probe of production webfont delivery (route PR-CERTB1B01E-LIVE-01); CLOSE_SUPERSEDED if the current build preloads no fonts |
| TASK-VOI-CERT-B1B-02C | BATCH_CERTIFY | TASK-VOICE-ROOM-001, TASK-VOICE-DISPATCH-001, TASK-VOI-006, TASK-VOI-007, TASK-VOI-008, TASK-FRD-015 | 5.5 | one shared live voice acceptance battery on FRIDAY-Server (route PR-CERTB1B02C-LIVE-01) |

Total 19.0h, 19 members. All four children: design_status BLOCKED_SOURCE, claimable: false, strictly NOT READY_FOR_POOL; each carries its fixture-recovery checklist as its blocked_source register (01C: REL-027 failure fixture, REL-039 side-effect fixture, REL-044 prompt fixtures, REL-010 offline-timezone sub-leg; 01D: FRD-006 peer map, FRD-021 freshness bound; 01E: page URL + WOFF2 list; 02C: VOI-006 timing bound, VOI-008 cold-start threshold, VOI-007 no-CI exception ruling).

### Dispositions

- Parents TASK-FRD-CERT-B1B-01 and TASK-VOI-CERT-B1B-02 stay SUPERSEDED_BY_SPLIT (unchanged).
- First-generation children TASK-FRD-CERT-B1B-01A/01B and TASK-VOI-CERT-B1B-02A/02B: CLOSE_SUPERSEDED (superseded collectively by 01C/01D/01E and by 02C respectively). Their exact member allocations are BLOCKED_SOURCE — the re-partition design carries no old-to-new allocation mapping and none was invented; the filed member lists of the old children stand as their history.
- The 19 member records are re-pointed (group_id + member_assertion pointer) to the new children.
- Gate §5: TASK-REL-010 is partial-scope in 01C — its offline-timezone sub-leg is excluded and stays BLOCKED_SOURCE; full VERIFIED is blocked until the sub-leg resolves or the owner waives it.
- Gate §6: in 02C every member's route receipt and PASS/FAIL verdict is logged independently in the evidence bundle — no roll-up verdict may hide a member failure.
- Gate §4: V1-AC-04 is filed in UNIVERSAL_TASKS.yaml as a standalone DRAFT record (task_class manual_owner_observation), linked to TASK-VOI-CERT-B1B-02, blocks_children: false; it is NOT a member, dependency or acceptance criterion of 02C. Its acceptance-script text, timer semantics and fatal-defect definitions are BLOCKED_SOURCE; ready_for_owner_run: false; ready_for_board_admission: false.
