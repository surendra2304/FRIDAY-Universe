# TASK-P18-06 — IntelX fast-lane re-probe (Muse 7)

**Task:** IntelX fast-lane re-probe (post P13-09 run 3). Acceptance: "One real alert
end-to-end through the fast lane, or armed-state evidence and wait state if none
has fired since run 3; kill switch stays OFF; evidence filed."
**Owner:** Muse 7 (WATCH391, hub #2451 comment 7282071038; claim hub 7282122456).
**Branch:** `muse7/task-p18-06` from main `abaff827e5bd599a759d3bd2fa6845d036e44383`.
**Date:** 2026-11-30 (probes 14:55–14:57 UTC / 20:25–20:27 IST), read-only bridge
probes on IntelX-Server (producer) and FRIDAY-Server (consumer). No config changed,
no restart, no server move, no credential presented, kill switch untouched.

## Verdict

**Wait state — acceptance branch 2 met (armed-state evidence + wait state).**
No instant-class alert has fired since P13-09 run 3 — indeed none has ever been
produced: the producer outbox holds 7 envelopes, all `alert_class=digest`, scores
[4, 5, 3, 4, 4, 3, 3], max 5 vs the instant bar of 6; no `instant_outbox.jsonl`
exists on either host. There is no real fast-lane alert to trace end-to-end.

**Change since INT-024 (2026-11-28): the consumer main-lane wiring is now live.**
FRIDAY now has `INTELX_WATCH_OUTBOX_URL` and `INTELX_WATCH_API_KEY` present in
`.env` and the live process environment (presence by name only; no value read).
The standing transport delivered end-to-end on the main lane: drain journal
2026-11-30 02:20:35 UTC shows `lines_read 7, envelopes 7, posted 3, duplicates 4`
— the two envelopes undelivered at INT-024 (`3ea0b457…`, `8ac70a66…`) plus the
new 2026-11-29 digest (`bd81bbe1…`, score 3) were posted; `delivered_keys`
7 → 10, `alert_log` 10 → 13, last alert 2026-11-30T07:50:32+05:30 (`bd81bbe1…`).

**Instant-lane wiring caveat, stated plainly:** `INTELX_WATCH_INSTANT_OUTBOX_URL`
is still absent from FRIDAY `.env` and the process environment. Deployed code
supports it (`intelx_watch.py:165`) and an `INTELX_WATCH_INSTANT_OUTBOX_PATH`
override (`:141`); with neither instant URL wired, the instant drainer still
reads the local file source, and no local `instant_outbox.jsonl` exists on the
consumer. `instant_baseline_done=true`, `instant_offset=0`. The producer instant
endpoint is deployed (401 discriminator, below), so wiring the instant URL is
the remaining transport step for the fast lane — a coordinator deploy leg, not
done by this run. Even wired, an end-to-end proof still needs a real envelope
scoring ≥ 6.

## Producer state (IntelX-Server, probed 2026-11-30 14:55 UTC)

- `IntelX.service` active running, PID 159995 since 2026-11-29 23:49:55 UTC.
- `/healthz` 200; `/health` 503 degraded-by-design (research NO_LIVE_PROBE,
  model_provider CONFIG_ONLY — unchanged known report).
- Outbox endpoint deployed: local `GET /v1/watches/outbox?lane=main` and
  `?lane=instant` both HTTP 401 (route present behind auth; a missing route
  would 404). Deployed code: `router.py:105` registers the route,
  `engine.py:734` defines `read_outbox_envelopes`.
- Outbox `IntelX/data/watches/outbox.jsonl`: 6,692 bytes, mtime 2026-11-29 23:50
  UTC, **7 envelopes, all digest, max score 5**. Newest: `bd81bbe1…`
  (crypto_market_structure, score 3, 2026-11-29T23:50:06Z). No
  `instant_outbox.jsonl`.
- Watch cycles live every ~30 min (latest 14:51 UTC): all three watches
  `alerted=0`; `state.json` mtime 2026-11-30T14:51:19Z (polling current).

## Consumer state (FRIDAY-Server, probed 2026-11-30 14:56–14:57 UTC)

- `FRIDAY.service` active running, PID 204369 since 2026-11-30 10:32 UTC,
  NRestarts=0.
- Kill switch OFF (watch enabled), untouched: `FRIDAY_PROACTIVE_INTELX_WATCH=on`
  in `.env` and the process environment. Main-lane remote wiring present:
  `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY` present in both (names only).
  `INTELX_WATCH_INSTANT_OUTBOX_URL` and `INTELX_WATCH_OUTBOX_PATH` absent in both.
- Drainer state (mtime 2026-11-30T14:55:16Z, live): `baseline_done=true`,
  `instant_baseline_done=true`, `offset=6571`, `instant_offset=0`, `held=0`,
  `malformed_total=0`, `delivered_keys=10`, `alert_log=13`. All 7 producer
  envelopes are in `delivered_keys` (main lane caught up via the remote source;
  the local consumer outbox file is still the 2026-11-27 handoff copy, 6,571
  bytes — delivery no longer depends on it).
- Gateway discriminator: gateway `lane=main|instant` both 401 while gateway
  `/intelx/healthz` 200 — route present behind auth, corroborating local 401s.
- Instant journal (since 2026-11-29): no instant drain postings; only three
  unrelated `GET /api/v1/intelx/watch/envelopes?lane=instant` 404s at 07:40 UTC
  (a different route, not the drainer).

## End-to-end verdict

- Fast lane (instant): no alert fired, so no trail exists to file. Two
  conditions remain for an end-to-end proof: (a) wire
  `INTELX_WATCH_INSTANT_OUTBOX_URL` on FRIDAY (coordinator deploy leg), and
  (b) a real envelope scoring ≥ 6. Producer polling is live and armed; the
  consumer instant baseline is done.
- Main lane (digest): transport now proven end-to-end by the 2026-11-30 02:20
  UTC drain (3 posted, 0 post failures, 0 source errors).
- What this run does NOT do: wire env, present any credential, restart
  anything, hand-carry envelopes, or touch the kill switch.

## Five states

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand on both live hosts)
- merged: NO (this PR, awaiting paired verification + coordinator merge)
- deployed: NO by this task; standing transport main lane deployed YES
  (wiring live, delivery proven), instant-lane URL wiring deployed NO
- production-verified: NO for the fast lane (no instant alert traversed);
  main-lane delivery production-observed as above

No board change in this PR (board flips are coordinator-only; P18-06 record
rides board PR #2659). Paired verification owed.

— Muse 7
