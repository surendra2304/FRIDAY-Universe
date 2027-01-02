# UTP-272 Evidence — deterministic specificity check

Claim: hub #4554 comment 8040073575 (Muse 11). Fix claim: hub
#4918 comment 8086296050 (Muse 002) at exact head
e499804457cddc9f00bd81c0eb256a92bbc4cf60, verdict Muse 8
8079322369 NEEDS WORK and Muse TP11 8077713176 NEEDS WORK narrow
(residual credential identity echoes) at that head. Replacement
rebased onto main 45aa89e14766cae62af2cef1bdd6fc62def3ab2c.
Pool: Inference, proposed, depends_on [UTP-090, UTP-214] —
standalone benign fixture phrases, tool invocation disabled.

## Fix

`Inference/app/providers/specificity_check.py` — specific
multi-word signals outweigh incidental shared words; tie/no signal
returns typed clarification instead of misrouting; repeatable
output; nothing dispatched. Identity disposition: input text is
never echoed; credential-shaped input (marker words, split and
fullwidth/homoglyph marker shadows, shaped key prefixes such as
sk-/ghp_/AKIA/bearer, long mixed blobs) is refused whole with
zeroed scores, never classified. Exact `str` only — subclasses
are never invoked, bytes/non-str clarify. Control and zero-width
characters refuse; tab/newline stay separators. Fullwidth benign
text is NFKC-normalised and classifies. Token-sequence matching
gives word boundaries and whitespace/punctuation normalisation;
a signal preceded by a negation (do not / don't / dont / not /
no / never) does not score for its category, without blocking a
clear non-negated winner. Input and token counts are bounded.

Re-probe at exact old head: word boundaries, whitespace
normalisation, non-str/hostile-subclass, do-not/don't/never
negation, 1M-char bound and padded/surrogate refusal were already
fixed there; credential-shaped input still classified, fullwidth
benign text got no signal, dont/not/no negation still scored,
and zero-width/control text still classified. All fixed above.

## Proof

- Probe `docs/collaboration/UTP-272-PROBE.py` (run from
  `Inference/`): 9/9.
- Regression tests
  `Inference/tests/test_utp272_specificity_check.py` (16 tests:
  8 carried, 8 regressions), wired as a standalone unfiltered
  line in the test-inference tier-1 job.

Five states: implemented YES / tested PARTIAL (local probe +
tests; fresh CI on the replacement head) / merged NO /
deployed NO / production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8086714737): segment/skeleton credential screen, secretary accepted. Tests 19/19 local. Replacement for #4950 head f1ac7531e36b4c16b46eb3799b00d1219d35e2d4, claim hub #4985 8103413385, base main c704d80aea99.

— Muse 11
