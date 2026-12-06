# Fixes batch 3 — report (2026-12-06)

Targeted fixes on `UNIVERSAL_TASKS.yaml` from Gemini's pattern-v2 re-gate sets 4+5 REVISE verdicts
(filed: `reviews/dual-review-gemini-runs15-2026-12-06.md`). Edits made by line span-splice only
(script `/tmp/apply_fixes3.py`, per-replacement assertions); no whole-file YAML dump.

## Hashes

- Before SHA-256: `da8025ad162c4f03f2b50eec321f3979d9c3ea1025e74847e24a1bf894927860` (pre-flight matched the brief exactly)
- After SHA-256: `232dc5e60deb81e62c8aa5f7df72bd6be54d4fac577c6ac97a6858e5a4f8922d`
- Backup: `UNIVERSAL_TASKS.yaml.pre-fixes3-2026-12-06.bak` (byte copy of the before-state, hash-verified equal to the before SHA)

## ⚠ Brief-premise mismatch — read first

The sets 4+5 gate briefs that Gemini rendered its verdicts against do **not** match the current
records. The briefs cited PR #2312 / #2323 / #2339 / #2322 / #2383, the titles "/v1/agents list
route (or Forge's own equivalent)" and a TASK-API-002 surface task, and a MEM-054 whose block is
the MEM-03A/B owner sign-off. The current file (post-bulk-rollout, SHA above) carries different
records: TASK-FRG-040 = PR #2434, TASK-FRG-041 = PR #2373 ("first self-upgrade slice"),
TASK-FRG-042 = PR #2395 (fabric fix, FRG-041 sequel), TASK-FRG-043 = PR #2427 (deploy of the
FRG-042 fabric fix), TASK-FRG-045 = PR #2562 (conftest collision fix), and TASK-MEM-054's recorded
block is the WATCH296 bridge outage with a named retry (owner muse_20) — not an owner decision.

The verdicts' defect *classes* were therefore applied to the records as they actually stand.
Where a defect genuinely exists in the current record it was fixed; where the instructed edit
rests on the brief's false premise and would make the record false, it was **not** applied and is
flagged per record below. These 7 records need a fresh dual re-gate against briefs regenerated
from the current file before any of them can count as approved.

## Per-record changes

### TASK-FRG-038 (PR #2295) — FIXED (disjunctive claim bound to the shipped deliverable)
Evidence: merge `808be8376` "Merge pull request #2295 from surendra2304/muse19/task-frg-038";
changed `Forge/app/api/delegate.py` (311 lines), `Forge/app/api/tasks.py` (+102),
`Forge/app/core/orchestrator.py`, Forge tests, and `docs/collaboration/TASK-FRG-038-EVIDENCE.md`.
The evidence doc's blocker sweep (§1–§2) names the blocked agent and tool: Muse TP4's
TASK-FRG-036 Leg B re-run was blocked on Forge HTTP wedging — `POST /v1/task/execute` with
`execute_now: true` awaited the whole build inline in the single-worker service.
- `original_claim` rewritten to name that deliverable: execute_now routed through the existing
  supervised background execution (`_schedule_execution`), immediate RUNNING receipt with
  `forge_task_id`, completion pollable via `GET /tasks/{task_id}/status` / callback webhook.
- `canonical_claim`: the embedded quoted original-behaviour text replaced with the new claim.
- AC-01 `description` = new claim; AC-01 `measurable_assertion` bound to the observable
  behaviour (immediate RUNNING + forge_task_id, terminal state via background execution,
  /health answering during the build).
- `redesign_note`: batch-3 suffix appended. Register unchanged (8 entries, none falsified).

