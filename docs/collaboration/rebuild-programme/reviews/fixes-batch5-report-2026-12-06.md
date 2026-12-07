# Fixes batch 5 — report (2026-12-06)

Scope: correct the 6 brief-derived records that failed the Gemini fixes-batch-4 re-gates —
TASK-VYR-110, TASK-VYR-111, TASK-VYR-112 (dual-review-gemini-runs27-2026-12-06.md, set 8) and
TASK-WEB-004-FIX-01, TASK-WEB-004-FIX-02, TASK-WEB-004-FOLLOWUP-01 (dual-review-gemini-runs28-2026-12-06.md, set 9).
Both GATE files were read in full before editing. (runs28 was filed at 07:53 UTC, during this batch's start-up;
it was read before any edit was made.)

## File integrity
- Pre-edit sha256 (verified before editing, and re-verified immediately before install):
  `30ad4ce579d7a4eb04ea61085a26e4688fdc5d7d321d2fdae496ed7365ff0cbd` — matched the required value.
- Backup: `UNIVERSAL_TASKS.yaml.pre-fixes5-2026-12-06.bak`, sha256 identical to the pre-edit file
  (`30ad4ce5…`), byte-compared with `cmp` (identical).
- Post-edit sha256: `97396e94e46c54f0d1194cb2912cab8e68e65606037e472ce54ba4f79e62239b`
- Records changed: 6 of 6 targets. Nothing outside the 6 records was changed.

## Validation
- Strict duplicate-key parse of the whole edited file (PyYAML with a duplicate-key-raising mapping
  constructor): **OK — no duplicate keys, full document parses.**
- Diff vs the pre-fixes5 backup: 53 old lines changed → 64 new lines (53 replacements + 11 appended
  register lines). Every hunk lies inside the 6 target record spans (old-file lines 95808–96569;
  the records occupy 95805–96592). No hunk touches any `source_brief_text` block or any other
  verbatim-carried text — verbatim fields are byte-identical.
- Each edited record was fragment-parsed after the edit and its field values confirmed (below).

## Per-record changes

