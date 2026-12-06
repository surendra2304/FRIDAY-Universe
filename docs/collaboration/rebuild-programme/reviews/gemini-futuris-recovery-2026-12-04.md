# Gemini Futuris-standalones recovery review — 2026-12-04 (conversation e2bf1ef8209d0b16)

## Per-task classification
- TASK-DB-006-R1: ALL gaps RECOVER via one live IntelX-Server probe — hostname -f; ss -tulpn for :8004/:8005 + service binding; du -sh on Futuris data paths; stat + df -h on /var/backups/friday-universe/.
- TASK-P17-02-R1: 389-ID P14-06 manifest = RECOVER (CI artifacts / git history / archive), fallback CLOSE the parity requirement — never reconstruct IDs. TASK-FUT-006 dependency = status check (BLOCKED_DEPENDENCY, not BLOCKED_SOURCE, if unmerged). rule:synthetic_single_series:v1.0 = HUMAN RULING (see below).
- TASK-REL-172-R1: merge SHA = RECOVER from git log / PR history (no commit → CLOSE the merged claim). CI link = RECOVER by SHA; if purged, fresh CI run on that SHA labelled POST_HOC_CI_VERIFICATION. Host/port facts shared with DB-006 probe.

## Single retrieval pass (~25–30 min, ordered)
1. IntelX-Server batched bridge probe (~5 min) — unblocks DB-006 fully + REL-172 host leg.
2. Git/PR sweep (~5–10 min) — REL-172 SHA, FUT-006 merge status, any committed P14-06 manifest.
3. CI/artifact lookup (~10 min) — REL-172 CI link (or post-hoc run); P14-06 manifest search; absent = UNRECOVERABLE, stop.
4. Owner ruling dispatch (~2 min).

## Owner ruling (HELD by coordinator — do not dispatch yet)
Question: "Do you approve rule:synthetic_single_series:v1.0 as a valid certification scoring input for TASK-P17-02-R1 in place of the historical P14-06 real-data manifest?" YES → RECONSTRUCT-WITH-LABEL (SYNTHETIC_INPUT_CERTIFIED_V1) once FUT-006 lands. NO → synthetic path killed; P17-02-R1 lives or dies on manifest recovery.
COORDINATOR NOTE 2026-12-04: the owner is barely available until 17 Dec and this ruling changes what counts as proof — hold it until the retrieval pass (steps 1–3) shows whether the real manifest survives; if it does, the question is moot.
