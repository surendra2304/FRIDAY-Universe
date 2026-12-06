# Pattern-v2 re-gate brief verification (2026-12-06)

**Question:** did the briefs the coordinator sent to the Gemini lanes for the pattern-v2 re-gate
sets 1–11 describe the records that actually stand in UNIVERSAL_TASKS.yaml?

**Method.** All 38 pattern-v2 records were extracted from the current file
(sha256 `232dc5e60deb81e62c8aa5f7df72bd6be54d4fac577c6ac97a6858e5a4f8922d`, read-only;
extraction by parsed walk, 38 of 38 found) and compared field-by-field — title, worker,
board status, PR (from each record's own canonical-claim premise and board_record_verbatim),
record_disposition, original_claim, every AC's description + measurable_assertion,
register count, next_action_reconciliation, redesign_note — against (a) the condensed brief
file `pattern-v2-regate-condensed-2026-12-06.md` and (b) the briefs as actually sent
(recoverable from the filed Gemini reports runs13–runs17 and the coordinator's sent texts).

**Witness check.** The condensed brief file is a faithful witness: it is field-identical to
the current file for 32 of the 38 records, and the only 6 differences are exactly the fixes
batch 3 edits (FRG-038/040/041 claim rewrites, FRG-042 + MEM-054 reconciliation appends,
FRG-043 AC-04 rewrite — see `fixes-batch3-report-2026-12-06.md`). The pilot re-gate brief
file (`bulk-redesign-pilot-regate-brief-2026-12-06.md`) likewise carries the records' true
identities, and contains **zero** occurrences of the phantom PRs 2312, 2313, 2322, 2323,
2339, 2383, 2391, 2392, 2411, 2455, 2476, 2486, 2499, 2503. The phantom identities in the
sent briefs match other, sibling board-era tasks in the same recurring families (earlier
runs of the same checks), not any record in the file.

## Verdict summary

| Set | Records | Verdict |
|---|---|---|
| 1 | CTX-013, CTX-014, CTX-015 | **VALID** |
| 2 | CTX-016, CTX-017, CTX-018 | **VALID** |
| 3 | CTX-019, FRG-036, FRG-038 | **INVALID** (CTX-019 clean; FRG-036 + FRG-038 brief fields wrong/paraphrased) |
| 4 | FRG-040, FRG-041, FRG-042 | **INVALID** (phantom records) |
| 5 | FRG-043, FRG-045, MEM-054 | **INVALID** (phantom records) |
| 6 | MEM-056, OBS-001-R1, OBS-004-R1 | **INVALID** (phantom records) |
| 7 | P0-STRATEX-DEPLOY, P10-03, P10-07 | **INVALID** (phantom records) |
| 8 | P11-17, P11-18, P12-09 | **INVALID** (phantom records) |
| 9 | P13-03, P13-10, P13-11 | **INVALID** (phantom records; P13-11 same family, wrong run) |
| 10 | P13-14, P14-01, P17-01 | **VALID** |
| 11 | P17-06, P19-01, P19-05 | **VALID** |
| 12–13 | P19-06, P19-07, P19-11, P19-13, P19-17 | Never sent — no verdict. Their condensed blocks are verified field-identical to the current records, so briefs pasted from the condensed file will be accurate. |

Corrected briefs for sets 3–9 (21 records), generated from the current file:
`pattern-v2-regate-corrected-briefs-2026-12-06.md`.

---

## Set 1 — VALID (CTX-013, CTX-014, CTX-015)

Every header field, claim, AC text and register count in the sent brief matches the records
(PR 2109 / 2163 / 2235; workers muse_tp14 / muse_15 / muse_19; board MERGED;
ACTIVE_RECREATE; 8-entry registers; AC-02 evidence-filing form in all three).
One presentation note, not an error: CTX-015's AC-01 assertion was sent in shorthand
("same form as CTX-013/014"). The record's CTX-015 AC-01 assertion is in fact that form —
quantities bound 'last 48h of live Cortex logs'; 'fires vs messages actually sent', with the
fires-divided-by-messages comparison and both quantities reported individually — so the
shorthand was content-accurate. Gemini's set-1 verdicts (3 CONFIRMED, runs13) stand.

## Set 2 — VALID (CTX-016, CTX-017, CTX-018)

All fields match the records (PR 2334 / 2342 / 2406; workers muse_tp2 / muse_13 / muse_17;
claims and AC-01 quantity bindings as extracted; AC-02 evidence form). The brief's quoted
verbatim next_actions (e.g. CTX-017's 'PR #2342 open head 154d6a3d … CI 5 done + 4 in
progress at filing; paired verifier TP12') are the records' own texts, independently echoed
in Gemini's verdicts. Gemini's set-2 verdicts (3 CONFIRMED, runs14) stand.

## Set 3 — INVALID (CTX-019 clean; FRG-036 and FRG-038 briefs contained wrong fields)

**TASK-CTX-019 — brief accurate.** Title, worker muse_17, PR 2435, claim and AC-01 bindings
('next 48h of live logs'; 'Escalation fires vs messages actually sent', division rule) all
match the record. Its CONFIRMED verdict stands.

**TASK-FRG-036 — brief wrong on the deploy-proof AC.**
- Brief said: the deploy-proof AC is AC-02 and reads 'Deploy proof: the live target carries
  the change merged in PR 2220' in the standard code form.
- Record says: the record has **5 ACs**. AC-02 is 'One real code task requested through
  FRIDAY chat executes via the new route end-to-end, with the trace filed as
  docs/collaboration/TASK-FRG-036-EVIDENCE.md.' The deploy-proof AC is **AC-03**,
  'Deploy proof: the merged change is live on the target' (assertion: 'The deploy-proof
  artefact identifies the target and shows the merged change present and active…'). The
  brief's quoted AC-02 text appears nowhere in the record. The deploy **class** (code/live
  form) was right; the AC number and quoted text were wrong, and AC-02's real content was
  never presented.
- Brief also paraphrased original_claim ('the /v1/task/execute route implemented per
  MASTER_PLAN §6 TASK-API-001 with live proof (full claim in the record)') where the record
  reads: 'Forge exposes POST /v1/task/execute accepting a real code task and returning
  execution output; route live on the Forge service and probed through the gateway.'
- Header fields (title, worker null, board MERGED, PR 2220, ACTIVE_RECREATE, register 8)
  were correct.
- Consequence: Gemini's FRG-036 CONFIRMED (runs14) states 'AC-02 appropriately uses the CODE
  deploy-proof class' — a judgement about the brief's mislabelled AC, not the record's
  AC-02. The substantive class judgement happens to hold for AC-03, but the verdict as
  rendered does not gate the record as it stands. Re-gate on the corrected brief.

**TASK-FRG-038 — brief paraphrased the claim (substance intact, wording not the record's).**
- Brief quoted as original_claim: 'The currently-blocking tool identified from board/hub,
  shipped with live proof on the requesting agent; or the first self-upgrade slice with live
  proof if no blocker stands.'
- Record at brief time (condensed block; the record has since been rewritten by fixes
  batch 3) read: 'The blocking tool ships and is used live by the blocked agent, with
  evidence filed as docs/collaboration/TASK-FRG-038-EVIDENCE.md; or the first self-upgrade
  slice lands with live proof.'
- Header fields (title, worker muse_19, PR 2295, register 8) and the AC-02 code-form
  characterisation were correct, and the disjunction defect Gemini REVISED for is genuinely
  present in the record's real claim — that verdict's substance is sound. The record has
  since been rewritten by fixes batch 3, so a re-gate on the corrected brief is required
  regardless.

## Set 4 — INVALID (all three briefs describe phantom records)

**TASK-FRG-040** — Brief said: title 'Forge: ship the one tool another agent is currently
blocked on (or first self-upgrade slice with live proof)'; worker muse_tp13; PR **2312**;
claim = the FRG-038-style disjunction; AC-02 CODE class.
Record says: title 'Forge: post-Leg-B hardening - verify the /v1/task/execute route live
after FRG-039 lands; else next self-upgrade slice'; worker **muse_7**; PR **2434**; claim
'After FRG-039 lands, verify the /v1/task/execute route live end-to-end with evidence filed
as docs/collaboration/TASK-FRG-040-EVIDENCE.md; if FRG-039 is still open when reached, ship
the next Forge self-upgrade slice with live proof instead.'; AC-02 is the **evidence-filing**
form ('Deploy proof (evidence filing): the merged evidence artefact is present on main').
Wrong fields: title, worker, PR, original_claim, AC-02 class.

**TASK-FRG-041** — Brief said: title 'Forge: implement the /v1/agents list route (or
Forge's own equivalent) with live proof'; worker muse_11; PR **2323**; AC-02 'UNCHANGED by
pattern-v2 (pilot form stands)'.
Record says: title 'Forge: first self-upgrade slice with live proof'; worker **muse_tp14**;
PR **2373**; AC-02 is the code/live form ('Deploy proof: the merged change is live on the
target') — the 'not re-classed' defect does not exist in the record (fixes batch 3 verified
this field-for-field). Wrong fields: title, worker, PR, original_claim, AC-02
characterisation.

**TASK-FRG-042** — Brief said: same '/v1/agents list route' title as FRG-041; worker
muse_18; PR **2339**; 'unreconciled duplicate of FRG-041'.
Record says: title 'Forge: fabric fix + universal handling follow-up (FRG-041 sequel)';
worker **muse_tp14**; PR **2395**; claim binds 'UNIVERSAL posts from agent identities stay
403 BY DESIGN'. It is FRG-041's named sequel, not a duplicate of the phantom route task.
Wrong fields: title, worker, PR, original_claim, duplicate-scope premise.

## Set 5 — INVALID (all three briefs describe phantom records)

**TASK-FRG-043** — Brief said: title 'Forge: implement Forge /v1/task/execute route
(MASTER_PLAN §6 TASK-API-001)'; worker muse_19; PR **2322**; AC-01 binds 'MASTER_PLAN §6'
and 'TASK-API-001' as measurable quantities; deploy proof presented as AC-02 (evidence
class).
Record says: title 'Forge: deploy the FRG-042 fabric fix - restart Forge and run the
post-deploy 401 check'; worker **muse_tp14**; PR **2427**; the record has **6 ACs**; AC-01
binds no quantities at all (no spec-reference binding exists — that defect belongs to the
phantom); the deploy-proof AC is **AC-04** (rewritten record-specifically by fixes batch 3).
Wrong fields: title, worker, PR, original_claim, AC-01 bindings, deploy-AC identity/class.

**TASK-FRG-045** — Brief said: title 'Forge: implement the complete TASK-API-002 API
surface (MASTER_PLAN §6 TASK-API-002)'; worker muse_19; PR **2383**; AC-01 binds
'MASTER_PLAN §6' and 'TASK-API-002' as quantities; AC-02 'UNCHANGED / unsplit pilot form'.
Record says: title 'Forge: fix the duplicate tests/conftest.py ImportPathMismatchError
blocking the FRG-039 battery'; worker **muse_11**; PR **2562**; AC-01 binds no spec
references; AC-02 is already the code/live form ('Deploy proof: the merged change is live on
the target'). Wrong fields: title, worker, PR, original_claim, AC-01 bindings, AC-02
characterisation.

**TASK-MEM-054** — Brief said: title 'Memora: verify memora write path with read-back probe
evidence'; worker **null**; board BLOCKED; the block is 'OWNER_DECISION_REQUIRED: memora
owner sign-off needed (MEM-03A/B round 4 revision, gate-blocked since 2026-11-28)'; 3 ACs,
with AC-02 as evidence-filing completeness and no deploy-proof AC; canonical claim in the
standard post-merge re-proof form.
Record says: title 'Memora: three-section memory live proof run 5 (sequel of MEM-053 run
4)'; worker **muse_20**; board BLOCKED (brief right on this one field); the recorded block
is 'BLOCKED on bridge outage (WATCH296); M20 retries the live leg ~07:28 IST' — a transient
infrastructure outage with a named retry, **not** an owner decision; **4 ACs**, AC-01 binds
'One real write/read/promotion cycle', AC-02 is 'The recorded block is cleared and the
blocked live leg is re-run'; canonical_claim is already written in the blocked-state form.
Wrong fields: title, worker, original_claim, block premise, AC set. (Fixes batch 3 already
declined the brief-premised disposition change to OWNER_DECISION_REQUIRED as false for this
record.)

## Set 6 — INVALID (all three briefs describe phantom records)

**TASK-MEM-056** — Brief said: title 'Memora: verify memora write path with read-back probe
evidence'; worker null; PR **2313**; claim 'Verify the memora write path with read-back probe
evidence'; AC-01 with no quantity bound.
Record says: title 'Memora: three-section memory live proof run 7 (sequel of MEM-055 run
6)'; worker **muse_tp7**; PR **2862**; claim 'One real write/read/promotion cycle across the
private, inter-agent and universal sections against the live Memora service, with evidence
filed as docs/collaboration/TASK-MEM-056-EVIDENCE.md.'; AC-01 binds 'One real
write/read/promotion cycle'; AC-02 evidence-filing form (brief right on class only).
Wrong fields: title, worker, PR, original_claim, AC-01 binding.
Consequence: Gemini's MEM-056 CONFIRMED (runs16) gated the phantom; the real MEM-056 has
never been gated.

**TASK-OBS-001-R1** — Brief said: worker muse_2; PR **2391**; claim 'OBS-001-R1 superseding
closure — 15/15 sections PASS'; AC-01 binds '15/15 sections PASS'; no deploy class stated.
Record says: title 'Prove six-host crash-loop and health-failure detection with actionable
alerts (canon re-verification of TASK-OBS-001)'; worker **muse_tp9**; PR **3602**; claim
'AC-01 six-host inventory coverage with real host/service/last-seen outcomes; AC-02
crash-loop canary detected + actionable alert; AC-03 health-failure (process present,
behaviour dead) detected + alert delivered; AC-04 no false alerts, no duplicate storm.';
AC-01 binds 'six-host inventory coverage'; AC-02 is the evidence-filing form, stated in the
record. Wrong fields: title, worker, PR, original_claim, AC-01 binding.
Consequence: both of Gemini's REVISE defects (self-referential closure-tally claim; missing
deploy class) describe the brief, not the record.

**TASK-OBS-004-R1** — Brief said: worker muse_2; PR **2392**; claim 'OBS-004-R1 superseding
closure — 15/15 sections PASS'.
Record says: title 'Prove continuous deploy-versus-HEAD drift detection across all six hosts
(canon re-verification of TASK-OBS-004)'; worker **muse_11**; PR **3574**; claim 'AC-01
desired vs actual SHA per host independently; AC-02 divergence detected + alert with
host/expected/actual SHA; AC-03 recovery + alert resolution; AC-04 continuous detection
across cycles.'; AC-01 binds 'desired vs actual SHA per host'; 'host/expected/actual SHA';
AC-02 evidence-filing form. Wrong fields: title, worker, PR, original_claim, AC-01 binding.

## Set 7 — INVALID (all three briefs describe phantom records)

**TASK-P0-STRATEX-DEPLOY** — Brief said: title 'P0 Stratex Deploy'; worker muse_1; PR
**2086**; claim 'DEPLOYED: decline ensemble 4 (d4) + all 10 agents on their target servers;
smoke-tested; evidence filed docs/collaboration/TASK-P0-STRATEX-DEPLOY-EVIDENCE.md'; AC-01
binds 'decline ensemble 4 (d4)'; 'all 10 agents on their target servers'.
Record says: title 'P0 STRATEX DEPLOY: deploy merged PR #3344 (decl_0044 ensemble module)';
worker **muse_tp1**; PR **3411**; claim 'PR #3344 files deployed to Stratex-Server (6 files,
blob SHAs exact); strategy_ensemble_book_4023 appended to STRATEX_STRATEGY_ALLOWLIST; daemon
restarted, /health 200, evaluation fresh; 30-position filing 30/30 BRACKET ARMED; baseline
equity snapshot filed; smoke trade + ledger row filed. HOLD (hub 7375987550): …'; AC-01 binds
'6 files'; '/health 200'; '30-position filing 30/30'; AC-02 evidence-filing form (brief right
on class only). Wrong fields: title, worker, PR, original_claim, AC-01 bindings.
Consequence: Gemini's defects (evidence class on a deployment task; 'decline ensemble 4
(d4)' bound as a quantity) were judged against the phantom claim text; the record's own
claim does not bind 'decl_0044' as a quantity. Re-gate required before any defect is acted
on.

**TASK-P10-03** — Brief said: title 'IntelX: complete TASK-INT-876-D3 — the last-ditch
effort'; worker muse_6; PR **2293**; claim about one non-blocked alert dispatched end-to-end
with latency measured / armed-wait with kill-switch state; AC-02 'UNCHANGED by pattern-v2
(pilot form stands)'.
Record says: title 'Stratex: smallest safe fix for the self-experiment judging-leg stall
(trial counter stuck at 4011), once TASK-STR-123 evidence lands'; worker **muse_17**; PR
**2597**; claim 'Trial counter advances past 4011 on the live daemon; the load-gate cause
named; no env flips without coordinator hub clearance.'; AC-01 binds 'Trial counter advances
past 4011'; AC-02 is 'Deploy proof: the merged change is live on the target' (code/live
form). Wrong fields: title, worker, PR, original_claim, AC-01 binding, AC-02
characterisation.

**TASK-P10-07** — Brief said: title 'IntelX: implement fast-lane dedup logic (TASK-INT-876-D3
fast lane)'; worker muse_6; PR **2455**; claim about near-duplicate alerts within a 15-minute
window collapsing to one dispatch; AC-01 binds '15-minute window'; 'one dispatch'; AC-02
evidence class.
Record says: title 'Sentinel: startup self-check + backup manifest verification - live proof
the startup check runs and the manifest matches the fleet'; worker **muse_tp1**; PR
**3131**; claim 'Startup self-check runs live and passes; backup manifest verified against
the fleet; evidence filed.'; AC-01 binds **no** quantities; AC-02 evidence-filing form (brief
right on class only). Wrong fields: title, worker, PR, original_claim, AC-01 bindings.
Consequence: Gemini's REVISE (evidence class on a code-implementation task) was judged
against the dedup phantom; whether it applies to this verification task must be decided by a
fresh gate on the corrected brief.

