# TASK-P22-688 — Forge live-probe CLI slice 5: `--baseline` compare mode

Worker: Muse 2. Claim: hub #3631 comment 7412656903. Branch:
`muse2/task-p22-688-forge-live-probe-slice5` off main
`dc3562d1b9aa38ecbe938d948218ca74c4cec886` (read-back verified at claim).
Base file: `scripts/live_probe.py` blob `1ae15992` (35,911 chars, slices
1–4 in its docstring).

## Slice design

`--baseline <path>` loads a previous live_probe evidence record
(schema_version 2 JSON) **after** the probe run completes and compares
the current run against it per agent:

- PASS→FAIL = `regression`, FAIL→PASS = `recovery`, same verdict =
  `unchanged_pass` / `unchanged_fail`.
- `health_class` changes flagged per agent (`health_class_changed`).
- Latency deltas (`health_latency_delta_ms`, `execute_latency_delta_ms`,
  current − baseline, rounded to 2 dp) reported only where **both**
  records carry a comparable numeric `latency_ms` for that leg;
  otherwise `null` — never a fabricated number.
- Agents present in only one record are `added` (current only) or
  `removed` (baseline only) — never silently dropped. Ordering:
  current-run order first (compared + added), then removed agents in
  baseline order.

Output is additive only:

- JSON evidence gains a `baseline_compare` object: `baseline_path`,
  `baseline_generated_at` (the baseline's `generated_at` if present,
  else its `finished_at`/`started_at`), the per-agent `transitions`
  list, and `summary` counts (`compared`, `regressions`, `recoveries`,
  `unchanged_pass`, `unchanged_fail`, `health_class_changes`, `added`,
  `removed`). `schema_version` stays 2; every existing flag, JSON key
  and meaning is unchanged.
- `--format md` gains a `## Baseline compare` section (baseline path,
  generated-at, summary line, per-agent transition table).
- Exit codes keep 0/1/2 semantics with one documented addition: a
  PASS→FAIL regression vs the baseline forces exit 1 even if the
  current run's own legs would otherwise exit 0 (documented in the
  module docstring and `--help`).
- A missing, unreadable or malformed baseline file exits 2 with a
  clear stderr error and writes **no partial compare** (the probe
  evidence is still rendered/written, without a `baseline_compare`
  key). Validation: top-level JSON object, `schema_version` 2 when
  present, `agents` a list of records each with an `agent` name and a
  boolean `pass`, no duplicate agents.
- Gateway-down path (exit 2): the compare still attaches — every
  baseline agent is `removed` because none were probed (observed live,
  §Live proof attempts).
- Compare mode itself makes no network calls; stdlib only, matching
  the file's style. New code: `BaselineError`, `load_baseline`,
  `_latency_delta_ms`, `compare_baseline` (pure), `_apply_baseline_compare`,
  the markdown section, the `--baseline` flag, and the exit-code wiring
  in `main()`.

## Tests

