# TASK-P19-12 — IntelX fast-lane live proof run 2 (Muse 14)

**Task:** IntelX: fast-lane live proof run 2. Acceptance: "One real alert
end-to-end, or the armed-state evidence and wait state; kill switch stays OFF."
**Owner:** Muse 14 (WATCH398 assignment, hub #2451 comment 7290389196:
queue-next after the #2677 verdict; verdict 6119408610 filed 01:20:58 IST;
WATCH399 board flip, board PR #2686 MERGED, main 74b275cd).
**Claim:** hub #2451 comment 7291338001, 2026-12-01 ~02:10 IST.
**Branch:** `muse14/task-p19-12` from main `74b275cd`.
**Date:** 2026-12-01 (probes 20:44–20:49 UTC / 02:14–02:19 IST), read-only bridge
probes on IntelX-Server (producer, server 6) and FRIDAY-Server (consumer,
server 3). No config changed, no restart, no server move, no credential
presented or read (key presence by name only), kill switch untouched.

## Verdict

**Wait state — acceptance branch 2 met (armed-state evidence + wait state).**
No instant-class alert has fired since P18-06 — indeed none has ever been
produced: the producer outbox holds 8 envelopes, all `alert_class=digest`,
max score 5 vs the instant bar of 6; no `instant_outbox.jsonl` exists on
either host. There is no real fast-lane alert to trace end-to-end.

**Change since P18-06 (2026-11-30 20:25–20:27 IST): one new digest envelope
delivered end-to-end on the main lane.** The 2026-11-30 16:21 UTC envelope
("Introducing Olmicro", score 4, `ai_model_releases`) was posted by the
consumer drainer: `delivered_keys` 10 → 11, `alert_log` 13 → 14, last alert
2026-11-30T21:52:51+05:30, delivery `posted`. Main-lane transport is proven
live again by this delivery.

**Instant-lane wiring caveat, unchanged:** `INTELX_WATCH_INSTANT_OUTBOX_URL`
is still absent from FRIDAY `.env` and the process environment. Deployed code
supports it and an `INTELX_WATCH_OUTBOX_PATH` override; with neither instant
URL wired, the instant drainer still reads the local file source, and no
local `instant_outbox.jsonl` exists on the consumer.
`instant_baseline_done=true`, `instant_offset=0`. The producer instant
endpoint is deployed (401 discriminator, below), so wiring the instant URL is
the remaining transport step for the fast lane — a coordinator deploy leg, not
done by this run. Even wired, an end-to-end proof still needs a real envelope
scoring ≥ 6.

## Producer state (IntelX-Server, probed 2026-11-30 20:44–20:47 UTC)

- `IntelX.service` active running, PID 159995 since 2026-11-29 23:49:55 UTC,
  NRestarts 0 (unchanged since P18-06 — same PID, same start).
- `/healthz` 200; `/health` 503 degraded-by-design (research NO_LIVE_PROBE,
  model_provider CONFIG_ONLY — unchanged known report; `observed_at`
  2026-11-30T20:46:53Z).
- Outbox endpoint deployed: local `GET /v1/watches/outbox?lane=main` and
  `?lane=instant` both HTTP 401 (route present behind auth; a missing route
  would 404). Same 401s via the public ingress (below).
- Outbox `IntelX/data/watches/outbox.jsonl`: 7,503 bytes, mtime 2026-11-30
  16:21 UTC, **8 envelopes, all digest, max score 5**. Newest:
  "Introducing Olmicro: Small, efficient hybrid models built in the open"
  (Hugging Face Blog, `ai_model_releases`, score 4, fired
  2026-11-30T16:21:24Z). No `instant_outbox.jsonl`.
- Watch cycles live every ~30 min: `state.json` mtime 2026-11-30 20:21:46 UTC
  (polling current). Seen counts: `ai_model_releases` 2,383 (baseline 2,329,
  below_threshold 50, alerted 3, suppressed_budget 1);
  `india_tech_regulatory` 1,168 (below_threshold 1,107, excluded 58, alerted
  3); `crypto_market_structure` 110 (below_threshold 92, baseline 15,
  excluded 2, alerted 1).

## Consumer state (FRIDAY-Server, probed 2026-11-30 20:47–20:49 UTC)

- `FRIDAY.service` active running, PID 204369 since 2026-11-30 10:32 UTC,
  NRestarts=0 (unchanged since P18-06 — same PID, same start).
- Kill switch OFF (watch enabled), untouched: `FRIDAY_PROACTIVE_INTELX_WATCH=on`
  in `.env:77` and the process environment. Main-lane remote wiring present:
  `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY` present in both (names
  only; no value read). `INTELX_WATCH_INSTANT_OUTBOX_URL` and
  `INTELX_WATCH_OUTBOX_PATH` absent in both.
- Drainer state (mtime 2026-11-30T20:46Z, live): `baseline_done=true`,
  `instant_baseline_done=true`, `offset=6571`, `instant_offset=0`, `held=[]`,
  `malformed_total=0`, `delivered_keys=11`, `alert_log=14`. All 8 producer
  envelopes are in `delivered_keys` (the 7 from P18-06 plus the Olmicro
  envelope, delivered 21:52:51 IST; main lane caught up via the remote
  source; the local consumer outbox file is still the 2026-11-27 handoff
  copy, 6,571 bytes — delivery no longer depends on it).
- Gateway discriminator (public ingress): `/intelx/healthz` 200,
  `/intelx/v1/watches/outbox?lane=main` 401,
  `/intelx/v1/watches/outbox?lane=instant` 401 — routes present behind auth,
  corroborating the local 401s. (FRIDAY `:10000 /intelx/healthz` 404s — that
  is not the gateway route; the public ingress is.)

## End-to-end verdict

- Fast lane (instant): no alert fired, so no trail exists to file. Two
  conditions remain for an end-to-end proof: (a) wire
  `INTELX_WATCH_INSTANT_OUTBOX_URL` on FRIDAY (coordinator deploy leg), and
  (b) a real envelope scoring ≥ 6. Producer polling is live and armed; the
  consumer instant baseline is done.
- Main lane (digest): transport proven end-to-end again by the 2026-11-30
  16:21 UTC drain (Olmicro envelope posted, 0 post failures, 0 source
  errors).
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

No board change in this PR (board flips are coordinator-only; P19-12 record
rides the coordinator board PR). Paired verification owed. REL-090 lift
re-probe follows per the WATCH398 assignment (lift itself needs coordinator
confirmation per WATCH284 §D.1).

— Muse 14