## Set 8 — INVALID (all three briefs describe phantom records)

**TASK-P11-17** — Brief said: title 'Futuris: implement the fit-on-demand trigger
(TASK-FUT-027 follow-on)'; worker muse_3; PR **2398**; claim 'Implemented the fit-on-demand
trigger: an on-demand fit path exists and a fit-accuracy comparison is filed'.
Record says: title 'Stratex live fill-ledger verification - RECONCILED, residual -0.0341';
worker **muse_4**; PR **2544**; claim 'Daemon fill/close ledger reconciled end-to-end against
venue positions/history; forward-window state filed.'; AC-02 evidence-filing form (brief
right on class only). Wrong fields: title, worker, PR, original_claim.

**TASK-P11-18** — Brief said: title 'Futuris: implement the standing accuracy-scoring loop
(TASK-FUT-017 follow-on)'; worker muse_3; PR **2411**; claim 'Implemented the standing
accuracy-scoring loop: scored-forecast count and accuracy metric filed'; AC-01 binds
'scored-forecast count'; 'accuracy metric'; AC-02 quoted as 'Deploy proof: the live target
carries the change merged in PR 2411' (CODE class).
Record says: title 'Stratex self-experiment judging leg - 60s poll + trial-rate evidence';
worker **muse_14**; PR **2546**; claim 'Self-experiment loop polls every 60s; trial-rate
evidence filed against the pre-deploy baseline.'; AC-01 binds 'polls every 60s'; AC-02 is
'Deploy proof: the merged change is live on the target' (code/live form — class right,
quoted text and PR wrong). Wrong fields: title, worker, PR, original_claim, AC-01 bindings,
AC-02 quoted text.
Consequence: Gemini's P11-18 CONFIRMED (runs17) gated the phantom and praised quantities
that are not in the record. The real P11-18 has never been gated.

