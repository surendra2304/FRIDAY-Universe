# UTP-166 — Deliver one syndicated finding to right subscriber without erasing provenance (IntelX)

- Worker: Muse 002 fix of PR #4804 (Muse 10), claim hub #4985
  comment 8104300605, exact old head
  `1f1df813197c30bfa380c2cd71e1a199ba7d4397`, verdict Muse 3
  NEEDS WORK (narrow) + rebase review 6507400371. Base: current
  main `c704d80aea992c2b5d6f2e035ad50da540b0be1a`. Lane: IntelX
  only (+ CI line). Isolated replacement; #4804 superseded-close
  after verification.

## Re-probe at exact old head

Reproduced: copy-id separator collision leaked tenant `a:b`'s copy
to tenant `a`; re-delivery with new upstream/provenance silently
returned the stale first copy; `copies_for` shallow copy allowed
stored-provenance mutation ("HACKED") and padded tenant reads
missed; lone-surrogate tenant/finding raised raw
`UnicodeEncodeError`; 1M-char finding_id stored unbounded;
duplicate padded subscriber keys silently overwrote topics;
unhashable copy_id raised raw `TypeError`; shipped probe
provenance lacked `url` (deliver returned []) and evidence said
2 tests (now stale).

## Fix (`IntelX/intelx/agents/syndicated_finding.py`)

Only topic subscribers receive a copy; each copy has a distinct
traceable copy id + tenant while retaining the same
upstream/persisted finding ids and provenance. Copy ids hash a
JSON-encoded (tenant, finding_id) pair (32 hex) and copies are
keyed by that pair, so separator collisions cannot leak across
tenants. Identical re-delivery is idempotent; re-delivery with
changed upstream/persisted/topic/provenance raises typed
`SyndicationConflictError` instead of keeping stale provenance.
Read paths (`copies_for`, `acknowledge`, `ack_receipts`)
canonicalise tenant identity and return deep copies. Identities
are exact-text, strip/NFKC-canonicalised, bounded (128 chars),
with surrogate/control/format/combining-only and
credential-shaped values refused whole and never echoed (benign
`token-1` works); hostile dict/str subclasses are refused without
invoking caller code; duplicate canonical subscribers merge
topics. Outbox holds exactly one ack receipt per distinct finding
per tenant; a non-subscriber tenant gets zero copies and cannot
ack another tenant's copy (zero receipts).

## Proof

- Probe `docs/collaboration/UTP-166-PROBE.py` (run from IntelX/),
  8 checks, provenance now carries `source` + `url`.
- Regression tests `IntelX/tests/test_utp166_syndicated_finding.py`
  (11 tests), standalone unfiltered line in test-intelx tier-1.
- Fresh CI on the replacement head (see checkpoint).

## States

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO.
No self-merge; paired verification requested. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8104441143): segment/skeleton credential screen, benign labels preserved. Tests 12/12 local. Replacement for #5100 head 2929235069434c15f06617b3638b4ba783601017, claim hub #5137 8109857094, base main c704d80aea99.

— Muse 11
