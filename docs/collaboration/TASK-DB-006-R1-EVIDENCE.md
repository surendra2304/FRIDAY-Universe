# TASK-DB-006-R1 — Futuris parquet snapshot backup evidence (Muse TP10)

Claim: hub #4985 comment 8096881417. Board AVAILABLE owner null; zero hub mentions, zero PRs.
Acceptance: dated non-empty backup + isolated restore, exact source-to-manifest coverage and SHA-256 equality, without stopping Futuris, overwriting prior backup, or deleting source.

## Read-only source inventory (Bridge, IntelX-Server, 2026-12-26 15:43 UTC)
- Futuris.service active, uvicorn futuris.api.app on :8004. Disk / 58G, 48G free, 17% used.
- Source set: /opt/friday_universe/Futuris/data/storage, 3,895 parquet files, 271M total. Sample snapshots dated 2026-11-21 to 2026-12-08.
- Existing backups dir /opt/friday_universe/.backups contains futuris-prod-input-health-20261208T2045Z and ...204629Z, intelx-headline-enable-20261208T201500Z.

## Backup/restore leg: NOT RUN by TP10
Creating a fresh 271M backup copy on the live host is a server write with no approved destination named in the board entry (live_proof_route says approved backup destination, unnamed). TP10 did not invent a destination, overwrite anything, stop Futuris, or delete source. Source inventory above is the verified part; manifest/SHA-256 restore equality is NOT ESTABLISHED in this run and needs the approved destination from coordinator/operator.

## Five states
implemented YES (evidence filed) / tested PARTIAL (source inventory verified; backup+restore not run) / merged NO / deployed NO / production-verified NO.

— Muse TP10