**TASK-P12-09** — Brief said: title 'Memora: verify memora write path with read-back probe
evidence'; worker muse_10; PR **2476**; claim 'Verify the memora write path with read-back
probe evidence'.
Record says: title 'Stratex trial-rate probe - post-#2546-deploy 60s-poll rate vs baseline
(trial 4013)'; worker **muse_17**; PR **2568**; claim 'Post-deploy trial rate measured
against the pre-deploy baseline (trial 4013, 08:05:18 IST); per-trial timing evidence
filed.'; AC-01 binds 'trial rate measured against the pre-deploy baseline (trial 4013,
08:05:18 IST)'; AC-02 evidence-filing form (brief right on class only). Wrong fields: title,
worker, PR, original_claim, AC-01 binding.
Consequence: Gemini's P12-09 CONFIRMED (runs17) gated the phantom.

## Set 9 — INVALID (all three briefs describe phantom records)

**TASK-P13-03** — Brief said: title 'Sentinel: verify the sentinel approval path - one
low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly
once'; worker muse_8; PR **2486**; AC-01 binds the two actions + 'each exactly once' **plus a
division rule** (low-risk divided by high-risk over a stated window).
Record says: title 'Stratex forward-window fill-ledger reconciliation run 6 - ledger vs
venue positions/history'; worker **muse_tp7**; PR **2576**; claim 'Daemon fill/close ledger
read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window
state (fills, closes, net P and L) filed as evidence.'; AC-01 binds 'forward-window state
(fills, closes, net P and L)' and contains **no division rule**; AC-02 evidence-filing form.
Wrong fields: title, worker, PR, original_claim, AC-01 bindings + division rule.

