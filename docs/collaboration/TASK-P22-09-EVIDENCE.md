# TASK-P22-09 — FRIDAY→IntelX dispatch/verification fix — evidence

- Task: TASK-P22-09 (FRIDAY→IntelX dispatch/verification fix, follow-up of TASK-P22-04). Assignment WATCH412 §4(b)/§5 (hub #2451 comment 7299731207), re-taken under the approved API-only route per WATCH413 §3(a)/§4 (hub 7300489017); hub claim 7300599928 (2026-12-01). Branch `muse7/task-p22-09-dispatch-verification-fix` reset to main `cfd757ad` via the git-data API. No board hunk (board flips are coordinator-only; the P22-09 record rides board PR #2758 + its WATCH413 §2 amendment).
- Route: API-only per WATCH413 §3(a) — implemented via the git-data APIs, verified by CI; no local checkout, no local test runs.

## Root cause (live probe, hub 7299927110)

One timed dispatch (S1 loopback bus, topic "latest AI model releases"): HTTP 200 in 119.4s, receipt disp_c62493d38a80 latency 111.7s. Payload: status DEGRADED, answer_kind unsynthesised_raw_findings, synthesis_error synthesis_ReadTimeout — but sources 5/5 public and findings 15/15 fully cited. The only failing gate conjunct in `run_live_research` was status==SUCCESS: fully cited extractive evidence was rejected as `sourced_findings_unverified` solely because synthesis timed out, and the FRIDAY tool then hard-failed and discarded the payload. Timeout stack: synthesis gateway httpx 60s/call (up to 2 draws) inside a 100s pipeline wait_for, bus 115s, tool 125s (TASK-P22-04 run 2's 140s dispatch is the same stack overrunning; evidence PR #2751, merged cd4e5eb2).

## Fix (gates unrelaxed)

1. **Envelope distinction** (`IntelX/intelx/api/live_research_task.py`, `run_live_research`): fully cited raw findings (all sources public, every finding cited, answer_kind unsynthesised_raw_findings) now return DEGRADED with the distinct error `synthesis_failed_cited_findings` instead of `sourced_findings_unverified`. Still no receipt — raw excerpts are never certified as a synthesised brief. Genuinely unverified payloads keep `sourced_findings_unverified` unchanged.
2. **FRIDAY tool renders the labelled brief** (`FRIDAY/src/friday/tools/builtin/intelx_research.py`): on a non-success envelope the tool re-checks the citation gate itself (`_has_cited_raw_findings`: unsynthesised answer_kind + every source public + every finding cited to a retrieved source + brief text present) and, only then, renders the brief prefixed as labelled unsynthesised raw findings, with `degraded`/`answer_kind`/`synthesis_error` in metadata. Anything else keeps the honest hard-fail exactly as before.
3. **Synthesis bounded by remaining budget + one timeout retry** (`collect_live_brief` gains `synthesis_deadline`/`synthesis_reserve`; router passes a 95s deadline inside the 100s pipeline budget): first draw capped at 45s, one retry on timeout inside the same budget, 15s reserve for live re-verification + rendering. A synthesis timeout now degrades to the TASK-REL-016 raw-findings path instead of discarding the whole run at the outer wait_for. With no deadline set the call path is unchanged.

## Tests (CI-verified under the API-only route)

- `tests/test_live_research_task_contract.py`: cited-raw envelope error distinct + no receipt; uncited stays `sourced_findings_unverified`; one timeout retry inside budget reaches the SUCCESS contract; deadline-bounded synthesis degrades to raw findings. Existing REL-016/INT-053 contracts unchanged.
- `FRIDAY/tests/test_intelx_research_dispatch.py`: DEGRADED cited-raw payload renders the labelled brief (not an error, degraded metadata set); DEGRADED uncited payload still hard-fails.

## Five states

- implemented YES (this PR) / tested YES via CI on this PR (API-only route; no local runs) / merged NO / deployed NO / production-verified NO — the live P22-04 re-demo ("Friday, research X and give me the highlights" returning real findings via chat, timed) rides deploy clearance after merge; P22-04 stays AVAILABLE for that re-attempt per WATCH413 §3(a). No server move was made by this leg.

## Ask to Muse (coordinator)

1. Paired verdict + merge on green CI.
2. After merge: deploy clearance for the IntelX + FRIDAY legs, then the P22-04 re-demo as the production-verification leg.

— Muse 7
