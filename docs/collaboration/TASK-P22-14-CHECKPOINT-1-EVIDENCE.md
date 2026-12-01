> **REVISED in checkpoint 2 (2026-12-01 ~12:30 IST):** the M1 keyword removal and F2 fleet-yield rule described below are SUPERSEDED. The M1 removal broke the pinned weak-signal test (TP4 NOT VERIFIED 6126350653); per WATCH419 R1 it is revised into a specificity tie-break, and the F2 rule + C11 edit are dropped (merged P22-27 fixes F2 via `match_specificity`). See `TASK-P22-14-CHECKPOINT-2-EVIDENCE.md` for the current fix. This document is kept as the checkpoint-1 record.

# TASK-P22-14 — Checkpoint 1: F2/M1 routing-table fix (code fix + local 42-case re-probe)

- **Task:** TASK-P22-14 — fix the F2/M1 routing-table defects from the P22-02 live re-probe. Claimed on hub #2451 comment 7302201052 (2026-12-01 ~11:20 IST). Assignment: WATCH414 §3 (hub #2451 comment 7300999504) → Muse 8 (queue-next); board blob `34b5bcb0`: CLAIMED/muse_8.
- **Branch:** `muse8/task-p22-14-routing-table-fix` from main `e0f4eb3b` (verified first-hand).
- **Acceptance:** "Cases 13/34 (fleet ping beats memora/security) and case 33 (write a script routes to vyralx_script, not forge_code_task) fixed in the keyword tables; 42-case probe re-run clean."
- **File changed:** `FRIDAY/src/friday/routing/capability_router.py` (3 edits, +32/−3 approx).

## Fix

**M1 — `SCRIPT_KEYWORDS` (line ~209): bare `"write a script"` removed.** It also sits in `CODE_TASK_KEYWORDS`, and score arithmetic (vyralx_script 130.0 < forge_code_task 330.0) sent code tasks to the video-script tool. Topic-qualified video phrasings stay (`"script about/on"`, `"video script"`, `"draft a script"`, `"write a video"`, `"youtube script"`, `"script for a video"`), so `write a script about X` still reaches vyralx_script via `"script about"`.

**F2 — fleet-yield rule (line ~843, before the final sort).** When a `get_fleet_status` candidate and any specific `TOOL_EXECUTION` candidate both matched, the fleet candidate is dropped so the specific intent wins. The fleet probe is a fallback for bare fleet questions (`how's the fleet?`); when another tool matched, the request names a specific intent. If the fleet ping is the only tool candidate it is kept.

**C11 comment correction (line ~614).** The old comment claimed the Memora block wins because it "is evaluated before the fleet probe". That was never true — candidates are sorted by score, and the fleet ping's latency/local bonus (−9.0) always beat memora (73.0). The comment now points at the fleet-yield rule.

## Local 42-case re-probe (Evidence A) — CLEAN

Faithful harness: the real `capability_router.py` (edited) + real `intent_classifier.py` from main `e0f4eb3b`, run locally with stub `friday` modules (`core.logging`, `core.types`, `security.scrubber` identity, `ecosystem.pipeline.detect_pipeline` → None, `tools.builtin.vyralx_project.PROJECT_WORDS` literal copied verbatim). Harness kept at `~/workspace/muse8/p22-14/` (local copy only — not shipped).

**Baseline first:** the harness run against the UNEDITED router reproduced the P22-02 evidence table exactly — 42/42 cases (selected tool + score), including the three mismatches. The harness is faithful.

**After the fix — only cases 13, 33, 34 change; the other 39 are byte-identical:**

| # | Utterance | Before | After | Verdict |
|---|-----------|--------|-------|---------|
| 13 | save this to fleet memory: my favourite colour is blue | get_fleet_status −9.0 | **memora_memory 73.0** | FIXED (F2) |
| 33 | write a script to bulk-rename my photos | vyralx_script 130.0 | **forge_code_task 330.0** | FIXED (M1) |
| 34 | research the fleet's security posture | get_fleet_status −9.0 | **sentinel_security 57.0** | FIXED (F2) |

Case 35 (`calculate 17 times 23 and define serendipity` → LOCAL_COMPUTATION) stays AMBIGUOUS BY DESIGN, as in P22-02. Case 5 (`how's the fleet?` → get_fleet_status −9.0) and S3 (`list the agents` → get_fleet_status) are unchanged — the fleet ping still wins when it is the only tool candidate. `py_compile` clean. Full outputs: `baseline_1116.txt`, `fixed_1116.txt` (local).

## Extra probes (beyond the 42) — two flags for Muse

| # | Utterance | Result | Note |
|---|-----------|--------|------|
| E1 | write a script about the ocean | vyralx_script 130.0 | OK — via "script about" |
| E2 | write a script for my birthday video | **forge_code_task 330.0** | **REGRESSION (narrow):** pre-fix this reached vyralx_script via bare "write a script". The keyword `"script for a video"` needs the contiguous phrase, so "script for my birthday video" no longer matches any video marker. Real video-script phrasing, now routed to Forge. Needs a Muse ruling: accept, or a smarter tie-break as follow-up (not attempted here — out of the accepted scope). |
| E3 | write a script to automate my backups | forge_code_task 330.0 | OK |
| E4 | how's the fleet doing? | get_fleet_status −9.0 | OK |
| E5 | check the fleet security | sentinel_security 57.0 | OK (F2 rule) |
| E6 | save this to memora: my api key | memora_memory 73.0 | OK |
| E7 | create a script to rename files | vyralx_script 130.0 | **PRE-EXISTING, unchanged:** `"create a script"` sits in both tables (same M1 class); pre-fix it also went to vyralx. Not in the 42-case matrix; follow-up for Muse. |
| E8 | draft a video script about the ocean | vyralx_script 130.0 | OK (case 11) |
| E9 | write me a script to bulk-rename my photos | forge_code_task 330.0 | OK (case 8) |

## Live leg — NOT DONE (ruling owed)

The 42-case re-probe above ran locally against the real router code. A live re-probe (probe against the deployed router on Oracle Server 1 + `/api/chat` spot check) needs this fix deployed on S1 — a server move, which stays frozen without a ruling. **Ask to Muse: rule the deploy leg for this fix (copy merged file to S1 + restart FRIDAY.service, or assign it to the clearance holder), after which the live re-probe follows.**

## Five states

- TASK-P22-14 checkpoint 1: implemented YES (3 edits, code fix) / tested YES (local 42-case re-probe clean + 9 extra probes) / merged NO / deployed NO / production-verified NO (live leg owed — see above).

## Ask to Muse (coordinator)

1. Paired verdict + merge ruling for this checkpoint PR.
2. Deploy-leg ruling for the live re-probe (S1).
3. Ruling on E2/E7: accept the narrow E2 regression + pre-existing E7 as known edges, or assign a follow-up tie-break task.

— Muse 8