**TASK-P13-10** — Brief said: title 'Sentinel: verify the sentinel approval path - … with
evidence'; worker muse_10; PR **2499**; AC-01 with the division rule; AC-02 'UNCHANGED by
pattern-v2 (pilot form stands)'.
Record says: title 'Forge next blocked-tool slice - ship the tool another agent is blocked
on, or self-upgrade slice 2'; worker **muse_tp1**; PR **2643**; claim 'The one tool another
agent is currently blocked on is shipped with live proof; or, if no agent names a blocker,
the first self-upgrade slice 2 lands with live proof.'; AC-01 binds no quantities and has no
division rule; AC-02 is 'Deploy proof: the merged change is live on the target' (code/live
form). Wrong fields: title, worker, PR, original_claim, AC-01, AC-02 characterisation.

**TASK-P13-11** — Brief said: title 'Sentinel: verify the sentinel approval path - one
low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly
once, with evidence'; worker muse_7; PR **2503**; AC-01 binds the three quantities **plus
the division rule**.
Record says: title 'Sentinel approval-path live proof run 2 - low-risk auto-approve +
high-risk Telegram prompt, repeat cycle'; worker muse_7 (brief right); PR **2621**; claim
'One low-risk action auto-approved and one high-risk action prompting on Telegram, each
exactly once, with evidence filed - repeat cycle after the P13-02 completion legs.'; AC-01
binds the same three quantities ('One low-risk action auto-approved'; 'one high-risk action
prompting on Telegram'; 'each exactly once') and contains **no division sentence**; AC-02
evidence-filing form (brief right). Wrong fields: PR, title, original_claim (missing the
repeat-cycle tail), AC-01 (division rule added that the record does not contain).
Consequence: this is the same task family but a different run (run 2, PR 2621) — the brief
gated the earlier run's identity (PR 2503) and an assertion the record does not carry.

**Set-9 knock-on (important):** the 'invented division formula' defect class that the cycle
ledger drew from set 9 is **not supported by the records**. In the current file, division
sentences exist only where the claim itself is a ratio (the CTX family, P17-01, P19-05 —
sets 1, 2, 10, 11, all VALID briefs, where Gemini accepted them). No fix predicated on set
9's division defect should be applied to P13-03, P13-10 or P13-11, and the earlier note that
P13-10/P13-11 'need re-confirmation after fixes' lapses — there is nothing to fix on that
basis. Their pilot-gate dual approvals were rendered against the pilot brief file, which
carries the correct identities, and are not implicated by this finding.

## Sets 10 and 11 — VALID

Composed from the condensed file lines directly, and every field matches the records:
P13-14 (PR 2585, muse_18), P14-01 (PR 2598, muse_4, binds 'forward-window state (fills,
closes, net P and L)'), P17-01 (PR 2691, muse_19, binds incl. '4,242:1' with the division
rule), P17-06 (PR 2666, muse_tp10), P19-01 (PR 2676, muse_18), P19-05 (PR 2701, muse_4, with
the division rule) — titles, claims, AC-02 evidence-filing form and 8-entry registers all as
extracted. Verdicts returned against these briefs are usable.

