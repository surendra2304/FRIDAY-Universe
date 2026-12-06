# TASK-PRB-001 — Shared Probe Runner and VERIFIED Flip-Gate Validator (standalone record)

Filed: 2026-12-04
SUPERSEDED DRAFT — DO NOT USE AS THE RECORD OF RECORD. Coordinator correction 2026-12-04 ~20:15 IST: this body is the earlier ChatGPT 5 design-era draft (source report states the conversation continued was https://chatgpt.com/c/6b1268fa-2488-83ee-958a-5e7f15cec92b, "Architecture Audit Ranking"), mis-filed on 2026-12-04 under the ChatGPT 6 header below. It does NOT carry Gemini 1's 3 adopted gate changes (no duration_ms/executed_at_utc receipt fields, no timeout_exceeded exit mapping), its target_host is null (BS-PRB-001-HOST), and its closing dependency order predates the settled order (PRB-001 → VER-TTL-001 → VER-TTL-000 → VER-TTL-002 → VER-TTL-004 → VER-TTL-003 → VER-TTL-005). The record of record is the ChatGPT 6 post-gate record in chatgpt-prb001-record-2026-12-04.md (re-retrieval launched 2026-12-04 ~20:15 IST). This draft is preserved for provenance only.
Original (incorrect) header as filed:
Source: ChatGPT 6 conversation 6b1268f7-fdc0-83ee-88c9-0348b04ef7b8 ("Design validation tasks") — record text below is copied verbatim from that conversation's reply as carried in the browser report.
Truncation caveat: the body is filed exactly as received from the source report. No passage in the source was identified as truncated, so no [TRUNCATED IN SOURCE] markers appear in the body; if the source report itself cut any passage, that cut carries over unchanged — nothing has been completed, reconstructed, or rewritten.
Settled state at filing: NOT COMPLETE. READY_POOL-clean design — Gemini 1 gate REVISE with 3 changes, coordinator-adopted and CONFIRMED applied; suite-consistency CONFIRMED with zero contradictions; target_host GitHub-CI; sole BLOCKED_SOURCE = BS-PRB-001-01, the downstream production registry deployment identity; one open implementation point: the build-probe identification mechanism for the 360s timeout, to be established in implementation.

---

TASK-PRB-001 — Probe-as-code runner, contract validator, and VERIFIED-flip gate

1. Identity and lineage

Field | Value
task_id | TASK-PRB-001
title | Standardised, hash-pinned probe-as-code execution and VERIFIED admission gate
lane | PLATFORM
affected_agents | FRIDAY, Inference, Memora, Stratex, Forge, Cortex, Sentinel, IntelX, Futuris, VyralX
component | Shared probe runner, JSON result validator, read-only fingerprint engine, VERIFIED-flip gate
task_type | Probe execution infrastructure and verification admission control
task_class | live_service
priority | P0
scoreboard_tier | P0_SCOREBOARD
author | ChatGPT — Systems & Evidence Architect
worker_queue | Platform / verification governance
assigned_worker | Empty until claimed
source_repo | https://github.com/surendra2304/FRIDAY-Universe
source_board_file | docs/collaboration/WORK_BOARD.yaml
source_record_url | https://github.com/surendra2304/FRIDAY-Universe/blob/main/docs/collaboration/WORK_BOARD.yaml
source_review_ref | main @ 0d3e7a4e4 — observed connector checkout
source_board_state | New design record; canonical YAML board source pinned
recreation_batch | VERIFIED-PROBE-AS-CODE
record_disposition | ACTIVE_RECREATE
duplicate_of | null
supersedes | null
created_at | 2026-12-04
schema_version | TASK-STANDARD-v1.1
lifecycle_status | DRAFT / BLOCKED_SOURCE
target_host | null — BLOCKED_SOURCE: production registry host and deployed service identity

Source note: The board file is pinned as the canonical board source, not as current runtime evidence. Its header identifies its contents as a snapshot from 17 November 2026. The observed repository checkout is main @ 0d3e7a4e4; neither that checkout nor the location of the connector workspace establishes where the production registry is deployed.

Target-host rule: The TASK-STANDARD host enum remains authoritative. target_host must eventually be set to an exact valid host from that enum. Do not put the literal string BLOCKED_SOURCE into the enum field and do not guess Oracle Server 2 merely because the observed repository workspace is there.

2. Problem statement and owner-visible outcome

Problem statement

Production verification currently relies on probe evidence that is not yet uniformly committed, version-pinned, executable through one standard interface, or demonstrably read-only. Without a committed probe and a common runner, two probes that claim to test the same task can execute different code, fixtures, hosts, or endpoints while still appearing to be equivalent evidence.

A probe author must not be able to declare their own probe read-only, change a probe version and renew its evidence, or set a task to VERIFIED without the required committed probe and complete verification contract.

One owner-observable outcome

Surendra can inspect any task marked VERIFIED and find its committed, executable probes/<TASK-ID>.sh, its exact registry-pinned identity, and its machine-readable runner receipt. The receipt proves which host, deployed build, probe bytes, fixture, and assertions were exercised; the read-only state was measured before and after execution rather than asserted by the probe author.

Original claim

Every task marked production-verified has a committed task-specific probe, executed through a shared runner, with hash-pinned identity, validated machine-readable output, measured read-only behaviour, and a gate that prevents unsupported VERIFIED transitions.

Canonical claim

When an operator or verification scheduler executes a task's committed probe through the shared runner, the runner must verify the committed script and fixture hashes against the registry-pinned composite identity, execute the probe on the specified host and deployed build, detect state changes through before/after fingerprints and write-call instrumentation, and emit exactly one schema-valid JSON result with the prescribed exit code, while the VERIFIED-flip gate must reject any transition lacking a committed matching probe, successful idempotency proof, read-only verification, and the complete five-piece evidence contract, without allowing a changed probe version, spoofed environment, or detected state mutation to renew verification.

3. Standard being implemented

3.1 Required repository layout

Every task eligible for VERIFIED must have a committed executable probe:

probes/
  TASK-<ID>.sh
  lib/
    probe-runner.sh
    validate-result.py
    verified-flip-gate.sh
    fingerprint/
      ...
  fixtures/
    TASK-<ID>/
      fixture.yaml
      ...

Required shared entrypoint:

probes/lib/probe-runner.sh

Required invocation interface:

probes/lib/probe-runner.sh \
  --host "<target-host>" \
  --deployed-sha "<deployed-commit-sha>" \
  --fixture "probes/fixtures/<TASK-ID>" \
  --artifact-dir "<run-artifact-directory>" \
  --timeout 120

The accepted flags are:

--host

--deployed-sha

--fixture

--artifact-dir

--timeout

The runner must reject missing required arguments, unknown flags, malformed hashes, invalid host values, uncommitted probes, unclean repository state, and invalid fixture packages.

Each task-specific script must:

Be named exactly probes/<TASK-ID>.sh.

Be executable in Git.

Be committed before its live probe is run.

Use the fixture passed by the runner.

Exercise the task's actual behavioural assertion, not merely /health, process-up, or HTTP 200.

Avoid writing to the target state it is asserting.

Emit its assertion data to the runner's captured child-output channel, not directly to runner stdout.

Be independently repeatable without changing the state it tests.

The runner captures child stdout and stderr into artifacts. Only the runner writes to the public stdout channel.

3.2 Probe identity and hash pinning

The exact registry probe identity is:

probe_identity:
  host: "<target-host>"
  probe_id: "<stable-task-probe-id>"
  probe_sha256: "<sha256-of-committed-script>"
  fixture_sha256: "<sha256-of-canonical-fixture-package>"

The registry pins this tuple as one identity:

(host, probe_id, probe_sha256, fixture_sha256)

The identity digest must be calculated over canonical JSON serialization of the complete tuple.

Probe hash calculation

probe_sha256 is SHA-256 of the committed script, with line endings normalised to LF. The runner must verify:

The script exists at probes/<TASK-ID>.sh.

The script exists in the committed Git tree.

The working-tree script matches the committed version after LF normalisation.

The relevant Git tree is clean; no uncommitted probe or fixture changes may affect execution.

The script is executable in the committed tree.

The computed SHA-256 matches the registry-pinned hash.

A missing probe is a gate rejection. A different script hash is not an automatic version update.

Fixture hash calculation

fixture_sha256 is a deterministic SHA-256 over the canonical fixture package. The package must include its expected environment, fixture identity, endpoint, and any declared read-only fingerprint configuration. Its hash calculation must use sorted relative paths and normalised manifest content, with each file's content hash represented in the canonical manifest. Symlinks, paths escaping the fixture root, and untracked fixture changes must be rejected.

The fixture hash therefore binds the expected test environment and endpoint to the host and script identity. The runner must not accept a valid script against a different fixture or endpoint while treating it as the same proof.

Mismatch behaviour

If the script or fixture hash does not match the registry-pinned identity:

Do not execute the probe.

Emit one JSON object with verdict: "BLOCKED".

Include a PROBE_HASH_MISMATCH evidence reference.

Exit with code 2.

Never renew verification.

3.3 Exact runner JSON contract

Runner stdout must contain exactly one JSON object followed by one newline. No banner, progress message, shell trace, warning, or human-readable status may appear on stdout. Diagnostics may be written to stderr and raw child output must be captured as artifacts.

The top-level object must contain exactly these fields:

{
  "task_id": "TASK-EXAMPLE",
  "probe_id": "TASK-EXAMPLE",
  "probe_sha256": "<64-character-sha256>",
  "fixture_sha256": "<64-character-sha256>",
  "timestamp": "2026-12-04T12:00:00Z",
  "host": "Oracle Server 1",
  "deployed_sha": "<deployed-commit-sha>",
  "verdict": "PASS",
  "read_only_verified": true,
  "duration": 12.345,
  "per_assertion": [
    {
      "assertion_id": "AC-01",
      "pass": true,
      "observed": "actual observed result",
      "expected": "required result"
    }
  ],
  "evidence_refs": [
    "artifacts/TASK-EXAMPLE/run-001/raw-output.json",
    "artifacts/TASK-EXAMPLE/run-001/fingerprint-before.json",
    "artifacts/TASK-EXAMPLE/run-001/fingerprint-after.json",
    "artifacts/TASK-EXAMPLE/run-001/runner-receipt.json"
  ]
}

The result validator must enforce:

Exactly the required top-level keys; no extra or missing keys.

Correct JSON types and non-empty required values.

A valid UTC RFC3339 timestamp.

Valid SHA-256 formats.

verdict restricted to PASS, FAIL, BLOCKED, or CONTRACT_FAIL.

read_only_verified set by the runner's fingerprint results, never by the task probe.

duration is a non-negative number in seconds.

Each per-assertion element includes an assertion ID and pass, observed, and expected.

evidence_refs resolves to the artifacts created by that run.

No duplicate JSON keys, trailing non-JSON text, or malformed JSON.

A timed-out run must still emit this same top-level shape as a partial record. Fields not known at timeout are null or represented by partial values as permitted by the schema; completed assertions and partial-artifact references are retained. Its verdict is BLOCKED unless the final fingerprint detects a state change, in which case CONTRACT_FAIL overrides.

The runner must never trust a probe-supplied read_only_verified value. It calculates and inserts the value after fingerprint comparison.

3.4 Exit-code contract

Exit code | Verdict | Meaning | Renewal behaviour
0 | PASS | All required assertions passed, identity matched, JSON valid, and read-only verification succeeded | Renewal-eligible; VER-TTL-002 processes the result and requests renewal through the registry API
1 | FAIL | One or more behavioural assertions failed | No renewal; VER-TTL-002 opens REGRESSION_OPEN
2 | BLOCKED | Probe absent/unavailable, identity mismatch, timeout, invalid preconditions, or unable to establish required fingerprint coverage | No renewal; remains blocked
3 | CONTRACT_FAIL | A relevant state mutation or write-call violation was detected; this overrides any otherwise passing assertion result | No renewal; VER-TTL-002 demotes to REGRESSION_OPEN and records an immutable audit event

Exit 3 has precedence over exit 0 or exit 1 whenever a contract mutation is detected. A probe that returns passing assertions but changes relevant state must finish as CONTRACT_FAIL, with read_only_verified: false.

The runner detects and emits exit 3; it does not itself mutate registry status. VER-TTL-002 owns the enforcement transition and audit request. VER-TTL-001 remains the canonical registry/event writer.

3.5 Read-only verification is detected, not claimed

Each fixture package must provide or reference a fingerprint manifest describing the state relevant to that probe.

Before execution and after execution, the runner captures:

Database/store state: row counts and maximum relevant timestamps for every declared relevant table or store.

Protected files: hashes of every protected file declared by the fixture.

Write-call instrumentation: counts of write calls or write attempts to the relevant database/store and protected-file sinks during the run.

Coverage status: proof that all required fingerprint sources were reachable and measured both before and after execution.

The runner compares the before and after values.

Rules:

Any relevant row-count change forces CONTRACT_FAIL.

Any relevant maximum-timestamp change forces CONTRACT_FAIL.

Any protected-file hash change forces CONTRACT_FAIL.

Any write call or attempted write to a declared protected state sink forces CONTRACT_FAIL, even when a rollback restores the same final data.

Runner-owned logs and artifacts under the declared artifact directory are excluded from protected application-state fingerprints.

Missing, unreachable, or incomplete fingerprint coverage cannot produce read_only_verified: true; the result is BLOCKED and exit 2.

Only complete fingerprint coverage with unchanged protected state and zero relevant write calls/attempts may produce read_only_verified: true.

The task probe cannot set or override this value. The runner obtains it from its instrumentation and comparison results.

The fingerprint configuration must be committed with the fixture. A probe must not be allowed to omit a relevant state store simply to pass read-only verification.

3.6 Timeout policy

Default timeout: 120 seconds.

Build probes: 360 seconds.

The --timeout argument must be validated; unsupported values are rejected.

On timeout, the runner terminates the probe process group, captures available stdout/stderr and completed assertions, attempts the final state fingerprint, writes the partial JSON receipt, and exits 2 with verdict BLOCKED.

If the final fingerprint detects a state mutation or write-call violation, exit 3 and verdict CONTRACT_FAIL take precedence over the timeout result.

A timeout never renews verification.

A timeout cannot silently discard partial evidence or leave the runner without a result receipt.

3.7 Idempotency requirement

Idempotency must be proven:

During onboarding of each task's first committed probe.

Whenever a probe version changes.

Before any changed probe hash is adopted into the registry.

The same committed script and fixture are run twice against the same controlled scenario. Compare:

Composite probe identity.

Verdict.

read_only_verified.

Assertion IDs and pass/fail values.

Normalised observed and expected values.

State fingerprints before and after each run.

Timestamps, duration, and run-specific artifact paths naturally differ; these are excluded from the equivalence comparison. Behavioural results and protected-state outcomes must be equivalent.

Both runs must pass and both must demonstrate read-only behaviour. Any write or fingerprint difference invalidates the idempotency proof.

A changed probe version requires a new full five-piece proof and independent non-author sign-off. The probe author cannot approve their own version change.

4. Scope

In scope

Implement probes/lib/probe-runner.sh as the one shared runner.

Implement the strict JSON result validator.

Implement LF-normalised committed-script hashing and canonical fixture hashing.

Implement composite identity validation and PROBE_HASH_MISMATCH blocking.

Implement read-only fingerprinting and write-call instrumentation for supported state stores and protected files.

Implement timeout handling and the exact four exit codes.

Implement the idempotency double-run mechanism and evidence receipt.

Implement the probe contract portion of the VERIFIED-flip gate and integrate it with the registry's status-transition interface.

Reject a VERIFIED flip unless the task has:

A committed probes/<TASK-ID>.sh.

Clean-tree and executable-bit proof.

Matching committed script and fixture hashes.

A valid composite identity.

A valid runnable probe receipt.

A successful onboarding/version-bump double-run.

read_only_verified: true.

Complete five-piece evidence links.

A non-author independent verdict.

Migrate the five active December 2026 re-probe candidates into the first committed task-specific probes.

Run the five migrated probes only after their scripts and fixtures are committed and deployed/available through the approved runner route.

Capture their resulting probe hashes and runner receipts in evidence piece 4.

First five migration probes

These are the five active candidates expected to seed the verified-count registry. They are candidates, not automatically verified entries.

Task ID | Required committed script | Migration condition
TASK-STR-094 | probes/TASK-STR-094.sh | Financial/Stratex probe; must carry LEDGER_FINANCIAL classification and pass the 7-day registry policy
TASK-FUT-033 | probes/TASK-FUT-033.sh | Script must reproduce the scoped production behaviour established by its December re-probe evidence pack
TASK-FRG-037 | probes/TASK-FRG-037.sh | Script must exercise its actual production-verified behaviour, not process health
TASK-P12-03 | probes/TASK-P12-03.sh | Script must exercise the actual /v1/task/execute behaviour and its evidence-backed assertions
TASK-P14-10 | probes/TASK-P14-10.sh | Script must exercise the actual P14-10 behaviour and evidence-backed assertions

Each migrated probe must take its target host, environment, fixture, endpoint, and assertions from its authoritative re-probe evidence pack. Do not invent an endpoint or substitute an old board claim if a pack is missing a field.

TASK-VYR-034 is not one of the five active candidates. Its tombstone/retirement disposition remains a separate bootstrap input; it is not counted as an active verified probe merely because an older audit confirmed its superseded voiceover format.

Out of scope

Computing STALE or the production-verified count.

Persisting registry records or audit events directly.

Scheduling recurring due probes.

Opening regression GitHub issues.

Approving a changed probe hash.

Authorising proof-class changes.

Authorising host moves or host cutovers.

Writing the behavioural logic of unrelated future task probes.

Allowing a fingerprint-free MVP to register production or financial-class probes.

5. VERIFIED-flip gate

Gate ownership

This task implements the reusable probe validator and the probe-specific admission check. VER-TTL-001 owns the registry and the durable status transition. It must call the probe validator before accepting a VERIFIED transition and persist the resulting transition through its canonical event store.

No new-regime task may be marked VERIFIED before the complete probe-as-code standard is active. This is not a phased production rollout.

Required checks before VERIFIED

The gate must reject the transition unless all of the following are true:

probes/<TASK-ID>.sh exists in the committed tree.

The script is executable and the relevant tree is clean.

The script's LF-normalised SHA-256 matches its registry pin.

The fixture package hash matches its registry pin.

The pinned host, probe ID, script hash, and fixture hash form the expected composite identity.

The probe can be executed through probes/lib/probe-runner.sh using the required flags.

The JSON output passes the strict schema validator.

The most recent onboarding/version-bump double-run is valid and idempotent.

Both runs return PASS, exit 0, and read_only_verified: true.

All five evidence links are present and valid.

The independent verifier is not the task author or probe implementer.

No unresolved BLOCKED, FAIL, or CONTRACT_FAIL exists for the proposed verification event.

A task with a blocked probe, a failed probe, a changed hash, an incomplete fingerprint, or incomplete five-piece evidence cannot flip to VERIFIED.

Temporary staging/development exception

A reduced MVP without fingerprinting may exist only for staging/development experimentation. It must be visibly marked non-production and must not:

Register production probes.

Register financial-class probes.

Authorise a production VERIFIED flip.

Create or refresh a production proof date.

Be treated as satisfying this task's completion criteria.

This task's production acceptance requires full fingerprinting. The exception does not reduce the production acceptance bar.

6. Acceptance criteria

AC-PRB-001-01 — Committed probe, clean tree, and exact composite identity

Given a task has a committed probes/<TASK-ID>.sh, a committed fixture package, and a registry-pinned composite identity,

When the runner starts with --host, --deployed-sha, --fixture, --artifact-dir, and --timeout,

Then it must verify the committed script, executable bit, clean relevant Git tree, LF-normalised script SHA-256, fixture SHA-256, deployed SHA, and composite identity before executing the probe.

Measurable assertion: all four identity components (host, probe_id, probe_sha256, fixture_sha256) match the registry pin; the fixture's declared target environment, fixture ID, and endpoint match the expected target; any mismatch aborts before probe execution.

Evidence to capture: committed script reference, Git status, committed script hash, fixture manifest hash, canonical composite identity digest, runner preflight receipt, and mismatch test output.

Failure condition: uncommitted or modified probe code executes, a different fixture or endpoint is accepted, a mismatched deployed SHA is treated as the pinned target, or a PROBE_HASH_MISMATCH proceeds to behavioural execution.

AC-PRB-001-02 — Exact JSON stdout and strict result validation

Given the runner has executed or blocked a probe,

When it emits its result,

Then stdout must contain exactly one JSON object with the twelve specified top-level fields and valid per-assertion objects, while child stdout/stderr and diagnostics are captured outside stdout.

Measurable assertion: JSON parses as one object, contains exactly the required key set, validates all required types and hash formats, and has no leading/trailing text or duplicate keys.

Evidence to capture: raw stdout bytes, parsed JSON, schema-validation result, child-output artifacts, and malformed-output fixtures.

Failure condition: stdout contains a banner, multiple JSON objects, extra text, missing fields, duplicate keys, unvalidated types, or a probe-author-supplied read_only_verified value is trusted.

AC-PRB-001-03 — Detected read-only state and CONTRACT_FAIL precedence

Given a probe fixture declares relevant stores, protected files, and write-call instrumentation,

When the runner fingerprints state before and after probe execution,

Then it must calculate read_only_verified from actual instrumentation and comparisons; any relevant state change or relevant write call/attempt must force verdict: CONTRACT_FAIL, read_only_verified: false, and exit 3, overriding any passing assertion result.

Measurable assertion: row-count changes, maximum-timestamp changes, protected-file hash changes, and relevant write-call increments each independently produce exit 3; complete unchanged fingerprints with zero write calls are required for read_only_verified: true.

Evidence to capture: before/after database fingerprints, protected-file hashes, write-call counters, coverage receipt, and forced-mutation canary results.

Failure condition: a probe can claim it is read-only, a state mutation passes, incomplete fingerprint coverage produces true, or a mutation result is emitted as PASS.

AC-PRB-001-04 — Exit-code, timeout, and partial-result contract

Given a probe can pass, fail, be blocked, time out, or trigger a read-only contract violation,

When the runner finishes or times out,

Then it must emit the matching verdict and exit code: PASS/0, FAIL/1, BLOCKED/2, or CONTRACT_FAIL/3; default timeout is 120 seconds and build timeout is 360 seconds.

Measurable assertion: each controlled outcome has its prescribed exit code; a timed-out probe creates a valid partial JSON record and artifact references; a final fingerprint mutation overrides timeout with exit 3.

Evidence to capture: result/exit-code matrix, timeout artifacts, partial JSON, process-termination receipt, and mutation-during-timeout test.

Failure condition: timeout has no partial record, timeout renews verification, exit and verdict disagree, or contract mutation is hidden by a timeout or passing result.

AC-PRB-001-05 — Onboarding and version-bump idempotency

Given a task is onboarding a probe or adopting a changed probe version,

When the same committed script and fixture are run twice against the same controlled scenario,

Then both runs must return equivalent behavioural assertions and unchanged protected-state fingerprints, with no relevant write calls; the resulting idempotency receipt must be linked to that exact composite identity.

Measurable assertion: both runs have PASS, exit 0, read_only_verified: true, identical normalised assertion results, and matching probe/fixture hashes.

Evidence to capture: both runner JSON objects, both fingerprint sets, equivalence report, and composite identity digest.

Failure condition: either run fails/blocks, assertion results differ, state changes, write calls occur, or the receipt is reused for another probe hash or fixture.

AC-PRB-001-06 — Four-attempt VERIFIED-flip acceptance canary

Given the VERIFIED-flip gate is enabled against the registry transition interface,

When the four canary attempts are submitted,

Then the gate must reject the first three and accept only the fourth, according to the following exact outcomes:

Attempt | Canary condition | Required result
1 | Probe file missing | Reject; stable reason PROBE_MISSING; no status transition
2 | One byte of the committed probe is changed after the registry hash is pinned | Reject before execution; BLOCKED, exit 2, reason PROBE_HASH_MISMATCH; no status transition
3 | Probe executes but returns BLOCKED, exit 2 | Reject; no renewal and no status transition
4 | Clean committed probe, matching composite identity, valid JSON, full fingerprints, read-only true, and successful double-run idempotency | Accept only when the five evidence links and non-author verdict are also present

Measurable assertion: exactly three attempts are rejected for their prescribed reasons; exactly one accepted attempt is recorded; no rejected attempt changes registry verification status.

Evidence to capture: all four inputs, all runner outputs/exit codes, gate decisions, registry before/after snapshots, and the accepted transition receipt.

Failure condition: any of the first three attempts is accepted, the fourth is accepted without all prerequisites, or a rejected attempt mutates the registry.

AC-PRB-001-07 — Five December re-probes migrated to committed probes before live execution

Given the December re-probe evidence packs for the five active candidates are available,

When the migration scripts and fixture packages are committed,

Then each candidate must have its own probes/<TASK-ID>.sh committed before its corresponding live run; each live run must execute through the shared runner and its script and fixture hashes must be recorded in evidence piece 4.

Measurable assertion: all five task scripts exist in the merged commit; every live-run timestamp is later than that commit; every runner receipt names the matching task ID and hashes; each script has a successful double-run idempotency result before any VERIFIED flip.

Evidence to capture: merged commit, five script paths, five fixture manifests, Git timestamps, runner receipts, five hash records, and five idempotency receipts.

Failure condition: any live probe precedes its script commit, runs outside the shared runner, uses an unpinned fixture, or records a hash different from the committed script.

7. Sizing and implementation

Field | Value
estimated_worker_hours | 8 hours
size_band | L
sizing_rationale | The 8-hour estimate is retained only for the bounded shared infrastructure, gate, and five migration wrappers defined below. It does not include authoring unrelated future task probes, building a general dashboard, or inventing support for arbitrary storage engines.
implementation_approach | Implement one Linux/GNU-compatible shared runner and validator; add deterministic script/fixture hashing; add fixture-declared fingerprint adapters; enforce exit/timeout behaviour; implement the reusable VERIFIED gate; migrate the five existing December re-probe procedures as committed wrappers; run canaries and double-run tests.

Eight-hour work breakdown

Work item | Estimate
Runner CLI, process isolation, argument validation, and child-output capture | 1.75h
LF-normalised committed-script hash, deterministic fixture hash, and composite identity validation | 1.00h
Fingerprint engine: relevant store snapshots, protected-file hashes, write-call counters, and read-only detection | 2.00h
JSON result validator, exit-code mapping, timeout handling, and partial records | 1.00h
VERIFIED-flip gate integration and four-attempt canary | 1.00h
Five December migration wrappers, fixture manifests, and double-run checks | 1.25h
Total | 8.00h

Sizing boundary and honesty condition

Eight hours is credible only if:

The five December re-probe procedures are already executable and can be wrapped rather than rewritten.

The five fixtures identify their actual state stores, protected files, write-call instrumentation, endpoints, and hosts.

Existing registry interfaces can call the reusable gate without a new registry database or web application.

The fingerprint implementation is limited to the state-store types actually used by the five candidates and the supported probe contract.

If inspection reveals that the five probes must be redesigned, that relevant state stores cannot be fingerprinted with the shared adapters, or that a new database/observability service is required, this 8-hour task must be split or re-sized before implementation. Do not remove fingerprinting to preserve the estimate.

Affected files or services

Expected deliverables and paths:

probes/lib/probe-runner.sh
probes/lib/validate-result.py
probes/lib/verified-flip-gate.sh
probes/lib/fingerprint/

probes/TASK-PRB-001.sh

probes/TASK-STR-094.sh
probes/TASK-FUT-033.sh
probes/TASK-FRG-037.sh
probes/TASK-P12-03.sh
probes/TASK-P14-10.sh

probes/fixtures/TASK-PRB-001/
probes/fixtures/TASK-STR-094/
probes/fixtures/TASK-FUT-033/
probes/fixtures/TASK-FRG-037/
probes/fixtures/TASK-P12-03/
probes/fixtures/TASK-P14-10/

VER-TTL-001 registry VERIFIED-transition integration
VER-TTL-002 runner invocation/result-consumer integration

Test fixtures

Valid committed task probe and matching fixture.

Missing probe file.

One-byte script mutation.

Changed fixture hash.

Host/environment/fixture/endpoint mismatch.

Unclean Git tree.

Invalid or missing deployed SHA.

Valid PASS probe.

Behavioural FAIL probe.

BLOCKED probe.

Probe timeout at 120 seconds.

Build probe timeout at 360 seconds.

Relevant database row-count mutation.

Relevant maximum-timestamp mutation.

Protected-file mutation.

Relevant write-call attempt with rollback.

Missing fingerprint source or incomplete instrumentation.

Malformed JSON, duplicate keys, extra stdout, and missing JSON fields.

Double-run idempotency pass and mismatch.

Author self-approval attempt for a probe-version change.

Four VERIFIED-flip canary attempts.

Resource requirements

Repository write access and CI.

Registry gate interface from VER-TTL-001.

Actual task re-probe evidence packs for the five migration candidates.

Access to the relevant target hosts and read-only instrumentation.

Fixture-specific inventory of relevant stores, protected files, and write-call counters.

Independent verifier who is not the probe author or implementer.

Authorised access to the eventual production registry host.

Risk level

High. A false PASS, spoofed environment, or undetected write can incorrectly renew production verification. The runner must fail closed where proof cannot be established.

Rollback plan

Disable the production VERIFIED-flip gate only through an owner-authorised emergency event; default behaviour is deny.

Stop scheduling runner executions if the JSON or fingerprint contract is defective.

Preserve all run artifacts, hashes, failed attempts, and gate decisions.

Revert implementation through Git; do not delete or rewrite existing registry evidence.

If an incorrect PASS has already been consumed by VER-TTL-002, that record must be handled through the regression/demotion path, not by editing the probe receipt.

Never restore count eligibility by manually changing the registry status.

Expected deliverables

One shared executable probes/lib/probe-runner.sh.

Strict JSON output validator.

LF-normalised script hashing and deterministic fixture hashing.

Composite identity validation.

Read-only fingerprint engine with before/after state and write-call detection.

Timeout handling and exact exit-code behaviour.

Idempotency double-run mechanism and receipt.

VERIFIED-flip probe gate and registry integration.

Four-attempt acceptance canary evidence.

Five committed December candidate probes and their fixtures.

Five runner receipts with script and fixture hashes included in evidence piece 4.

CI, deployment, live proof, and independent verdict.

8. Relationship to VER-TTL-002 — single runner, built once

Decision: TASK-PRB-001 and VER-TTL-002 must use the same shared runner component, built once. They are not two probe runners.

There must be exactly one implementation of:

probes/lib/probe-runner.sh

TASK-PRB-001 owns the implementation of that runner, its JSON validator, fingerprinting, idempotency, probe identity checks, and probe-specific VERIFIED-flip gate.

VER-TTL-002 must be revised in place so it no longer builds a second runner. Its ownership becomes scheduled probe orchestration and result-state enforcement.

Exact ownership split

Responsibility | Owner | Behaviour
Run the committed script | TASK-PRB-001 | Executes the exact registered script through probe-runner.sh
Validate script and fixture hashes | TASK-PRB-001 | Blocks identity mismatch before execution
Measure read-only state | TASK-PRB-001 | Emits read_only_verified; emits exit 3 for detected mutation
Emit the JSON result and exit code | TASK-PRB-001 | One stdout JSON object, no registry mutation
Schedule due probes and invoke the runner | VER-TTL-002 | Uses registry due-work output and the single shared runner
Consume and enforce exit codes | VER-TTL-002 | Exit 0 renewal path; exit 1 regression; exit 2 blocked; exit 3 mandatory regression/demotion
Enforce CONTRACT_FAIL | VER-TTL-002 | Overrides any PASS, transitions to REGRESSION_OPEN, requests immutable audit event
Persist registry state and audit events | VER-TTL-001 | Canonical writer; accepts validated event requests from VER-TTL-002
Calculate STALE | VER-TTL-001 | Computes at read time; does not run probes
Approve probe-version replacement | VER-TTL-005 | Requires fresh five-piece proof and independent non-author sign-off
Create regression issues | VER-TTL-004 | Consumes authoritative regression result; does not change registry status

Exit-code processing owned by VER-TTL-002

0 PASS: VER-TTL-002 validates receipt identity and requests the renewal event through VER-TTL-001. It does not edit YAML directly. Renewal timestamp must be derived from the signed runner/CI evidence artifact, not a writable field.

1 FAIL: VER-TTL-002 opens REGRESSION_OPEN; it does not renew.

2 BLOCKED: VER-TTL-002 preserves the blocked result and does not renew.

3 CONTRACT_FAIL: VER-TTL-002 must demote/open REGRESSION_OPEN and request an immutable audit event through VER-TTL-001. This overrides any passing behavioural assertion.

A change in probe_sha256 is not a normal PASS renewal. It is a new probe version and must go through VER-TTL-005 with fresh five-piece evidence and an independent verifier.

Required VER-TTL-002 in-place revision

Remove its runner implementation, script hashing, JSON validator, fingerprinting, and idempotency implementation scope. Replace those sections with:

Due-work scheduling and dispatch through the one PRB-001 runner.

Exit-code/result consumption.

PASS renewal requests through the registry API.

FAIL and CONTRACT_FAIL regression/demotion enforcement.

BLOCKED persistence without renewal.

Immutable event evidence and safe retry/idempotency of orchestration.

Retain a maximum 8-hour estimate only for this orchestration/state-consumer scope. It must not charge hours for rebuilding the shared runner.

9. TTL and registry ownership line

Question | Authoritative record
Which record computes STALE at read time? | VER-TTL-001
Which record runs the probes? | TASK-PRB-001 provides the single runner; VER-TTL-002 schedules and invokes it
Which record enforces FAIL and CONTRACT_FAIL state transitions? | VER-TTL-002
Which record writes registry entries and immutable registry/audit events? | VER-TTL-001
Which record creates regression issues? | VER-TTL-004
Which record captures host-move requests? | VER-TTL-003
Which record authorises proof-class/hash changes and host-move cutover? | VER-TTL-005
Which record seeds the initial registry entries and publishes the first count? | VER-TTL-000

No runner or scheduler may write the canonical YAML registry directly. VER-TTL-002 submits event requests to VER-TTL-001; VER-TTL-001 remains the sole registry/event writer.

10. Dependencies

Dependency | Owning lane | Required state | Exact prerequisite
VER-TTL-001 | PLATFORM | Registry contract accepted | Stable registry schema, pinned composite identity fields, status-transition hook, event API, and read interface available for integration
VER-TTL-002 | PLATFORM | Consumer contract agreed | It consumes the PRB-001 runner interface; it must not implement a second runner
TASK-STANDARD-v1.1 | PLATFORM | Adopted | Five-piece evidence, atomic ACs, strict host enum, sizing, and lifecycle policy
December TASK-STR-094 re-probe evidence pack | STRATEX | Source pack available | Defines the actual financial probe assertions, host, fixture, endpoint, and relevant stores
December TASK-FUT-033 re-probe evidence pack | FUTURIS | Source pack available | Defines its actual behaviour, fixture, and endpoint
December TASK-FRG-037 re-probe evidence pack | FORGE | Source pack available | Defines its actual behaviour, fixture, and endpoint
December TASK-P12-03 re-probe evidence pack | FORGE | Source pack available | Defines its actual /v1/task/execute evidence route and fixture
December TASK-P14-10 re-probe evidence pack | CORTEX | Source pack available | Defines its actual behaviour, fixture, and endpoint
Independent verifier | Verification governance | Named non-author | Must verify all five evidence pieces and the idempotency receipt

11. Live-proof route

Field | Value
proof_route_id | PROOF-PRB-001-COMMITTED-PROBES
proof_mode | PRODUCTION_LIVE
target_server | null — BLOCKED_SOURCE: actual production registry host and deployed service identity
target_service | Shared probe runner, JSON validator, VERIFIED-flip gate, and registry integration
target_environment | Production registry integration and the five real target environments, each defined by its re-probe pack
entrypoint | probes/lib/probe-runner.sh --host ... --deployed-sha ... --fixture ... --artifact-dir ... --timeout ...
trigger | Onboarding of first committed probe and each approved probe-version change; four-attempt VERIFIED-flip canary
input_fixture | Five committed December task fixtures plus missing/mutated/BLOCKED/clean idempotent gate canaries
expected_observable_result | One JSON result per run; correct exit code; complete fingerprint; matching composite identity; rejected invalid flips; accepted clean idempotent flip
verification_method | Compare committed hashes to registry pins; inspect runner output bytes; inspect before/after fingerprints and write-call counts; execute all four canary attempts; double-run each of the five migrated probes
evidence_destination | GitHub task evidence bundle and registry audit/evidence store
safety_constraints | Read-only credentials where available; no unapproved real-money or trading operations; no production use without fingerprinting; no health-only probe; no self-approval
cleanup_procedure | Remove disposable canary fixtures and temporary artifacts only. Preserve committed probes, receipts, hashes, CI links, rejection records, and independent verdicts.

Proof sequence

Confirm the exact registry host and deployed service identity. Until resolved, keep target_server null and the production proof route blocked.

Freeze the runner JSON schema and registry composite-identity interface with VER-TTL-001.

Implement the runner, JSON validator, fingerprint adapters, and gate.

Commit the runner and the five migration scripts plus fixtures.

Verify clean Git state, executable bits, deployed commit, and LF-normalised hashes.

Execute the four-attempt VERIFIED-flip canary; preserve all outputs and registry snapshots.

Execute each of the five migration probes twice through the same runner. The first run must occur after its script has been committed.

Store each probe hash, fixture hash, host, deployed SHA, runner output, and idempotency receipt in the evidence bundle.

Confirm that any CONTRACT_FAIL is emitted by the runner and processed by VER-TTL-002, which requests the mandatory regression event through VER-TTL-001.

Obtain a non-author independent verdict against the complete evidence bundle.

A health endpoint, successful shell invocation, CI-only unit test, or a runner process reporting ready is not the live behavioural proof.

12. Five-piece evidence contract

All five evidence pieces are mandatory. Each must contain a reference, timestamp, and result.

Evidence piece | Required content
merged_commit_sha | Merged commit containing the shared runner, JSON validator, fingerprint engine, VERIFIED gate, TASK-PRB-001 probe, and the five migration probes/fixtures
ci_run_url | CI run proving JSON schema, identity/hash mismatch, timeout, read-only mutation, exit-code mapping, idempotency, and four-attempt canary behaviour
deploy_proof | Exact merged runner/gate build available on the verified production registry host; target host cannot be filled until the host blocker is resolved
live_behavioral_probe | Four-attempt canary outputs plus five actual runner receipts, each with task ID, probe ID, probe_sha256, fixture_sha256, host, deployed SHA, timestamp, verdict, read-only result, assertions, evidence refs, and double-run idempotency report
independent_verdict | Non-author reviewer verifies the committed scripts, composite identities, fingerprints, JSON contract, exit codes, four canary decisions, five migration receipts, and correct VER-TTL-002 enforcement boundary

Evidence piece 4 requirement: The five December candidate probe hashes must be recorded from the committed scripts actually executed. A hash copied from a source document or calculated from an uncommitted working file is not acceptable.

13. BLOCKED_SOURCE register

Blocker | Missing source | Required resolution | Consequence
BS-PRB-001-HOST | Actual production registry host and deployed service identity are not pinned | Retrieve a connector-backed deployment/service mapping that identifies the registry host, service, actual deployment, and production runner entrypoint | target_host remains null; production deploy proof and live production proof cannot be completed. No host may be guessed.

The repository and board source are pinned and are not blockers.

The five probe-specific hosts, fixtures, and endpoints must be taken from their re-probe evidence packs. They are not substitute values for the registry host.

14. Risk and safeguards

Risk | Required safeguard
Probe file changes after registration | SHA mismatch aborts BLOCKED before execution
Fixture/environment spoofing | Fixture hash binds expected environment, fixture ID, and endpoint into the composite identity
Author changes probe and approves it | New hash requires full five-piece proof and independent non-author sign-off through VER-TTL-005
Probe writes state while asserting read-only behaviour | Before/after fingerprints and write-call instrumentation force exit 3
Timeout leaves no audit trail | Partial JSON result and artifacts are mandatory
Runner logs corrupt stdout | Child output and diagnostics are redirected to artifacts/stderr; stdout remains one JSON object
CONTRACT_FAIL is treated as ordinary PASS | VER-TTL-002 owns mandatory demotion and immutable audit request
Two runners diverge | Exactly one shared runner; VER-TTL-002 invokes it and does not duplicate it
Incomplete first migration probe is counted | Failed or blocked candidate remains unverified; the bootstrap must preserve missing evidence and not force the count

15. Completion and admission gate

The task is complete only when:

The one shared runner is committed and deployed to the verified target environment.

The JSON validator and fingerprint engine satisfy the complete production contract.

The four-attempt acceptance canary returns the prescribed three rejections and one acceptance.

The five December candidate probes are committed before their live runs and each has a double-run receipt.

VER-TTL-001 rejects a VERIFIED flip without a matching committed runnable probe and the complete evidence contract.

The runner emits exit 3 for a detected state mutation, and VER-TTL-002 is proven to enforce the REGRESSION_OPEN transition and immutable audit request.

A non-author independent verdict passes the five-piece evidence contract.

No fingerprint-free MVP may be promoted to production or financial-class use. A missing target host keeps production proof blocked; it does not justify weakening the standard.

Recommended dependency order

1. VER-TTL-001 — registry foundation and stable interface. Establish the Git-backed schema, event API, read-time TTL calculator, and status-transition interface. Keep new-regime VERIFIED flips deny-by-default until the PRB gate is integrated.

2. TASK-PRB-001 — shared runner and probe gate. Build the sole runner, JSON validator, fingerprints, idempotency, and VERIFIED-flip validator against the frozen registry interface. Integrate it into VER-TTL-001; no other task builds a runner.

3. VER-TTL-002 — scheduler and result-state enforcement. Invoke the shared PRB runner, own PASS renewal requests and FAIL/BLOCKED/CONTRACT_FAIL handling, and route durable events through VER-TTL-001.

4. VER-TTL-003 — explicit host-move request. Build the request event and pending transition using the registry event API. It can progress alongside VER-TTL-002 once the VER-TTL-001 interface is stable.

5. VER-TTL-004 — regression issue creator. Build after VER-TTL-002 exposes authoritative failure and stale-regression events. It is not a prerequisite for bootstrap.

6. VER-TTL-005 — signed mutation and host-move cutover. Build after PRB, VER-TTL-001, VER-TTL-002, and VER-TTL-003; it validates full new-version proof, non-author sign-off, and new-host cutover.

7. VER-TTL-000 — one-time bootstrap, last. Seed the registry only after the store, runner, probe receipts, state enforcement, host-move rules, and mutation controls are in place. Its first count must be computed from the live registry and may legitimately be lower than five.

Critical ordering rule: no production VERIFIED flip under the new regime before TASK-PRB-001 is integrated with VER-TTL-001. No bootstrap before the five migration scripts have been committed, run through the shared runner, and had their hashes recorded in evidence piece 4.