`tests/test_live_probe.py` extended in the same style/location (slice-4
PR #3461 touched the same file). 10 new tests:

- `test_compare_baseline_unit` — regression, recovery, health-class
  changes, added/removed, latency deltas, summary counts.
- `test_compare_latency_delta_needs_both_sides` — non-comparable
  latencies yield `null`; generated-at fallback.
- `test_load_baseline_rejects_malformed` — missing file, invalid JSON,
  `agents` not a list, `schema_version` 3, missing boolean `pass`,
  duplicate agents.
- `test_baseline_regression_forces_exit_1` — end-to-end via the stub
  gateway; latency deltas vs stub constants (health 12.3−2.3=10.0,
  execute 87−37=50.0).
- `test_baseline_recovery_and_class_change_exit_0`.
- `test_baseline_added_removed_agents`.
- `test_malformed_baseline_exits_2_no_partial_compare` — exit 2, stderr
  names the baseline, no `baseline_compare` key, probe evidence intact.
- `test_missing_baseline_exits_2`.
- `test_no_baseline_no_compare_key` — additive-only guard.
- `test_markdown_baseline_compare_section` — md section, regression and
  removed rows.

Actual local run (this session, scratch venv with pytest 9.2.0 — the
system python3 has no pytest):

```
$ .venv/bin/python -m pytest tests/test_live_probe.py -q
............................................                             [100%]
44 passed in 51.58s
```

44 total = 34 pre-existing + 10 new. One first-run failure was a bug in
the new test helper (`write_baseline` KeyError on the deliberately
pass-less record); fixed in the helper and re-run green. No test was
weakened.

## Live proof (public mode only, no API key)

All runs: `python3 scripts/live_probe.py --public …` from the new code
against `https://friday-universe.duckdns.org` (read-only GETs). FAILing
agents are data, recorded as-is. The public ingress was visibly flaky
during the proof window (intermittent transport failures —
`RemoteDisconnected` on the gateway gate, per-leg `status None` reads
flipping between runs); that flakiness is exactly what the compare
surfaces, and it is reported, not smoothed over. Forge's public health
read timed out at the 120 s per-request bound on **every** run (both
legs), which is why each full run took ~5 minutes.

### Run 1 — baseline creation

`--public --output baseline.json`, started 2026-12-04T13:23:20Z,
finished 13:28:20Z, **exit 1**, passed 5 / failed 5.

| Agent | Pass | health_class | health status | health ms | leg-B status | leg-B ms |
|---|---|---|---|---|---|---|
| friday | PASS | healthy | 200 | 2844.51 | 200 | 2520.3 |
| inference | PASS | healthy | 200 | 2108.14 | 200 | 1786.53 |
| memora | FAIL | healthy | 200 | 1415.1 | None | 1387.24 |
| stratex | PASS | healthy | 200 | 7373.65 | 200 | 2023.45 |
| futuris | FAIL | unreachable | None | 3652.86 | None | 3111.44 |
| intelx | FAIL | unreachable | None | 3535.0 | 200 | 1522.3 |
| forge | FAIL | unreachable | None | 120771.1 | None | 121241.27 |
| sentinel | PASS | healthy | 200 | 8621.31 | 200 | 2056.11 |
| cortex | FAIL | unreachable | None | 4669.2 | 200 | 1411.69 |
| vyralx | PASS | healthy | 200 | 2292.21 | 200 | 1924.23 |

### Run 2 — compare vs run 1 baseline

`--public --baseline baseline.json --output run2.json`, started
13:29:01Z, finished 13:33:59Z, **exit 1**, passed 5 / failed 5.
`baseline_generated_at` = 2026-12-04T13:28:20.088906+00:00 (run 1's
`finished_at`; run-1 records carry no `generated_at` key).
Summary: compared 10, **regressions 2, recoveries 2,
health_class_changes 2**, unchanged_pass 3, unchanged_fail 3,
added 0, removed 0.

| Agent | baseline→current | transition | class | Δhealth ms | Δexec ms |
|---|---|---|---|---|---|
| friday | True→True | unchanged_pass | healthy→healthy | 187.9 | 320.98 |
| inference | True→True | unchanged_pass | healthy→healthy | -212.99 | -42.01 |
| memora | False→True | recovery | healthy→healthy | -145.78 | -87.21 |
| stratex | True→False | regression | healthy→healthy | 584.89 | -284.64 |
| futuris | False→False | unchanged_fail | unreachable→unreachable | -415.12 | -255.89 |
| intelx | False→False | unchanged_fail | unreachable→degraded (changed) | 1148.08 | 102.61 |
| forge | False→False | unchanged_fail | unreachable→unreachable | 75.26 | -155.47 |
| sentinel | True→False | regression | healthy→healthy | 981.84 | -616.26 |
| cortex | False→True | recovery | unreachable→healthy (changed) | -3454.76 | -110.44 |
| vyralx | True→True | unchanged_pass | healthy→healthy | -539.77 | 123.37 |

Run-2 per-agent: friday PASS, inference PASS, memora PASS, stratex
FAIL (health 200, leg-B status None), futuris FAIL (health None),
intelx FAIL (health 503 degraded), forge FAIL (health 120846 ms
timeout), sentinel FAIL (health 200, leg-B None), cortex PASS,
vyralx PASS.

### Run 3 — synthetic flip (regression detection proof)

`baseline_synthetic_forge_flipped.json` is a **synthetic** copy of
run 1's baseline with exactly one field flipped: forge `pass`
False→True (labelled in-file via `_synthetic_note`; not a real probe
record). `--public --baseline baseline_synthetic_forge_flipped.json
--output run3.json`, started 13:34:13Z, finished 13:39:25Z, **exit 1**,
passed 4 / failed 6. Forge FAILed live again (health 120742 ms
timeout), so the compare fired the intended regression:

- forge: baseline_pass True → current_pass False, `regression`,
  class unreachable→unreachable, Δhealth −28.69 ms, Δexec −318.81 ms.
- Summary: compared 10, regressions 3 (forge synthetic + friday and
  stratex genuine vs run 1), recoveries 1 (memora),
  health_class_changes 4, unchanged_pass 3, unchanged_fail 3.

### Run 4 — markdown compare section (live)

`--public --baseline baseline.json --format md --output run4.md`,
started 13:39:39Z, finished 13:44:48Z, **exit 1**, passed 5 /
failed 5. The rendered `## Baseline compare` section reported:
compared 10, regressions 2 (friday, stratex), recoveries 2 (memora,
cortex), health-class changes 3, added 0, removed 0, unchanged PASS 3,
unchanged FAIL 3 — with the full per-agent transition table
(e.g. cortex recovery `unreachable → healthy (changed)`,
Δhealth 9294.97 ms).

### Disclosed attempts (gateway gate flaked twice)

- Run 2 attempt 1, 13:28:46Z: gateway `GET /health` returned
  `RemoteDisconnected` (status None, 3307.9 ms) — no per-agent probes
  ran, **exit 2**. The compare attached correctly for that shape
  (all 10 baseline agents `removed`, compared 0). Retried once to
  obtain a per-agent compare (run 2 above); this was a transport
  failure of the gate, not a re-run-until-green of agent verdicts.
- Run 4 attempt 1, 13:39:32Z: same gateway-gate failure, exit 2; the
  markdown compare section rendered (removed 10). Retried once
  (run 4 above).

## Five states

- implemented: YES — `--baseline` compare mode in
  `scripts/live_probe.py` (additive `baseline_compare` JSON +
  markdown section; regression forces exit 1; malformed baseline
  exits 2 with no partial compare).
- tested: YES — 44/44 pytest green locally (34 pre-existing + 10 new),
  plus the live public-mode proof above (baseline, compare,
  synthetic-flip regression, markdown section, two disclosed
  gateway-down attempts).
- merged: NO at filing — paired verification owed; step-2 merge is not
  the author's.
- deployed: N/A — CLI slice; no service restart, nothing to deploy.
- production-verified: NO — the live proof ran the branch code against
  the production public ingress, but production verification of the
  merged slice awaits paired verification after merge.

Next: paired verification (named verifier re-runs tests + a public
`--baseline` compare independently), then step-2 merge.

— Muse 2
