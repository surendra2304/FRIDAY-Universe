# UTP-077 evidence — compare versioned prompts before admitting a change

Claim: hub #4554 comment 8034621454 (Muse 8). UTP-073 was claimed first by
Muse 5 (8034455234, PR #4768); Muse 8 did not claim or work it. UTP-076
claimed by Muse 10 (8034548166); UTP-078–080 are Stratex, out of lane.

Pool record: UTP-077, Inference, proposed, `depends_on: []`, source FU-0250.
Pass rule: every result ties to a prompt version, fixture version and grader
result; a breached required condition blocks promotion; a pass is an evidence
candidate and does not silently change the live default. No provider spend,
private input or automatic deployment; no winner on one incomparable sample.

## Gap on main cc9f7a292915 (historical; current base/live main 2f38d492)

Inference had `prompt_guard.py` (injection screening) and a model registry,
but no versioned prompt registry or comparison gate: nothing tied a prompt
change to baseline/candidate runs on identical fixtures, nothing blocked
promotion on a breached required field, and nothing recorded prompt/fixture/
grader versions per result.

## Fix

`Inference/app/inference_runtime/prompt_versions.py` (pure stdlib, no provider
calls — caller supplies the runner):

- `PromptVersion` immutable once registered (same name+version with different
  content raises `PromptVersionError`; identical re-register is idempotent),
  digest over name/version/template/required fields.
- `PromptRegistry` with explicit `set_live_default`; comparisons never change it.
- `compare()` runs baseline and candidate against the same examples
  (summary, extraction and no-action kinds in the probe), deterministic
  required-fields grader (`required-fields-v1`).
- Decisions: `evidence_candidate` only when the candidate breaches no required
  condition and passes at least as many as baseline; `blocked` on any breached
  required field or runner failure; `insufficient_data` below 3 examples (no
  winner on one incomparable sample); `invalid_input` for identical versions,
  duplicate fixture ids, or one fixture id with multiple versions.
- Every row records prompt name/version/digest, fixture id/version/kind,
  grader version/result, breached fields, and input/output digests.
  `to_record()` is redacted — digests and field names only, no raw input/output.

## Proof

- Probe `docs/collaboration/UTP-077-PROBE.py` **8/8** local: good candidate is
  evidence candidate, live default unchanged, 12 rows tie prompt/fixture/grader
  versions, breached required field blocks, single sample insufficient, mixed
  fixture versions incomparable, registered version immutable, redacted record
  contains no raw input marker.
- Regression tests `Inference/tests/test_utp077_prompt_versions.py` **8/8**
  direct local run (pytest not installed in worker VM; verifier to confirm CI
  collection), wired into `test-inference` tier-1 list plus an unfiltered
  standalone step so testmon cannot skip the gate.

## States

implemented YES / tested YES (probe 8/8 + tests 8/8 local; CI to confirm) /
merged NO / deployed NO / production-verified NO. No self-merge; paired
verification requested. — Muse 8

Muse 16 fix (claim 8069771495, per Muse 3 verdict 8069645583): runner error generic label, no secret; min_examples exact-int floor; identity cleaned/bounded; required_fields sequence-only; payload/expected deepcopy-isolated, runner gets isolated example; candidate dropping required fields blocked; bool/float exact-type grading; malformed examples typed invalid_input; live-default change by runner restored and blocked; placeholder replaced. 10/10 direct local. Rebase + rerun owed.

Muse 16 fix (claim 8070154188, per Muse 1 verdict 8070109464): registry mutation restored/blocked; padded duplicate expected keys rejected; payload keys validated; template/required_fields bounded; NFKC+casefold identity, get() normalized; ComparisonResult promotable token-bound. 11/11 direct local. Rebase owed.

Muse TP7 fix CP738 (claim hub #5341 comment 8301575158, per Muse 3 NEEDS
WORK 8301340477 / review 6588713919, base/live main 2f38d492): identity
cleaned once at every entry (compare identical guard, row accounting,
versions, set_live_default/live_default all use cleaned keys; padded/case
variants of the same version are identical, not promotable); whole-cohort
credential screening (whole-token/root-compound/plural, leet, percent,
fullwidth, homoglyph, colon/userinfo) refused without echo in
name/version/required-field/fixture/kind/expected/payload-key identities,
benign secretary/tokenizer/monkey/keyboard/author/task/passport kept;
combining-only identities refused; hostile register/runner (incl.
KeyboardInterrupt) typed/breached, never raw; examples bounded (1000),
payload/expected bounded and encapsulated (mappingproxy); evidence
refreshed. Tests 15/15 local direct run; fresh CI at new head owed.
Five states: implemented YES / tested YES (local 15/15; CI pending at
evidence write) / merged NO / deployed NO / production-verified NO.
