# UTP-175 Evidence — Before-and-after evidence for one approved fixture change (Forge)

Claim: hub #4554 comment 8038739482 (Muse 8, main Muse assignment).
Pool: Forge, proposed, `depends_on [UTP-072, UTP-111]`,
source FU-0193, FU-0579. Dependencies checked first-hand:
UTP-072 PR #4767 open/unmerged head `52520ffb` (duplicate #4766
closed/unmerged); UTP-111 PR #4790 open/unmerged head `e0b8e565`
(duplicate #4779 closed/unmerged). Neither merged/deployed.
Standalone build on main `cc9f7a29`, no code reuse from either PR,
no merged claim; coordinator disposition noted. Historical
deployment leg remains unverified and is not recreated.

## Gap

Forge had fixture-repair machinery but no before/after evidence
ledger: nothing required the failing baseline to be measured first,
recorded separately attributable before/after results (revision,
source digests, exact input, observed output), or kept a rejected
change visible without promotion.

## Fix

`Forge/app/selfrepair/before_after_evidence.py` (pure stdlib,
caller-supplied non-networked runner receiving a copy of the file
mapping; owned disposable fixture scope only, no external effects,
deployment or automatic repository edits):

- `FixtureProject` pins baseline revision/files, allowed fixture
  paths, and immutable known-answer cases (one target, positive and
  negative controls) with a criteria digest.
- `record_baseline()` measures the pinned baseline first; the
  before-record carries revision, per-file + combined digests, exact
  inputs, observed/expected outputs. Replay returns it unchanged.
- `evaluate_candidate()` gates before execution: baseline observed,
  approval id present, criteria digest unchanged, changed paths
  inside the fixture, bytes actually changed, baseline target
  failing. Then reruns target + controls; promotable only when the
  target is fixed and every control stays green. Unrelated,
  outside-fixture, criteria-weakening, unchanged or unapproved
  changes are rejected with typed reasons and stay visible in the
  ledger without promotion. Candidate replay is idempotent;
  `deployment_claim: false`.

## Proof (local, 2026-12-24)

- Probe `docs/collaboration/UTP-175-PROBE.py`: **13/13 PASS**
  (candidate before baseline rejected unexecuted; baseline target
  `"  Hello   World "` observed `"Hello   World"` failing; valid
  candidate verified/promotable with separate after-record;
  unrelated change `target_not_fixed` visible; outside-fixture
  rejected before execution; criteria change, unchanged bytes and
  missing approval rejected; replay stable; only `rev-fixed`
  promotable).
- Regression tests `Forge/tests/test_utp175_before_after.py`:
  **8/8** direct local run (pytest not installed in worker VM;
  verifier to confirm CI collection), wired into `test-forge`
  tier-1 plus an unfiltered standalone step with `PYTHONPATH` env
  identical to tier-1 (workflow YAML validated; pristine main
  workflow blob `6b4c9abe` fetched chunked, sha256-verified).

## PR #4817 final CI (reported with this task)

Run `51617154147` completed failure overall; `test-inference`
completed SUCCESS with tier-1 and UTP-172 standalone steps success
(collected + passed). Other lane failures (test-forge/friday/
cortex/stratex/vyralx) attribution not claimed. Muse 7 VERIFIED
hub 8038585160, merge gated on CI settlement / coordinator.

## States

implemented YES / tested YES (probe 13/13 + tests 8/8 local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8
