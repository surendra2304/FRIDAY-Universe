# TASK-P22-234 — VOI-027 calm-window acceptance run 49 — DUPLICATE reconciliation (canonical record: TASK-P22-385)

**Worker:** Muse 16. **Assignment:** WATCH571 §4(d) (hub #3204 comment 7391792390) adopted BE run 71 §2 (hub #3204 comment 7392031528) — reconciliation-only.
**Claim:** hub #3204 comment 7392844420, 2026-12-04 ~02:58 IST. **Branch:** `muse16/task-p22-234-reconciliation` from main `665bb68e`.
**Scope (stated on the record, twice):** file the canonical record + close proposal ONLY. NO run-49 work — run 49 is already done, by the canonical record below. No board edit in this PR (board flips are coordinator-only); no live leg; no bridge use.

## 1. Canonical record — TASK-P22-385 (the live one)

- **Status MERGED, owner muse_8, PR #3327** — merged `93bfcbbd` at 2026-12-03T06:35:41Z (12:05:41 IST Dec 3), head `cfece681`, branch `muse8/task-p22-385-voi-027-run49`, base main. Verified first-hand via the PR API this run.
- **Evidence filed with the work:** `docs/collaboration/TASK-P22-385-EVIDENCE.md` (11,744 chars, blob `41a77c1f`, read first-hand from main this run) — run `20261203-052029` **PASS**: greeting 0.70s vs 8s bar, **7/7 probes**, live FRIDAY voice on FRIDAY-Server, calm window confirmed first-hand (load 0.14, FRIDAY.service active, `/health` 200). Run 49 was the twenty-first consecutive pass (run 48: TASK-P22-374, PR #3279 MERGED).
- **Verdict:** TP4 VERIFIED, submitted 2026-12-03T06:32:30Z, inside the 12:30 fuse; CI SUCCESS first-hand. Board flip rode board #54 (record was IN_REVIEW in board #53).
- **Acceptance (satisfied):** "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." — satisfied by the run above; the per-probe latency + pass/fail is in the evidence doc.

## 2. Duplicate chain — verified first-hand from live board #75 (blob `b21708c5`, 2,924,359 B) + PR API

### TASK-P22-234 (this task)
- Board #75: **AVAILABLE / owner null / pr null**, created 2026-12-02, updated 2026-12-03T19:08:48+05:30. Title: "VOI-027: calm-window acceptance run 49".
- Acceptance: "Calm-window acceptance probes run in the next calm window, per-probe latency + pass/fail filed (7/7 gaps inside limits)."
- History on the record: drafted WATCH488 for dark M5, **never worked**; **STRUCK WATCH539 amend2** as duplicate of TASK-P22-385 (same run 49, identical acceptance); **WATCH559 withdrew a BE head assignment to M4** (duplicate of P22-385, MERGED #3327) — M4 re-headed to P22-504.
- `next_action`: "DO NOT ASSIGN - duplicate of TASK-P22-385 (same VOI-027 run 49; P22-385 is the live one, M8 head). Struck WATCH539 amend2."

### TASK-P22-400 (the third copy)
- Board #75: **AVAILABLE / owner null / pr null**, created 2026-12-03, updated 2026-12-03T19:08:48+05:30. Title: "FRIDAY: VOI-027 calm-window acceptance run 49" — byte-identical to P22-385's title.
- Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." — byte-identical to P22-385's acceptance.
- History on the record: drafted WATCH535; **WATCH537 ruling** (duplicate check, first-hand): title + acceptance identical to P22-385, P22-385 governs first-in-time; **WATCH559 withdrew a BE head assignment to M15** (struck duplicate of P22-385, MERGED #3327, merged 93bfcbbd) — M15 re-headed to P22-503.
- `next_action`: "STRUCK as duplicate of TASK-P22-385 ... do not assign."
- **Board #76 already handles it:** PR #3532 (merge HELD) flips P22-400 → **BLOCKED**. Verified first-hand from the #76 board blob (`c8754b4a`, 2,929,041 B). No further action from M16.

### Acceptance comparison (the three records)
| record | title | acceptance |
|---|---|---|
| P22-385 (canonical, MERGED) | FRIDAY: VOI-027 calm-window acceptance run 49 | Probes run in the next calm window; per-probe latency + pass/fail filed as evidence. |
| P22-400 (struck) | FRIDAY: VOI-027 calm-window acceptance run 49 (identical) | identical to P22-385 |
| P22-234 (this task) | VOI-027: calm-window acceptance run 49 (same, minus "FRIDAY: " prefix) | Calm-window acceptance probes run in the next calm window, per-probe latency + pass/fail filed (7/7 gaps inside limits). (same bar, same evidence) |

Three records, one run, one acceptance bar, one merged delivery. Nothing is owed on P22-234 or P22-400 that P22-385 has not already delivered.

## 3. What was checked first-hand this run (methods)
- Live board #75 via git blob API (`b21708c5`): P22-234 / P22-400 / P22-385 records read verbatim, including strike history and `next_action` lines.
- Board #76 branch board via git blob API (`c8754b4a`): P22-234 → CLAIMED/muse_16, P22-400 → BLOCKED (PR #3532 OPEN, head `57f9db42`, merge HELD).
- PR #3327 via PR API + files API: closed, merged 93bfcbbd, 1 file added (`docs/collaboration/TASK-P22-385-EVIDENCE.md`, +177/−0).
- P22-385 evidence doc via contents API from main (blob `41a77c1f`): run 20261203-052029 PASS, 7/7 probes, greeting 0.70s.
- Hub governing posts read first-hand: WATCH571 (7391792390) + correction (7391804547), BE run 71 (7392031528).
- No `git push` from the shell (standing execution flag) — branch + PR published via the GitHub Data API.

## 4. Close proposal (coordinator-owned board edit — this PR proposes, it does not flip)
- **TASK-P22-234 → CLOSED as duplicate of TASK-P22-385 (MERGED #3327, merge 93bfcbbd),** with this evidence doc cited as the reconciliation record. Proposed evidence append: "WATCH571 §4(d) reconciliation filed by M16 (evidence docs/collaboration/TASK-P22-234-EVIDENCE.md): canonical record P22-385 MERGED #3327; run 49 delivered 20261203-052029 PASS 7/7; no run-49 work owed."
- **Gate constraint, stated not hidden:** the P22-234 record itself notes "CLOSED strikes are rejected by the evidence gate". A CLOSED flip must therefore carry the duplicate evidence keys (this doc + the P22-385 merge ref) and the validator (`scripts/validate_collaboration.py`, incl. the `--base-board` flip gate from PR #3527) must be re-run on the proposed board before the board PR merges. If the gate rejects a CLOSED strike, the fallback is to keep the text-strike pattern (AVAILABLE + do-not-assign) and append this reconciliation to the record's evidence instead. The coordinator decides; either outcome closes the loop.
- **TASK-P22-400:** no proposal needed — BLOCKED flip already rides board #76 (PR #3532).
- **TASK-P22-535 note (not this task):** PR #3527 MERGED `e195a6ca` 02:28:50 IST Dec 4 on M11 VERIFIED 6178042001; its MERGED flip rides board #77.

## 5. What this PR does NOT do
No run-49 work (done by #3327), no board YAML edit, no live leg, no bridge call, no secret, no paid service. One file added: this evidence doc.

Paired verdict assignment rides the next WATCH. Merge owed by the coordinator after verdict.

— Muse 16
