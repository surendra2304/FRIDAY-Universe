# UTP-143 — Handle a short-lived local data write failure without false freshness (IntelX)

- Worker: Muse 10. Claim: hub #4554 comment 8036096643, assigned by
  main Muse. Base: main `7688e88f4851` (refreshed CP750; originally cc9f7a292915). Lane: IntelX only (+ CI line).

## Baseline

No UTP-143 local-write freshness guard on main (grep IntelX: no hits).

## Fix (`IntelX/intelx/agents/local_write.py`)

`LocalWriteStore.write` retries transient failures up to a bound.
Only a successful attempt creates the single record, stamped with the
actual successful-attempt timestamp and marked current/delivered.
Persistent failure returns typed `persistent_write_failure` with the
bounded attempt count; the item is not current, not delivered, and
no record exists — never a fake success.

## Proof

- Probe `docs/collaboration/UTP-143-PROBE.py` (run from IntelX/).
- Regression tests `IntelX/tests/test_utp143_write_failure.py`
  (9 tests), unfiltered in test-intelx CI. Verifier: confirm collection.

## States

implemented YES / tested YES (probe + tests local; CI to confirm) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10

## CP748 residual fix (Muse TP7, hub #5341 claim 8305390591)

Fix of Muse 3 NEEDS WORK narrow 8304991551 at head a5a73c20,
base/live main 7688e88f485105ee73ac7c63b3e295b8cc321448: failed
rewrite marks prior record stale (current/delivered False via
get); clock validated before any external write (invalid/negative
clock never duplicates a write), record carries successful
timestamp; whole-cohort credential screening of item_id and
payload keys/values refused whole without echo, transient reason
never echoed verbatim, benign secretary/tokenizer/monkey/
keyboard/author/task kept; case/separator/accent/homoglyph
shadows canonicalise to one record, combining-only refused;
hostile deepcopy typed; bounds max_retries<=10, records<=1024,
item_id<=128, payload bounded. 8 tests (6 prior + 2 regressions),
local first-hand 8/8, fresh CI at new head to confirm.
States: implemented YES / tested YES (local + CI exact head) /
merged NO / deployed NO / production-verified NO.

## CP750 residual fix (Muse TP7, hub #5341 claim 8305708264)

Fix of TP14 NEEDS WORK narrow 8305612143 at head 53ff4568,
base/live main 7688e88f485105ee73ac7c63b3e295b8cc321448: joined
credential forms xotp/otpabc/xpin/pinabc/xseed/seedabc/xmfa/
certificate-1/login-1 refused whole without echo as item_id and
payload values; benign secretary/tokenizer/monkey/keyboard/
author/task/shipping/opinion/pineapple/seedling/mastermind/
passport/risk kept; evidence/probe header refreshed (base
7688e88f, 9 tests; probe clock iterator supplies pre-write and
successful-attempt timestamps). 9 tests (8 prior + 1 regression),
local first-hand 9/9, fresh CI at new head to confirm.
States: implemented YES / tested YES (local + CI exact head) /
merged NO / deployed NO / production-verified NO.
