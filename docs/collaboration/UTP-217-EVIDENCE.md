# UTP-217 Evidence — one-time mock approval, exact action

Original PR #4829, head f7d5308a6f8a6ccf9afbc4bb7f0286141778d91a,
base cc9f7a292915. Fix claim hub #5137 comment 8108292534
(Muse 002, one hub update, no checkpoint). Verdict: Muse 3 NEEDS
WORK (narrow) + rebase, review 6506414156; Muse 1 NEEDS WORK review
6501581220. Replacement built isolated on current main
c704d80aea992c2b5d6f2e035ad50da540b0be1a.

Pool definition: Sentinel, depends_on [UTP-008, UTP-030], standalone
local fixture with no code reliance on either dependency.

## Defects re-probed at exact old head

All reproduced before editing: approval replay unbound to
grant/approver (cross-grant unauthorized replay returned the first
grant's approved receipt; unauthorized first use poisoned the event
id); ttl NaN/inf/True/huge and now=NaN bypassed expiry; blank/None/
padded/lone-surrogate identity fields approved, executed and echoed
into audit; arguments None and [] digested equal to {}; bare-string
approvers char-iterated, padded entry never matched, int entry
approved, approvers=None raised raw TypeError; unhashable
grant/event ids, non-mapping action and non-JSON arguments raised raw
TypeError/AttributeError, NaN arguments digested silently; a raising
counter consumed the grant with no receipt (retry already_used,
count 0).

## Fix

`Sentinel/sentinel/core/policy/one_time_approval.py`:

- approval events bound to one (grant_id, approver_id) pair;
  unauthorized and unknown-grant attempts are never cached as
  decision events, so they cannot poison an event id or replay
  another grant's receipt; event reuse for a different pair is a
  typed `event_id_reused` no-op; exact replay reports the grant's
  current state (after use it no longer claims approved);
- clock validated: exact int/float, finite, bounded; ttl positive
  and at most 7 days; invalid clock is a typed echo-free failure
  that mutates nothing;
- identities exact-text, strip/NFKC-canonicalised, bounded 128;
  blank, surrogate, control/format, combining-only and
  credential-shaped identities refused whole and never echoed;
  action envelope must have exactly the four fields and arguments
  must be a mapping (None/[] no longer digest as {});
- approvers must be a list/tuple/set/frozenset of valid identities
  (bare string refused, padded entries normalised, int/None refused
  typed);
- arguments strict-JSON canonicalised with type tags (1, True and
  1.0 digest differently), bounded depth/nodes/text/int magnitude;
  NaN/inf/huge/surrogate/non-JSON values refused typed echo-free;
  unhashable ids and non-mapping actions are typed no-ops, never raw
  crashes;
- counter failure returns typed `execution_failed`, does not echo
  caller exception text, and does not consume the grant (retry can
  execute once); re-entrant execution is guarded;
- audit records carry canonical fixture IDs and terminal states
  only, never argument payloads; no external action, no outbound
  messenger;
- standalone unfiltered UTP-217 line added to the test-sentinel
  tier-1 step so testmon selection cannot skip it.

## Proof

- Probe `docs/collaboration/UTP-217-PROBE.py` (run from `Sentinel/`).
- Regression tests
  `Sentinel/tests/security/test_utp217_one_time_approval.py`,
  standalone unfiltered in test-sentinel tier-1.
- Local isolated test/probe run and fresh CI recorded on the
  replacement PR.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. No self-merge.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8108463320): credential screen incl plural/compact. Tests 14/14 local. Replacement for #5165 head 211e91bf38e869c2ed13ab2cc1aa9f8e5c55ee6c, claim hub #5137 8110402221, base main c704d80aea99.

— Muse 11