### TASK-VYR-110, TASK-VYR-111, TASK-VYR-112 (identical change set; register 10 → 12 entries)
Source check first: each record's `source_brief_text` states a claim, a proof route and an evidence
contract — it does **not** state a task_class or a scoreboard_tier. Those two values entered the
records as surge-preparer normalisation (the records' own `author` field says so), i.e. they are
unsourced assertions. The brief **does** state the proof route on a unique host:port
(VyralX-Server:8010) — so `target_host: VyralX-Server` is brief-sourced and was kept.
1. `task_class: live_service` → `BLOCKED_SOURCE`; `scoreboard_tier: P0_SCOREBOARD` → `BLOCKED_SOURCE`
   (Gemini runs27 defect 1). New register entry appended stating both are not stated in the brief or
   any other source available to the record, and the asserted values are withdrawn.
2. `assigned_worker: ""` → `BLOCKED_SOURCE`; `original_claim: null` → `BLOCKED_SOURCE`
   (runs27 defect 4). New register entry appended: unstated, not empty; the brief's claim text is
   carried as `canonical_claim` only.
3. Register entry [2] contradiction resolved from the record's own text (runs27 defect 3):
   `live_proof_route.target_service` populated as `"VyralX-Server:8010"` — the host:port named in the
   brief's own proof route (source_brief_text, AC-02, AC-03) — and entry [2] rewritten to say the
   target_service is carried from the brief's proof route. Consequential adjustment: register entry
   [4]'s "not derivable" list also named `target_service`; it was removed from that list so the
   record does not keep the same contradiction in a second entry.
4. `source_board_state: MERGED` → `BLOCKED_SOURCE` (runs27 defect 2). The register's contradiction
   entry was rewritten and `next_action_reconciliation` rewritten to state plainly: no board block
   exists for this record, its board state and PR are BLOCKED_SOURCE (not invented), and the record
   is a brief-derived DRAFT awaiting a sourced board state.
5. `redesign_note`: batch-5 sentence appended per template, naming the changes above.

### TASK-WEB-004-FIX-01, TASK-WEB-004-FIX-02 (identical change set; register 10 → 12 entries)
Source check: the brief text carried in each record states no task_class (scoreboard_tier already
read BLOCKED_SOURCE, with its register entry already present).
1. `task_class: live_service` → `BLOCKED_SOURCE` (runs28 defect 1), with an appended register entry.
2. `assigned_worker: ""` → `BLOCKED_SOURCE`; `original_claim: null` → `BLOCKED_SOURCE` (runs28 defect 3, first clause),
   with the same appended register entry as the VYR records.
3. `source_board_state: MERGED` → `BLOCKED_SOURCE` (runs28 defect 2); register contradiction entry and
   `next_action_reconciliation` rewritten exactly as for the VYR records.
4. `redesign_note`: batch-5 sentence appended, noting the retained route values (see Refusals).

### TASK-WEB-004-FOLLOWUP-01 (register 12 → 13 entries)
task_class and scoreboard_tier already read BLOCKED_SOURCE (Gemini passed Check 5 for this record).
1. `assigned_worker: ""` → `BLOCKED_SOURCE`; `original_claim: null` → `BLOCKED_SOURCE` (runs28 defect 2, first clause),
   with the appended register entry.
2. `source_board_state: MERGED` → `BLOCKED_SOURCE` (runs28 defect 1); register contradiction entry and
   `next_action_reconciliation` rewritten as above.
3. `redesign_note`: batch-5 sentence appended.

## Disposition decision (all 6 records): ACTIVE_RECREATE kept
Gemini's WEB defect 4 (and the VYR disposition line) held ACTIVE_RECREATE unsound *on a MERGED
record lacking a verbatim block and any PR*. That premise is now removed: the records no longer
assert a MERGED board state. What remains is brief-sourced content — a canonical claim plus ACs
describing re-execution/re-proof work, status DRAFT, claimable false, and an outstanding
TASK-STANDARD-v1 re-proof — which still supports ACTIVE_RECREATE as the record's role in the
rebuild programme. Changing the disposition (e.g. to a CLOSE_* value) would itself be an unsourced
assertion, so no disposition edit was made; this is flagged here rather than guessed, per the
batch instruction.

## Refusals / non-changes, with reasons
1. **WEB-004-FIX-01/02 route values NOT removed** (runs28 defect 3, second clause — "AC-02 and 5 of
   13 live_proof_route keys assert concrete host/route details (FRIDAY-Server:10000) despite
   board_record_verbatim being absent"). These records are brief-derived, not board-derived: the
   host/route values are the brief's own proof-route text, carried verbatim in `source_brief_text`
   ("On the served web host (FRIDAY-Server:10000 or active web URL, never a health check)…") and
   mirrored in AC-02, `verification_method`, `target_server`, `target_service` and `target_host`.
   They are therefore sourced — from the only source these records have — and per the batch rule
   only unsourced assertions become BLOCKED_SOURCE. If a future gate rules that brief-sourcing is
   insufficient for route keys, that is a standard-level decision for the coordinator, not an edit
   this batch was directed to make.
2. **FOLLOWUP-01 route keys NOT edited** (runs28 defect 2, parenthetical — "2 of 13 live_proof_route
   keys remain non-BLOCKED_SOURCE"). In the record as it stands, every `live_proof_route` value
   except `proof_route_id` (the record's own identifier) already reads BLOCKED_SOURCE; no concrete
   route value could be matched to that sub-point, and no route-key edit was directed. Flagged for
   the coordinator in case Gemini was reading a different key set (e.g. counting `proof_route_id`).
3. **Trailing surge-preparer comment blocks NOT edited.** The comment lines between records (e.g.
   "# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum…") sit outside the
   6 record mappings and still assert the pre-fix values. They were left byte-identical under the
   "change nothing outside these 6 records" rule; they are stale preparer annotations and a future
   batch should decide whether to refresh or strip them.
4. **VYR register entry [4] adjusted beyond the literal defect-3 wording** (not a refusal — a noted
   consequential edit): removing the target_service contradiction required striking `target_service`
   from entry [4]'s not-derivable list as well as rewriting entry [2]; leaving it would have kept
   the same internal contradiction Gemini flagged.

## Post-edit record state (fragment-parsed, all 6)
- task_class / scoreboard_tier / source_board_state / assigned_worker / original_claim:
  `BLOCKED_SOURCE` in all 6 records.
- VYR-110/111/112: `live_proof_route.target_service = "VyralX-Server:8010"`, register 12 entries.
- WEB-004-FIX-01/02: `target_service = "FRIDAY-Server:10000"` (brief-sourced, retained), register 12 entries.
- WEB-004-FOLLOWUP-01: `target_service = BLOCKED_SOURCE` (its brief names no host:port), register 13 entries.
- All 6: status DRAFT, claimable false, record_disposition ACTIVE_RECREATE (see decision above),
  redesign_note carries both the batch-4 and the new batch-5 sentences.
