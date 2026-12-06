# Gemini staleness audit of the verified-6 — 2026-12-04 (conversation 7021a9b6f74da28a)

Fresh re-probes designed for all 6 (full text in the browser report):
- STR-094: re-run reconciliation read-only vs venue API — original 83 closes + last 10–20 closes since the move; pass = discrepancy_count 0, fresh report, non-zero rows. 2–5 min.
- VYR-034: TOMBSTONE audit, not a live probe — confirm retired publish path disabled/removed + hooks absent; reclassify out of the verified pool.
- FUT-033: scoring pipeline on last-7-days matured forecasts + 2–3 Nov golden baselines; pass = valid metrics persisted today + baseline scores reproduce within 1e-6. 1–3 min.
- FRG-037: fresh deterministic Forge build (JSON → SHA-256 + key count tool), run 3 cases incl. malformed JSON handled error. 3–8 min.
- P12-03: replay original regression trigger on live voice endpoint; pass = expected behaviour + zero bug signature in logs. 1–2 min.
- P14-10: replay original acceptance payload; pass = exact status/payload/state. <1 min.

Staleness risk ranking: VYR-034 (critical — retired) > STR-094 (high — host move) > FRG-037 (high) > FUT-033 (med-high) > P12-03 (low-med) > P14-10 (low).

Gemini's governance recommendation: host move or 30 days since last live probe → STALE_UNVERIFIED; retired capability → removed from the verified count immediately; ledger tasks re-probed every 7 days.

COORDINATOR POSITION (2026-12-04): recommendation filed, NOT adopted unilaterally. The headline count stays 6 (VYR-034 always reported with its retired-format caveat) until the re-probes actually run. If the VYR-034 tombstone audit confirms the code path is dead, correct the count to the owner with that proof. The 6 probes go to the team as re-probe tasks (WATCH594 carry).