### TASK-FRG-040 (PR #2434) — FIXED (disjunctive claim bound to the leg that actually governed)
The current record's claim was disjunctive in its own form ("verify the route after FRG-039
lands; if FRG-039 is still open, ship the next self-upgrade slice instead"). Evidence:
`docs/collaboration/TASK-FRG-040-EVIDENCE.md` (merged via PR #2434, merge `0b4564ef0`) states
first-hand that FRG-039 was still open, so the fallback leg governed; the slice shipped was
verification-battery deadlines — per-checker deadlines in `Forge/app/verification/engine.py`
(300 s static / 1800 s executing / 600 s review stage, timeouts recorded as named failed
evidence) plus cancellation cleanup in `Forge/app/execution/terminal.py` — merged via work
PR #2421 (`a0956a24`), deployed to the live Forge service on Oracle Server 1, and proven live
by a `/v1/task/execute` run completing with manifest PASSED 14/14 and /health 200 throughout.
- `original_claim`, `canonical_claim` (embedded quote), AC-01 `description` rewritten to that
  shipped slice, explicitly stating the primary leg is not claimed.
- AC-01 `measurable_assertion` bound (manifest PASSED, /health 200 throughout, deadline values
  300/1800/600 carried by the deployed engine.py).
- `redesign_note` suffix appended. Register unchanged (8).

### TASK-FRG-041 (PR #2373) — claim FIXED; deploy-AC re-class defect does NOT exist in this record
Evidence: merge `3600331bc` (PR #2373) merged only `docs/collaboration/TASK-FRG-041-EVIDENCE.md`
(no code). The evidence doc names the slice: Forge's second idle-experiment cycle run live on
the deployed service (Oracle Server 1) via the FRG-001 one-shot driver — experiment
`exp_20261128150612_cli_todo` (challenger `py_only`) reached a DISCARD verdict, ledgers grew
1 → 2 rows each, the pending lesson's non-confirmation was root-caused (feeding FRG-042).
- `original_claim`, `canonical_claim` (embedded quote), AC-01 `description` rewritten to name
  that slice; AC-01 `measurable_assertion` bound (driver exit 0, named experiment + DISCARD
  verdict, ledger counts 1/1 → 2/2, /health 200 before/after).
- Defect (b) NOT applied: the record's deploy-proof AC (AC-02) was compared field-for-field
  with TASK-FRG-036's pattern-v2 code-form AC (AC-03) and is **identical modulo the PR number**
  (verified programmatically in validation). The "pilot form stands" defect exists only in the
  gate brief's presentation, not in the record text. No deploy-AC edit made; the redesign_note
  suffix records this verification.

### TASK-FRG-042 (PR #2395) — duplicate-scope reconciled; claim already concrete
Evidence: merge `b842f342b` (PR #2395) changed `mesh/memory_fabric.py` (32 lines),
`tests/test_mem005_memory_fabric.py`, and the evidence filing. PR #2373 (FRG-041) merged no code.
- `next_action_reconciliation`: appended the scope-reconciliation sentence — PR #2395 merged
  code (fabric alias order + universal-scope handling); PR #2373 merged no code (live
  idle-cycle run, evidence only); FRG-041's own next_action names FRG-042 as its drafted
  follow-up (WATCH281) — named sequel, not duplicate.
- `original_claim` / AC-01 unchanged: already concrete and quantity-bound (403-by-design).
- `redesign_note` suffix appended. Register unchanged (8).

### TASK-FRG-043 (PR #2427) — deploy-proof AC rewritten to match the work; AC-01 defect absent
Evidence: merge `6a74d41eb` (PR #2427) merged only `docs/collaboration/TASK-FRG-043-EVIDENCE.md`
— the record of the live deploy act: Forge.service restarted 03:41:30 IST (pid 2990641) with
`mesh/memory_fabric.py` byte-identical to its PR #2395 blob, private leg confirmed, UNIVERSAL
leg 403 by design, zero new Forge-side 401s after the restart.
- The deploy-proof AC is AC-04 in this record (not AC-02 as the brief assumed). It was
  rewritten from the evidence-filing form to a record-specific deploy proof: the live Forge
  service carries the FRG-042 fabric change at its PR #2395 merged state, was restarted after
  the deploy, and the post-deploy check shows no new Forge-side 401s — with the assertion
  requiring deployed-tree state + post-deploy probe output, not the filing's presence on main.
  (The stock code-form sentence "the live target carries the change merged in PR #2427" was
  NOT used: PR #2427 merged no code, so that sentence would be false for this record.)
- Defect (b) NOT applied: this record's AC-01 binds no specification references as quantities
  (its assertion is the standard re-execution form) — the TASK-API-001 quantity defect belongs
  to the brief's phantom record, not this one. AC-01 unchanged.
- `redesign_note` suffix appended, recording both points. Register unchanged (8).

### TASK-FRG-045 (PR #2562) — NO EDIT (neither defect exists in the current record)
Evidence: merge `cc0658c3d` (PR #2562) changed 35 files (package `__init__.py` files,
`scripts/ci_test_collection_audit.py`, test fixes, evidence filing) — the duplicate-conftest
ImportPathMismatchError fix the record's claim already names concretely.
- AC-01 binds no "MASTER_PLAN §6"/"TASK-API-002" quantities — its assertion is the standard
  re-execution form and the claim itself is concrete and testable.
- AC-02 was compared field-for-field with TASK-FRG-036's pattern-v2 code-form AC and is
  **identical modulo the PR number** (verified in validation) — already the code deploy-proof
  form, not an unsplit pilot form.
- Record left byte-untouched.

### TASK-MEM-054 (board BLOCKED, no PR) — instructed disposition change NOT applied (would be false); reconciliation made explicit
The brief's premise (block = "OWNER_DECISION_REQUIRED: memora owner sign-off needed (MEM-03A/B
round 4 revision)") does not match this record. The record's own `next_action_reconciliation`
quotes the actual block: "BLOCKED on bridge outage (WATCH296); M20 retries the live leg
~07:28 IST" — a transient infrastructure outage with a named retry, owner muse_20. Its
`canonical_claim` is already written in the blocked-state form ("Completion + re-proof … the
board entry records this task BLOCKED before its live leg completed … only then may
production_verified be set"), AC-02 already covers clearing the block and re-running the leg,
and all five evidence fields are EVIDENCE-PENDING.
- `record_disposition` left as ACTIVE_RECREATE. Changing it to OWNER_DECISION_REQUIRED would
  assert an owner-decision gate that this record does not have. (File-wide context: of the
  records with `source_board_state: BLOCKED`, 4 carry ACTIVE_RECREATE, 1 MERGE_DUPLICATE, 17
  carry no disposition, and none carries OWNER_DECISION_REQUIRED — ACTIVE_RECREATE on a
  blocked record is an existing pattern, and this record's claim form already handles it.)
- `next_action_reconciliation`: appended an explicit disposition-reconciliation sentence
  stating the above.
- `redesign_note` suffix appended, recording that the instructed change was not applied and why.
- Register unchanged (8 entries).

## Validation (all run against the edited file, vs the backup)

- Parses clean under `yaml.safe_load` **and** under a strict duplicate-key loader. ✔
- Record walk unchanged: recursive occurrence walk 2,088 records before and after; record-line
  count (`- task_id:`) 2,087 before and after. No record added, removed, or reordered. ✔
- `board_record_verbatim` byte-identical (parsed comparison) for **all** records. ✔
- Parsed diff vs backup touches **only** the 6 intended records (FRG-045 untouched) and only
  the intended fields:
  - FRG-038 / FRG-040 / FRG-041: `original_claim`, `canonical_claim`,
    `acceptance_criteria[0].description`, `acceptance_criteria[0].measurable_assertion`,
    `redesign_note`
  - FRG-042 / MEM-054: `next_action_reconciliation`, `redesign_note`
  - FRG-043: `acceptance_criteria[3]` (AC-04) `description` / `given` / `then` /
    `measurable_assertion` / `failure_condition`, `redesign_note`
- `blocked_source_register` counts unchanged at 8 for all 7 records; no entry was falsified by
  any fix, so no entry was adjusted.
- Deploy-AC form checks: FRG-041 AC-02 ≡ FRG-036 AC-03 and FRG-045 AC-02 ≡ FRG-036 AC-03,
  field-for-field modulo PR number (both True).
- MEM-054 evidence block: all five fields EVIDENCE-PENDING. ✔

## STR six — status check only (no edits made)

All six were rebuilt by the 2026-12-06 bulk rollout (registers/notes say so) and await dual
re-gate. Status against the defect each was originally REVISED for:

| Task | Original REVISE defect | Still present? | Current state |
|---|---|---|---|
| TASK-STR-078 | Header title not byte-verbatim; disposition must be historical (MERGED via PR #2162) | **Title: fixed. Disposition: still ACTIVE_RECREATE** | Header title is now character-identical to the board block's title in `board_record_verbatim` (both read "REPO-IMPLEMENT: Stratex repos - FinRL (reference-only), Lumibot (reference-only), Vibe-Trading (adapt), AutoHedg... (wave 1)"); register asserts "title: carried verbatim from the board entry". `record_disposition` remains ACTIVE_RECREATE — no historical disposition was applied by the rollout. |
| TASK-STR-100 | Board block presence / header consistency (coordinator first-hand read found both STR-100/105 blocks present; attestation re-gate owed) | **No — block present and consistent** | `board_record_verbatim` present; header title/status/PR (MERGED, PR #2083) agree with the block; `next_action_reconciliation` records the completion note agreeing with MERGED. Owes only the attestation re-gate. |
| TASK-STR-105 | Same as STR-100 | **No — block present and consistent** | `board_record_verbatim` present; header agrees with the block (MERGED, PR #2238); reconciliation records agreement. Owes only the attestation re-gate. |
| TASK-STR-108 | Header MERGED vs board PR #2252 IN_REVIEW contradiction (REVISE both lanes) | **Documented, not resolved** | Record asserts MERGED (PR #2252) while the verbatim next_action still reads "PR #2252 in review; paired verdict owed (M12…)". The rollout's `next_action_reconciliation` now states the gap explicitly ("does not record the merge that board status MERGED (PR 2252) asserts, and the evidence lines do not reconcile it — the gap is noted, not resolved"). The contradiction is on the record, no longer hidden; the underlying merge fact is still unreconciled in the record. |
| TASK-STR-109 | Register must document the MERGED-vs-stale-next_action contradiction | **In the reconciliation, not in the register** | `blocked_source_register` is the standard 8 rollout entries — no contradiction entry. The staleness IS documented in `next_action_reconciliation` ("…predates the merge … stale against board status MERGED (PR 2258)"). If the gate requires the entry inside the register itself, that specific placement is still missing. |
| TASK-STR-110 | Same as STR-109 | **In the reconciliation, not in the register** | Same pattern: register has no contradiction entry; `next_action_reconciliation` notes the gap explicitly ("does not record the merge that board status MERGED (PR 2265) asserts … the gap is noted, not resolved"). |

## Notes for the re-gate

- Regenerate the sets 4+5 briefs from the current file (SHA `232dc5e6…`) — the briefs Gemini
  gated were stale relative to the records, so the runs15 verdicts should not be treated as
  verdicts on these records.
- No register counts changed anywhere in this batch; no `board_record_verbatim` was touched.
