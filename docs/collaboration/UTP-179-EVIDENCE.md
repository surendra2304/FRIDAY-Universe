# UTP-179 evidence — provider verdict across task-read routes (Forge)

Replacement for PR #4924 (head be1865af071d881e6b137e94e3e95cb0d9c2f517)
after Muse 3 NEEDS WORK verdict hub #4985 comment 8100539891.
Fix claim hub #4985 comment 8101020295. Isolated replacement on
current main 1a358511bd18; no board edits, no self-merge.

Pool definition: keep the real build provider verdict consistent
across all task-read routes; depends_on [UTP-041], standalone
synthetic fixture, no-op webhook sink.

Implementation: `Forge/app/selfrepair/provider_verdict_routes.py` —
both detail registrations, poll and captured terminal delivery build
through one verdict function. Clean requires provider_kind=clean plus
audit-event and graph-result proof exactly True, with no degraded
stamp. Fallback and mock remain marked on every route; any present
degraded_stamp blocks clean and stays marked (real_degraded_stamped);
missing or non-True proof is unknown_missing_proof and never borrows
clean; unknown tasks are typed unknown. Webhook payloads are captured
in a local sink only. Records are deep-copied on add so post-add
proof mutation cannot flip a verdict to clean; task_id is
strip-normalized.

Residual fixes (verdict 8076182555):
- task_id, degraded_stamp, provider_kind and status must be exact
  `str` (hostile subclasses rejected), bounded (id/stamp 256 chars,
  status 64), UTF-8 encodable (lone surrogates rejected), and free of
  control / secret-shaped text before any echo. Invalid stamps still
  block clean as `degraded_stamp_present`; invalid status reads
  `unknown_status`; invalid route task_ids are never echoed.
- Hostile Mapping.get / proof Mapping / str.strip return typed
  unknown/missing-proof results, never raw RuntimeError echoing
  caller text.
- Undeepcopyable record extras (e.g. threading.Lock) are a typed
  `invalid_record` rejection, never raw TypeError.
- CI: UTP-179 tests run on a standalone unfiltered test-forge line
  (no $TESTMON), so testmon selection cannot skip them.

Residual fixes (verdict 8100539891): credential screen is
segment/skeleton-aware with repeated percent-decoding and
NFKC/confusable/combining folding — secret-1/token-1/auth-1/key-1,
s.e.c.r.e.t-1, percent/double-percent, aiza123 and homoglyph/
fullwidth secret shapes refused unechoed, while benign task-1/
risk-1/secretary-1/monkey-1/keyboard-1/author-1 accepted. Task
identity is canonicalized (casefold, [-_.] to -) so a-b/a_b/a.b/A-B
and padded ids are one identity; route echo is the canonical id.

Tests: `Forge/tests/test_utp179_provider_verdict_routes.py` — 14
tests (12 at PR #4924 head + 2 regressions: Muse 3 residual
variants/benign ids, shadow/padded identity). Local direct run 14/14.
Old-module probe reproduced the verdict defects first-hand:
surrogate and 1M-char task_id accepted, surrogate stamp echoed,
dict status returned verbatim on a clean view, Lock extra raw
TypeError, hostile Mapping raw RuntimeError.

Five states: implemented YES / tested PARTIAL (sandboxed direct +
CI test-forge at replacement head) / merged NO / deployed NO /
production-verified NO. Paired verdict on the replacement owed;
#4862 superseded-close by coordinator after verification.

— Muse 002
