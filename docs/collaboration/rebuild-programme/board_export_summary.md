# Board Export — Summary

- Source: docs/collaboration/WORK_BOARD.yaml @ main `8a5d0c523d300c5747643a7c3bae323587c5e3c3` (fresh partial clone, /dev/shm/rb-clone)
- Board snapshot_at (file header): 2026-12-03T14:41:10+05:30
- **Total records: 1313**
- Lane derivation: task_id prefix for classic series (STR/VYR/FUT/MEM/SEN/INT/FRD/VOI/FRG/INF/COR/CTX/FWD); for the programme series (P22/P15/P19/...) the agent named at the head of the title; IG/IG2 records containing STR count as stratex; everything else (REL, EARN, WF, WEB, UI, ORCH, OPS, CI, LAP, DB, OBS...) is "other".

## Counts by status

| Status | Count |
|---|---|
| MERGED | 889 |
| VERIFIED | 126 |
| DEPLOYED | 74 |
| IN_REVIEW | 70 |
| CLOSED | 49 |
| CLAIMED | 41 |
| IN_PROGRESS | 28 |
| BLOCKED | 21 |
| AVAILABLE | 15 |

## Counts by lane

| Lane | Count |
|---|---|
| stratex | 186 |
| friday_voice | 186 |
| vyralx | 145 |
| inference | 82 |
| memora | 136 |
| futuris | 102 |
| intelx | 75 |
| forge | 72 |
| sentinel | 95 |
| cortex | 50 |
| other | 184 |

## EXEMPT from recreation — the 6 audit-confirmed tasks

These six were CONFIRMED by the Gemini strict audit (2026-12-03: 6 confirmed / 120 weak / 16 false). They stay untouched; every other record is recreated through the ChatGPT-design → Muse-create → Gemini-review loop.

- `TASK-STR-094` — VERIFIED — Stratex: forward-window fill/close ledger state filing run 5 - reconcile daemon ledger vs venue positions/history after STR-092/STR-093
- `TASK-VYR-034` — VERIFIED — VyralX: deploy the merged VYR-032 caption/BGM fix to AWS U2, run ONE supervised cycle (loop stays OFF, uploader stays paused), hold every render unlisted, and report the publish_job_id <-> render-file mapping on the hub for the coordinator's personal end-to-end watch.
- `TASK-FUT-033` — VERIFIED — Futuris: forecast accuracy scoring run 5 - score the next unscored cohort
- `TASK-FRG-037` — VERIFIED — Forge: ship the tool the highest-priority stuck task is blocked on, or the next self-upgrade slice with live proof (follow-up FRG-036)
- `TASK-P12-03` — VERIFIED — Forge task-execute endpoint - live leg: one real task end-to-end through POST /v1/task/execute
- `TASK-P14-10` — VERIFIED — Cortex escalation behaviour run 5 - last 48h fires vs messages sent

## Files

- `board_export_all.json` — every record: task_id, title, status, owner, lane, evidence_summary (last evidence entry, truncated), exempt flag.
- `board_export_stratex.md` — 186 records.
- `board_export_friday_voice.md` — 186 records.
- `board_export_vyralx.md` — 145 records.
- `board_export_inference.md` — 82 records.
- `board_export_memora.md` — 136 records.
- `board_export_futuris.md` — 102 records.
- `board_export_intelx.md` — 75 records.
- `board_export_forge.md` — 72 records.
- `board_export_sentinel.md` — 95 records.
- `board_export_cortex.md` — 50 records.
- `board_export_other.md` — 184 records.
