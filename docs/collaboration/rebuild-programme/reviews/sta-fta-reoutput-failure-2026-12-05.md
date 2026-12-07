# STA/FTA VERBATIM RE-OUTPUT — FAILURE RECORD, 2026-12-05

## WHAT HAPPENED

The CG5 STA/FTA verbatim re-output job (window 507d9d99, chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8,
fed ~12:20 IST 2026-12-05) FAILED and is closed. The browser task ran 12:21–12:36 IST and returned
blocked / information_not_available.

ChatGPT's exact response in that conversation (its complete reply, 59 seconds of work):

"STA-002 — Trading-Liveness Proof: MISSING.
The complete YAML record is not present in the accessible conversation material. Only a summary-level
reference to the task is available; its full fields, acceptance criteria, dependencies and remaining YAML
cannot be verified verbatim.
Stopping at the first record as instructed. I will not reconstruct or invent any part of it."

No STA or FTA record was re-output. Nothing was reconstructed or invented. Per the assignment's own
stop rule, the lane stopped at STA-002, the first record in filing order.

## INDEPENDENT VERIFICATION BY THE LANE

- ChatGPT global search for "STA-002" returns only this conversation, the matching snippet being the
  MISSING response itself.
- Search for "TASK-STA-002" surfaces no STA-002 YAML (only generic TASK-STANDARD references and a
  VER-TTL records document).
- Search for "DEP-STA-001B" finds its only occurrence in the whole account to be the text of the
  re-output instruction just sent.
- The ChatGPT backend-API JSON route was not usable as a cross-check ("Log in to view this
  conversation" page).

## CORRECTED SOURCE ASSESSMENT (COORDINATOR, FIRST-HAND, 2026-12-05 ~12:36 IST)

The filing-condition checklist (`reviews/sta-fta-filing-condition-checklist-2026-12-05.md`, C1) stated
the full STA/FTA YAML record texts "live only in the ChatGPT conversation named in C1"
(6b1268f7-fdc0-83ee-88c9-0348b04ef7b8). That premise is now DISPROVED as a recovery route: the lane
checked that conversation directly and the full text is not retrievable there.

Disk state, verified first-hand this run:
- `reviews/chatgpt-sta-records-2026-12-04.md` (1,561 bytes) and `reviews/chatgpt-fta-records-2026-12-04.md`
  (1,507 bytes) are SUMMARIES only; both state "full text in ChatGPT conversation 6b1268f7...".
- No `task_id: TASK-STA` / `task_id: TASK-FTA` YAML exists anywhere on disk.
- The Dec-4 design/gate files mention STA-002 only 2–3 times each (2–3 KB files: assurance designs,
  amended proof routes, G1 STA gate, STA proof-route audit) — gate/route commentary, not full records.

CONCLUSION: the full YAML text of all 19 STA/FTA records (10 STA incl. 5 DEP, 9 FTA incl. 5 DEP) is
NOT RECOVERABLE from any known source. Filing condition (1) (verbatim re-output) cannot be satisfied
from the believed source.

## WHAT IS OWED NEXT (PROGRAMME DECISION, NOT A LANE RETRY)

Do NOT re-feed the same re-output job to CG5 or any lane — the source is proven absent, and a retry
would return the same MISSING result.

1. STA/FTA records' full text is now SOURCE_NOT_RECOVERABLE. Their filing stays gated.
2. Recovery path to decide: re-author the 19 records from the Dec-4 design sources (assurance designs,
   Gemini/G1 gates, amended proof routes, the Dec-4 summaries, the checklist's C1–C8 conditions) as a
   NEW authoring job, with a fresh independent gate (STA Law 8 re-gate + FTA-003 route-coverage
   confirmation still owed on the re-authored text). Re-authored records are NOT verbatim re-outputs
   and must be gated as new designs — never presented as recovered originals.
3. The checklist's C1 stands corrected by this record: the full texts do not live in 6b1268f7 in
   retrievable form. The checklist itself is not edited; this failure record governs.
4. TASK-STR-126 remains filed and is unaffected by this failure.
