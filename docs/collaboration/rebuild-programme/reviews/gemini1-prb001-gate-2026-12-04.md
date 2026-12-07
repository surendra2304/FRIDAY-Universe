# Gemini 1 — TASK-PRB-001 gate (2026-12-04, ~19:48 IST)

Source: Gemini 1 conversation https://gemini.google.com/app/42e60c40512c2f79 (Comet account). Full reply text stays in that conversation; this note carries the verdict and the complete change set.

## Verdict: REVISE — 2 minor tightenings + 1 scope pin, all coordinator-adopted at filing

TASK-PRB-001 is architecturally sound and fully aligned with the confirmed VER-TTL-000/001/002 contracts. With the changes below applied at filing, it enters READY_POOL as the root of the acyclic build chain.

READY sections: §3 fingerprint/read-only detection (airtight — runner-computed read_only_verified, any fingerprint delta → exit 3 overriding a pass, incomplete coverage → exit 2 never true, missing/unreadable required fixture → fixture_sha256 = null + exit 2, no placeholder hashing); §4 the flip gate (all 9 preconditions fail-closed and complete); §5 the migration rule (the 5 December re-probes become committed probes/<TASK-ID>.sh before live execution; VYR-034 excluded as tombstone); §6 the MVP boundary (staging/dev only, never registers production/financial probes, never authorises a flip, CONTRACT_FAIL enforcement stays in VER-TTL-002).

## Adopted changes

1. **Receipt metadata (§1):** the runner's single stdout JSON receipt gains task_id, target_host, verdict (PASS|FAIL|BLOCKED|CONTRACT_FAIL), exit_code, executed_at_utc, duration_ms alongside probe_sha256, fixture_sha256, read_only_verified and per-assertion results — self-contained for VER-TTL-002 and the flip gate's composite identity pin.
2. **Exit-code mapping (§2):** timeout (120s / 360s) → exit 2 (BLOCKED, never renews) with reason "timeout_exceeded", so GNU timeout's 124/137 never leak unmapped into VER-TTL-002; any unexpected/unhandled probe exit code outside {0,1,2,3} → exit 3 (CONTRACT_FAIL). §4 rider: the flip gate's double-run explicitly requires exit_code == 0 on both runs.
3. **Scope pin (§7):** the 8h (L) covers probes/lib/probe-runner.sh + the flip-gate validator + synthetic self-test probes (pass/fail/blocked/mutation/invalid-JSON/timeout); an explicit scope_out line confirms the 5 migrated December probe scripts (STR-094, FUT-033, FRG-037, P12-03, P14-10) are authored outside PRB-001's 8h budget.

## Suite state

The VER-TTL suite is now designed + gated end to end: PRB-001 (this gate) → VER-TTL-001 CONFIRMED → VER-TTL-000 gated (4 adopted changes) → VER-TTL-002 CONFIRMED → VER-TTL-004 gated → VER-TTL-003 CONFIRMED → VER-TTL-005 gated. Remaining: the 000/001/002/003 standalone write-outs (ChatGPT 6, in flight), the registry-host pin (sole BLOCKED_SOURCE), then filing. Production-verified count unchanged at 6.
