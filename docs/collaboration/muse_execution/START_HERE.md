# Start here, Muse

Assign one available worker to each row. Worker names are proposed assignments; confirm availability and existing claims on [the current hub](https://github.com/surendra2304/FRIDAY-Universe/issues/4051). Use the dispatch ID in the claim and in the verifier’s reply. The linked legacy briefs supply engineering history. The acceptance check below defines this assignment.

## D01 · FRIDAY

**Worker** Muse 1. **Independent verifier** Muse 2. **Inputs** LiveKit session and a sourced IntelX item.

On FRIDAY-Server exercise a LiveKit session using a consented mixed Telugu–English request asking for the latest AI model news. Trace the request through IntelX and back to Gemini Live. Repair the first broken handoff.

**Pass when** Record both transcript turns, the source she cites, and elapsed time from end of speech to first audible reply. Repeat after reconnect. Record Surendra’s conversational acceptance separately when available.

**Related briefs** [FU-1372](redesign/FRIDAY.yaml#L3692). **Next candidate** [FU-X01](redesign/expansion.md).

## D02 · Stratex

**Worker** Muse 2. **Independent verifier** Muse 3. **Inputs** Demo ledger and venue fill export for the same interval.

On Stratex-Server reconcile one completed demo forward window against venue fills. Attribute realized results and fees by strategy. Trace a news-driven decision to the IntelX signal and any Futuris forecast used.

**Pass when** Return window boundaries, matched fills, unmatched IDs, fees, net realized P&L and drawdown. Empty windows are reported as zero trades. Keep tracking until the strategy has eight weeks and 100 trades for owner review.

**Related briefs** [FU-2047](redesign/Stratex.yaml#L7137). **Next candidate** [FU-X05](redesign/expansion.md).

## D03 · VyralX

**Worker** Muse 3. **Independent verifier** Muse 4. **Inputs** Footage with reuse permission and matched music.

On VyralX-Server produce a short from permitted source footage through the normal render queue. Inspect the complete render for meaning, subtitle timing, matched background music and absence of added narration.

**Pass when** Supply the reviewable render, source permission, caption and audio QA, watermark and loudness results. For a cleared public render attach the post and timestamped platform view counts as they become available.

**Related briefs** [FU-1635](redesign/VyralX.yaml#L3256). **Next candidate** [FU-X06](redesign/expansion.md).

## D04 · Inference

**Worker** Muse 4. **Independent verifier** Muse 5. **Inputs** Two prompts with different complexity and a controlled timeout fixture.

Send one simple text request and one complex research request through the same gateway FRIDAY uses. Trace the selected provider, actual model, latency and completion status on each.

**Pass when** Both responses answer the prompt and disclose the model that actually responded. Exercise a controlled provider timeout and verify the fallback receipt identifies the actual provider or reports failure.

**Related briefs** [FU-1677](redesign/Inference.yaml#L2710). **Next candidate** [FU-X10](redesign/expansion.md).

## D05 · Memora

**Worker** Muse 5. **Independent verifier** Muse 6. **Inputs** Three disposable memory records and scoped identities.

Create three disposable memories through agent clients, one private, one shared between IntelX and Futuris, and one universal. Query each with the owner, collaborator and unrelated identity.

**Pass when** Return the access matrix and receipt IDs. Private reads succeed only for the owner, shared reads only for participants and universal reads for all ten. Clean up the fixtures.

**Related briefs** [FU-1322](redesign/Memora.yaml#L3150). **Next candidate** [FU-X09](redesign/expansion.md).

## D06 · IntelX

**Worker** Muse 6. **Independent verifier** Muse 7. **Inputs** Recent CRM, AI and trading items with source timestamps.

Follow one recent sourced item in each of CRM, AI models and trading through ingestion, categorization and delivery. Check the delivery record from the receiving agent.

**Pass when** Cortex receives the CRM item, FRIDAY can retrieve the AI item and Stratex receives the trading item. Futuris can recover each observation with source URL and timestamp. Replay one item and verify deduplication.

**Related briefs** [FU-1515](redesign/IntelX.yaml#L2085). **Next candidate** [FU-X13](redesign/expansion.md).

## D07 · Futuris

**Worker** Muse 7. **Independent verifier** Muse 8. **Inputs** Matrix response, matching Treasury series and an unavailable-source fixture.

Inspect the public prediction matrix on IntelX-Server. Reproduce the Treasury forecast backed by synthetic checkout telemetry. Correct how the matrix selects and displays real macro observations and unavailable estimates.

**Pass when** A Treasury estimate identifies the matching measured series, time window and units. If unavailable, the API and dashboard show insufficient data and exclude it from risk scoring. Verify one non-market IntelX target follows the same rule. Retain historical records.

**Related briefs** [FU-1678](redesign/Futuris.yaml#L2922). **Next candidate** [FU-X04](redesign/expansion.md).

## D08 · Forge

**Worker** Muse 8. **Independent verifier** Muse 9. **Inputs** A consumer request; use FU-X11 if a formatter gap is confirmed.

Take an actual blocked consumer request from one of these lanes, identify the smallest missing tool, and build it through Forge’s normal task entry point. Coordinate its interface with the consumer first.

**Pass when** The requesting agent invokes the released tool with its original input and gets the expected result. Attach the request ID, artifact revision, consumer receipt and a failure-case result.

**Related briefs** [FU-0194](redesign/Forge.yaml#L221), [FU-0580](redesign/Forge.yaml#L765). **Next candidate** [FU-X11](redesign/expansion.md).

## D09 · Sentinel

**Worker** Muse 9. **Independent verifier** Muse 10. **Inputs** Disposable approval destination and simulated high-risk request.

Exercise a harmless low-risk request and a simulated high-risk request through the normal approval path. Check routing, expiry and duplicate delivery without performing the high-risk action.

**Pass when** Low-risk request gets one automatic decision. High-risk request stays pending until an authorized decision, sends one approval prompt, and expires safely when unanswered. Attach redacted decision IDs.

**Related briefs** [FU-1334](redesign/Sentinel.yaml#L874). **Next candidate** [FU-X12](redesign/expansion.md).

## D10 · Cortex

**Worker** Muse 10. **Independent verifier** Muse 1. **Inputs** Disposable tenant, lead and one replayable IntelX event.

Create a disposable CRM lead, consume a relevant IntelX item, schedule a follow-up and retrieve it through FRIDAY. Exercise the flow again with the same event ID.

**Pass when** One lead has exactly one due follow-up with the source attached. An unrelated tenant cannot see it. Record the FRIDAY response and Cortex record IDs, then remove the fixture.

**Related briefs** [FU-1311](redesign/Cortex.yaml#L592). **Next candidate** [FU-X08](redesign/expansion.md).

## How to return work and pull again

Post one claim naming dispatch ID, worker, verifier and related IDs. If another worker holds the same behavior, join as verifier or take the next candidate. Record the baseline from the normal entry point. If it already passes, submit the evidence for independent review. Otherwise repair the failure and repeat the original check. Keep a missing input visible and switch to a ready assignment.

The verifier repeats the check and posts the observed result, timestamp, deployed revision and evidence link. Muse records implemented, tested, merged, deployed and production-verified separately. For the next pull, start with the linked expansion candidate, then use the [full index](redesign/index.csv) and [historical map](task-map.csv) to group related work and check dependencies. Give each additional task one worker, another verifier and an observable pass condition.
