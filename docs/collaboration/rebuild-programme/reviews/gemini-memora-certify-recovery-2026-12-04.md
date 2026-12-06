# Gemini 4 — Memora/certify recovery review, 2026-12-04 (coordinator note, NOT verbatim)
Full text: Gemini conversation e2bf1ef8209d0b16 (window ce16d21b), delivered 2026-12-04 ~12:53 IST. Governing rule from the review: a provenance/evidence line is RECOVERABLE iff it is observable in code, git, CI, or the live service today, or re-measurable today with a new timestamp — otherwise reconstructing it would be fabrication.
Verdicts:
- Memora 5-key schema: RECOVER from code/DB (~15 min) — unblocks all 7 Memora designs.
- S1:8002 probe (Memora live state): RECOVER (~10 min).
- Forge :8006 endpoint + test paths: RECOVER from repo/OpenAPI (~15 min).
- Pinned Gitleaks command (SEC-002): RECOVER from CI YAML/Makefile; fallback RECONSTRUCT-WITH-LABEL as a new baseline.
- MEM-008-R1: RECONSTRUCT-WITH-LABEL — split core store vs caller integration (it was misclassified as BLOCKED).
- Wrong-target-service record (IG-WEB-03 class): RECOVER via git blame; CLOSE if provenance is lost.
- 3 certify claims existing only in a truncated filing: CLOSE as UNRECOVERABLE_TRUNCATED_SOURCE.
- 4 more truncated claims: RECOVER, strictly timeboxed (45 min), else CLOSE.
- 11 missing original_evidence_summaries: CLOSE unless raw logs survive.
- Sentinel baselines: RECONSTRUCT-WITH-LABEL (NEW_BASELINE_POST_MOVE) or RECOVER from the metrics store.
These verdicts feed the certify + Set 5 recovery execution (bridge retrieval pass) and the REVISE-application completion for the certify group.
