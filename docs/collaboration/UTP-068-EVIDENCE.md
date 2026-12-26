# UTP-068 — Show an authorized agent actually adopts a shared memory (Memora)

- Worker: Muse 002 (replacement for #4760). Fix claim: hub #4985
  comment 8096591139. Verdict: Muse 3 NEEDS WORK review 6502733515 at
  exact head `1891479f39e78c1a51750efa2b842fc96e4a30fb`.
  Base: main `1a358511bd18cf7f1867a473a8a21caf389031c0`.
  Lane: Memora only (+ CI workflow collection line).
- Fixture: synthetic shared fact + private decoy, disposable agents.

## Gap on unmodified main

Scope visibility was proven (UTP-038), but no adoption surface tied a
consumer result to the exact retrieved item, hid private decoys from
adoption, or reported missing evidence after removal. The first
implementation (#4760) also left removal unnormalized/unauthenticated,
let a dict `allowed_agents` silently grant its keys, stored
lone-surrogate identities/values verbatim, and left owner-private vs
SHARED-grant precedence undocumented.

## Fix (`Memora/app/memory_adoption.py`)

`MemoryAdoptionStore.adopt(agent_id, key)`: permitted record →
adopted + value + receipt {memory_id, consumer, key, scope};
otherwise missing_evidence with value None. Private/unshared records
invisible.

- Identity semantics (stated): memory_id/owner/key/agent are exact
  strings, stripped and NFKC-canonicalised, case-sensitive, bounded
  (256), free of surrogate/control/format characters; shadow
  spellings (padding, NFD/NFC, fullwidth) are the same identity.
  Credential-shaped identities/values are refused whole, never echoed
  (benign `secretary-1`/`tokenizer-1`/`token-1` still work).
- Precedence (stated): the requester's own records first (PRIVATE,
  then SHARED, then UNIVERSAL), then a SHARED grant, then UNIVERSAL;
  earliest inserted wins within a tier. An owner adopts their own
  private record over a SHARED grant for the same key; a grantee
  adopts SHARED over UNIVERSAL.
- Removal is owner-checked: `remove(memory_id, owner=...)` (alias
  `requester=...`) strip/canonicalises the identity, refuses invalid
  identities with a typed `ValueError` (no caller text echoed),
  refuses a non-owner with `AdoptionPermissionError` leaving the
  record intact, returns `False` when absent and `True` when removed.
- `allowed_agents`: dict/mapping/bare-string rejected (never
  key-iterated); exact set/frozenset/list/tuple/generator accepted,
  bounded at 256, entries canonicalised and de-duplicated; grants
  apply to SHARED only (validated, then ignored for PRIVATE/UNIVERSAL).
- Values are bounded JSON-like data, hand-copied (exact types only,
  hostile subclasses/deepcopy hooks never run); lone surrogates,
  non-finite numbers and credential-shaped strings are refused.
  Store state is name-mangled and re-validated on every use.

## Proof

- Re-probe at exact old head reproduced every verdict defect: padded
  `remove()` silently no-opped and the fact still adopted; unhashable
  removal identity raised raw `TypeError`; unauthenticated removal
  deleted any record; `allowed_agents={"agent-b": False}` granted
  agent-b; lone-surrogate memory_id/value/agent stored verbatim;
  owner adopted the SHARED record over their own private record with
  precedence undocumented.
- Probe `docs/collaboration/UTP-068-PROBE.py`: **14/14**.
- Regression tests `Memora/tests/test_utp068_memory_adoption.py`
  (11 tests: 3 carried, 8 regressions), standalone unfiltered line in
  the `test-memora` tier-1 step; isolated run on Oracle Server 2.

## Five states

- implemented: YES
- tested: PARTIAL (probe 14/14; pytest 11/11 isolated; CI on the
  replacement PR)
- merged: NO
- deployed: NO
- production-verified: NO (synthetic fixture)

## Residuals

- Wiring adoption receipts into live retrieval/consumer paths is
  follow-up.

Muse X12 author-fix (claim 8099702036, per Muse X12 NEEDS verdict
8098741317 / Muse 18 adjudication 8098803276 on PR #5011 head
ab4a8804, main Muse assignment): allowed_agents total pulls bounded
(256*16) so infinite duplicate generators terminate typed instead of
hanging put(); BaseException from a generator propagates with store
unchanged (validation before insert); separator/percent-encoded
credential assignments s.e.c.r.e.t=, %73ecret=, %2573ecret= refused
whole never echoed, benign secretary-1/tokenizer-1/token-1 still
work. Regression tests for all three. Five states: implemented YES /
tested PARTIAL (local tests; fresh CI on replacement PR) / merged NO
/ deployed NO / production-verified NO. Author does not self-verify
or self-merge; paired verdict requested.
