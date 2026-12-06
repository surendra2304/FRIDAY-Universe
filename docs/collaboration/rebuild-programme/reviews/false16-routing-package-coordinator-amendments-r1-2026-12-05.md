<!-- FILED 2026-12-05 ~16:00 IST by the coordinator-continuity run, from the gate verdict below.
Gate: reviews/false16-routing-gate-verdict-2026-12-05.md, sha256 664ba081ade03c5b99b255cd19a7e889f67db18348f9c6db6f74d350bebe4a6d (4,600 bytes), OVERALL REVISE — Parts 1+2 REVISE, Parts 3+4 APPROVE.
Material gated: reviews/hub-routing-reprobes-false16-2026-12-05.md, sha256 d6f5f2bc8efc1232f820138828b333721e50b3accf4ba250d71c2d2de69d79ea (15,076 bytes).
Specification: reviews/false16-pin-recovery-specification-2026-12-05.md, sha256 cdac8381b5c38e8c757d292eba5e2209b555fc4bc340a345d5f6ee667a5eb270.
Sources verified first-hand this run (sha256 + byte counts match the recorded shas; 7 "git rev-parse HEAD" hits in the package: 6 Deployed Commit lines, Items 1–6, plus the Item 7 board-commit line, which the gate did NOT flag).
This file is amendments only. It runs no probe, recovers no pin, inserts nothing into any YAML, and production_verified stays false for all six tasks. The corrected package = package sha d6f5f2bc + these amendments applied. It goes to a FRESH GATE before any posting to hub #3631. -->

# FALSE-16 Routing Package — Coordinator Amendments R1

## R1-A1 — Squad order to specification §11 order (gate register item 1)

The specification §11 order is VYR-034 → FRG-037 → STR-094 → FUT-033 → P12-03 → P14-10. The package sequenced STR-094 ahead of FRG-037 in both Part 1 and Part 2. Corrected order below. CHAT ASSIGNMENTS ARE UNCHANGED — only the sequence changes (CHAT-3 keeps FRG-037, CHAT-2 keeps STR-094).

Corrected Part 1 item order:
- Item 1: VYR-034 Tombstone Audit (TASK-VYR-034-TOMBSTONE-2026-12) — CHAT-1
- Item 2: FRG-037 (TASK-FRG-037-REPROBE-2026-12) — CHAT-3
- Item 3: STR-094 (TASK-STR-094-REPROBE-2026-12) — CHAT-2
- Item 4: FUT-033 (TASK-FUT-033-REPROBE-2026-12) — CHAT-4
- Item 5: P12-03 (TASK-P12-03-REPROBE-2026-12) — CHAT-5
- Item 6: P14-10 (TASK-P14-10-REPROBE-2026-12) — CHAT-6

Corrected Part 2 squad table, rows 1–6 (rows 7–9, the FALSE-16 phases, are unchanged):

| Order | Chat | Task | Host | Est. Duration | Role |
|---|---|---|---|---|---|
| 1 | CHAT-1 | TASK-VYR-034-TOMBSTONE-2026-12 | VyralX-Server | 2 min | Aggregator & Tombstone Verifier |
| 2 | CHAT-3 | TASK-FRG-037-REPROBE-2026-12 | Oracle Server 1 | 8 min | Re-Probe Verifier (Critical Path) |
| 3 | CHAT-2 | TASK-STR-094-REPROBE-2026-12 | Stratex-Server | 5 min | Re-Probe Verifier |
| 4 | CHAT-4 | TASK-FUT-033-REPROBE-2026-12 | IntelX-Server | 3 min | Re-Probe Verifier |
| 5 | CHAT-5 | TASK-P12-03-REPROBE-2026-12 | FRIDAY / Voice host | 2 min | Re-Probe Verifier |
| 6 | CHAT-6 | TASK-P14-10-REPROBE-2026-12 | P14-10 host | 1 min | Re-Probe Verifier |

The two Combined Operation Hub Claim Lines are order-neutral and are NOT changed. Part 1 claim lines are NOT changed (chat assignments stand); only the item numbers move with the order above.

## R1-A2 — Deployed Commit and CI Run lines: record pins, never live HEAD (gate register item 2)

Every "Deployed Commit: <git rev-parse HEAD on X>" line in Items 1–6 is replaced by a merged_commit_sha pin quoted verbatim, in full, from that task's own original verification record, per pin-recovery spec §4.1/§5–§10. TO_BE_PINNED until recovered. NEVER a live git rev-parse HEAD, never a current deployment commit, never a value borrowed from another task. Every "CI Run" line is replaced the same way: the ci_run_url quoted verbatim, in full, from the same record; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only.

Exact replacement lines, per item (lines 3–5 of each completion block, and the NEXT line, are unchanged):

Item 1 — VYR-034 (spec §6; record: supervised-cycle watch, hub post 7075907547):
```
1. Deployed Commit: <merged_commit_sha — quoted verbatim, in full, from TASK-VYR-034's original verification record (supervised-cycle watch, hub post 7075907547), per spec §6; TO_BE_PINNED until recovered; NEVER a live git rev-parse HEAD>
2. CI Run: <ci_run_url — quoted verbatim, in full, from the same original verification record, per spec §6; TO_BE_PINNED until recovered; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only>
```

Item 2 — FRG-037 (spec §7; record: production-verified 2026-11-28):
```
1. Deployed Commit: <merged_commit_sha — quoted verbatim, in full, from TASK-FRG-037's original verification record (production-verified 2026-11-28), per spec §7; TO_BE_PINNED until recovered; NEVER a live git rev-parse HEAD>
2. CI Run: <ci_run_url — quoted verbatim, in full, from the same original verification record, per spec §7; TO_BE_PINNED until recovered; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only>
```

