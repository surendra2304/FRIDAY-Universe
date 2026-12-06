# Gemini 1 — PRB-001 application confirmation + VER-TTL suite consistency (2026-12-04, ~19:50 IST)

Source: Gemini 1 conversation https://gemini.google.com/app/42e60c40512c2f79 (Comet account). Full reply text stays in that conversation; this note carries the verdicts and the one filing note.

## Part 1 — PRB-001 application: CONFIRMED READY_POOL-clean

All three applied edits match verbatim: (1) self-contained stdout JSON receipt (task_id, target_host, verdict, exit_code, executed_at_utc, duration_ms added); (2) deterministic exit-code mapping (timeout → exit 2 BLOCKED, reason "timeout_exceeded"; unhandled exits outside {0,1,2,3} → exit 3 CONTRACT_FAIL; flip-gate double-run asserts exit_code == 0 on both runs); (3) scope_out excluding the 5 migrated December probe scripts from the 8h. **TASK-PRB-001 can enter READY_POOL immediately.**

## Part 2 — Suite consistency: CONSISTENT, zero contradictions

Checked across the VER-TTL-000 gate, the 001/002/003 confirmation gate, the 004/005 gate, the PRB-001 gate, and the schema settlement:

- **Status vocabulary** — VERIFIED_CURRENT / STALE_UNVERIFIED (bootstrap-rejected with structured reason, and TTL-lapsed at read time) / REGRESSION_OPEN (exit 1) / BLOCKED (exit 2, never renews) / CONTRACT_FAIL (exit 3, overrides pass, read_only_verified=false, immediate count drop) / VYR-034 tombstone (non-active). No overlapping or orphan states.
- **Writer locks** — fixture_hash writable by VER-TTL-000 / VER-TTL-002 only, immutable outside a signed probe_hash bump; STR-094 pinned to probes/fixtures/STR-094/baseline_83_ids.txt, never null. read_only_verified initialized by VER-TTL-000 (false; null on the tombstone); VER-TTL-002 sole writer of true; VER-TTL-001's CLI enforces the ACL.
- **TTL classes + count rule** — STR-094 LEDGER_FINANCIAL 7d; FRG-037/FUT-033/P12-03/P14-10 STANDARD_PRODUCTION 30d; VYR-034 excluded. Count stays 0 after the bootstrap until VER-TTL-002's first live sweep; zero-grace lapse at next_due.
- **Idempotency** — VER-TTL-000 runs once; VER-TTL-004 keys on (entry, probe_hash), reopens with the new receipt appended, never duplicates; flip gate requires a clean double-run. **Minor non-blocking note (adopted at filing): VER-TTL-004's record must state the same (entry, probe_hash) reopen key applies when a CONTRACT_FAIL demotion triggers issue creation.**
- **Build order** — strictly acyclic: PRB-001 (8h) → VER-TTL-001 (8h) → VER-TTL-000 (2.5h) → VER-TTL-002 (8h) → VER-TTL-004 (5h) → VER-TTL-003 (7h) → VER-TTL-005 (4h); every task ≤ 8h; one shared runner.

## Suite filing status

Ready to file once (a) the production registry target_host / service identity is pinned (sole BLOCKED_SOURCE) and (b) the VER-TTL-000/001/002/003 standalone texts land (ChatGPT 6, in flight). Production-verified count unchanged at 6.