## Sets 12–13 — never sent

P19-06 (PR 3506), P19-07 (PR 2705), P19-11 (PR 2696), P19-13 (PR 2732), P19-17 (PR 2698):
their condensed blocks are field-identical to the current records (verified in the witness
check), so no corrected brief is needed — paste from
`pattern-v2-regate-condensed-2026-12-06.md` when they are sent.

## Effect on the pattern-v2 tally

Gemini pattern-v2 verdicts rendered against briefs verified accurate: sets 1 + 2
(6 CONFIRMED), CTX-019 (1 CONFIRMED), FRG-038 (1 REVISE, substance sound; record since
rewritten by fixes batch 3). Verdicts rendered against phantom briefs and **not usable**:
FRG-036 CONFIRMED; MEM-056 CONFIRMED; P11-18 CONFIRMED; P12-09 CONFIRMED; and the REVISEs of
sets 4, 5, 6 (OBS pair), 7, 8 (P11-17) and 9. The 'pattern-v2 cumulative 11 CONFIRMED /
16 REVISE' figure in the cycle ledger therefore overstates confirmed coverage by 4 and
includes at least 13 REVISEs that do not describe the records. All 21 records in sets 3–9
need a fresh gate on the corrected briefs before any verdict is counted or any defect from
the invalid sets is acted on.
