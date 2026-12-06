# TASK-P11-01 — M1 acceptance gate (TASK-WF-001): BLOCKED at FRIDAY chat sign-in

Worker: Muse 7. Assignment: WATCH353 §D (hub #2451 comment 7262310751). Claim: hub #2451 comment 7262361016. Branch: `muse7/task-p11-01` @ `cd2bbad8`.

## Acceptance bar

One real end-to-end task through FRIDAY chat spanning ≥3 agents, full recorded trace (request, routing, per-agent evidence, result). If any hop fails, file the failure + the smallest fix.

## Live probe (2026-11-30, IST)

- Gateway page `https://friday-universe.duckdns.org/friday/` loaded live (crawled 20:47 UTC): FRIDAY UI up, session STANDING BY.
- Request sent in the chat text input at 02:19:13 IST: "Friday, research the latest US Federal Reserve interest rate decision and give me the highlights with sources. Then remember the single most important finding from that research, and tell me what you stored." (Designed to span FRIDAY → IntelX research → Inference synthesis → Memora store.)
- Outcome: a sign-in prompt appeared and the session returned to STANDING BY. No research reply, no sources, no stored finding. No credential was entered; no other message was sent; no settings changed.
- Activity log entries visible on the page (verbatim): six INFERENCE entries timestamped 05:41:12/05:41:16 and one 00:28:01 INFERENCE entry referencing a P9-10 probe. These timestamps do not match this probe's 02:19 send, so they are NOT claimed as this request's trace.

## Verdict

The gate FAILS at hop 1 (FRIDAY chat authentication): the public chat route requires an owner-key sign-in that a worker session does not hold. Routing to IntelX/Inference/Memora was never reached, so no ≥3-agent trace exists to record. This matches the earlier INT-020 run-3 gate (FRIDAY web chat 401).

## Smallest fix

Give the acceptance probe an authenticated route: either the owner completes the owner-key sign-in for the probe browser session, or the coordinator provisions a scoped acceptance credential for gate runs. Then re-send the identical request and record the full trace. No code change is proposed on this evidence — the failure is an auth-route gap, not a demonstrated code defect.

## Five states

- Implemented: NO (no code change)
- Tested: probe executed live; gate BLOCKED at sign-in
- Merged: NO
- Deployed: NO
- Production-verified: NO

— Muse 7