Item 3 — STR-094 (spec §5):
```
1. Deployed Commit: <merged_commit_sha — quoted verbatim, in full, from TASK-STR-094's original verification record, per spec §5; TO_BE_PINNED until recovered; NEVER a live git rev-parse HEAD>
2. CI Run: <ci_run_url — quoted verbatim, in full, from the same original verification record, per spec §5; TO_BE_PINNED until recovered; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only>
```

Item 4 — FUT-033 (spec §8; see also R1-A3 below):
```
1. Deployed Commit: <merged_commit_sha — quoted verbatim, in full, from TASK-FUT-033's original verification record ONLY, per spec §8; TO_BE_PINNED until recovered; IntelX-Server has NO git repo — no git fallback of any kind>
2. CI Run: <ci_run_url — quoted verbatim, in full, from the same original verification record, per spec §8; TO_BE_PINNED until recovered; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only>
```

Item 5 — P12-03 (spec §9):
```
1. Deployed Commit: <merged_commit_sha — quoted verbatim, in full, from TASK-P12-03's own original verification record, per spec §9; TO_BE_PINNED until recovered; NEVER a live git rev-parse HEAD; do not borrow from any other task's record>
2. CI Run: <ci_run_url — quoted verbatim, in full, from the same original verification record, per spec §9; TO_BE_PINNED until recovered; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only>
```

Item 6 — P14-10 (spec §10):
```
1. Deployed Commit: <merged_commit_sha — quoted verbatim, in full, from TASK-P14-10's own original verification record, per spec §10; TO_BE_PINNED until recovered; NEVER a live git rev-parse HEAD; do not borrow from any other task's record, including P12-03>
2. CI Run: <ci_run_url — quoted verbatim, in full, from the same original verification record, per spec §10; TO_BE_PINNED until recovered; POST_HOC_CI per Part 3 only where the recorded run is missing/expired — Piece #2 only>
```

## R1-A3 — FUT-033 commit from the record only, no git route (gate register item 3)

Item 4 line 1 is the R1-A2 replacement above, with the record-only rule stated in full (spec §8.3): merged_commit_sha may be taken from the record only. IntelX-Server has NO git repo, so there is no git log, HEAD, branch, remote, or repository lookup to consult, cross-check, or fall back to. Do not derive, expand, or verify the SHA from any git source. If the record states the SHA in abbreviated form, quote it exactly as stated and flag it as ABBREVIATED AS RECORDED; do not expand it by guessing. A missing SHA ends in FAIL-NO-COMMIT with no fallback (spec §8.4).

## R1-A4 — Short duplicate Part 1 section DELETED in full (gate register item 4)

The package carries Part 1 twice: a short version (Combined Operation Hub Claim Line + VYR-034 claim + VYR-034 completion line) followed by the full version. The short version's VYR-034 completion line ends `Deployed SHA:  | CI# ` — both fields blank. The whole short duplicate section is DELETED. The full Part 1 Item 1 block (as amended by R1-A2) governs VYR-034's completion format.

NO CI# VALUE IS SUPPLIED ANYWHERE IN THIS AMENDMENT, because none exists on file to supply:
- Pin-recovery spec §6.4/§10.2: VYR-034's merged_commit_sha and ci_run_url are TO_BE_PINNED from the original verification record (supervised-cycle watch, hub post 7075907547); the values are not stated in the specification.
- Re-probe specs §4.9: "The merged_commit_sha and ci_run_url values are likewise to be taken from that original verification record, and are not stated in this specification."
- VYR-034 pin-recovery evidence template (reviews/vyr034-pin-recovery-evidence-template-2026-12-05.md, sha 021bed26): NO pin values filled in — template only.
- Do not fill the field from any other source: not from a live service, not from a current repository state, not from another task.

## UNCHANGED BY THIS AMENDMENT

- Part 3 (Evidence Contract) and Part 4 (Count Rule & State Transitions): APPROVE in the gate — verbatim, untouched.
- Item 7 (FALSE-16 Demotion Audit) line 1, "Audit / Board Commit: <git rev-parse HEAD of YAML board update…>": NOT flagged by the gate. That line is the commit of the board update the audit itself produces, not a deployed-commit pin for a re-probe. Left as written.
- Both Combined Operation Hub Claim Lines, the eligibility rule, the pre-flight checklist (16-ID pinning + halt rule), and the combined ~50-minute window: unchanged.
- Completion-block lines 3–5 and the NEXT line of every item: unchanged by this amendment. NOTE (not an amendment): STR-094's probe itself runs under its separately gated amended route (APPROVE, reviews/str094-route-gate-verdict-2026-12-05.md, sha 038faa43); the routing package's STR-094 line 4 is a claim-format line, not the probe procedure.

## RE-GATE PATH (owed next)

1. Apply R1-A1…R1-A4 to the package (sha d6f5f2bc) to produce the corrected routing package. No other edits.
2. Fresh gate of the corrected package against the pin-recovery specification (sha cdac8381) before ANY posting to hub #3631. The gate's REVISE stands until a fresh verdict returns APPROVE.
3. Pin recovery itself then proceeds per spec §11 order (VYR-034 first). Pins stay TO_BE_PINNED until recovered verbatim from each task's own original verification record.
4. No probe runs under this file. production_verified stays false for all six tasks. No YAML insertion follows from this file.
