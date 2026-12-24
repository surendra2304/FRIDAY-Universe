# UTP-098 evidence — comparable candidate evidence

Claim: hub #4554 comment 8034834942, branch
`muse5/utp-098-candidate-evidence` off main `cc9f7a2929`.

Baseline: candidate_eval.py serve-check/bench/ADMIT-REJECT existed,
but no fixture version or explicit graded count in the report, no
per-class capability requirement, no explicit unqualified state for
missing capability/unavailable observation, no catalogue guard.

Fix: new Inference/app/providers/candidate_evidence.py. Eligible only
with model id, baseline-matching fixture version, required graded
count, serve_status=served, complete capabilities; otherwise
unqualified with reasons, catalogue_unchanged=True. Tests wired into
explicit test-inference CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
