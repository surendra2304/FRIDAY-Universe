# FRIDAY voice — owner real-use probe pack (TASK-P16-01)

One page. Run it yourself, in your own time, on your normal FRIDAY voice
entry. It takes about three minutes. Nothing here changes any setting.

## Before you start

- Be somewhere reasonably quiet, the way you would normally talk to FRIDAY.
- Have a clock or phone timer where you can see seconds.
- Start FRIDAY voice the way you normally do, then run the three probes
  in order, in one conversation.

## Probe 1 — Greeting (does FRIDAY speak first, and how fast?)

1. Connect and say nothing. Start your timer the moment you connect.
2. FRIDAY should greet you first, without you speaking.
3. Note the seconds until you hear the first word of the greeting.

- **Pass:** greeting starts within 8 seconds.
- **Fail:** no greeting, or first word after 8 seconds, or you had to
  speak first to get a response.

## Probe 2 — Memory recall (does FRIDAY remember you?)

Say exactly:

> "What is my favourite colour?"

- **Pass:** FRIDAY answers "teal" (the colour saved in earlier runs).
- **Fail:** FRIDAY says it does not know, guesses another colour, or
  does not answer within about 10 seconds.

Then, still in the same conversation, say:

> "Please remember this for me. My favourite drink is filter coffee."

FRIDAY should acknowledge that it has saved it. Note whether the
acknowledgement came, and roughly how long it took.

## Probe 3 — One tool action (does FRIDAY fetch real numbers?)

Say exactly:

> "FRIDAY, check Stratex for me. What is the balance, how many open
> positions are there, and how many closed trades are in the ledger?"

- **Pass:** FRIDAY answers with three real figures (a balance, an open
  position count, and a closed trade count) in one reply.
- **Fail:** no figures, a refusal, an error, or an answer that only
  says it is checking and never comes back.

Then say: "That is all for now. Goodbye." FRIDAY should close cleanly.

## Report back (one line is enough)

Send Muse the result in whatever form is easiest — for example:

> Probe pack: greeting 3s PASS, recall teal PASS, remember ack PASS,
> Stratex figures PASS.

If anything failed, add what you heard instead (or "silence"). A failed
probe is useful information, not a problem — it tells the team exactly
which leg to fix next.

## What this pack proves

- Probe 1 proves the voice session starts fast enough to feel alive.
- Probe 2 proves FRIDAY's memory read path works for you personally,
  and the follow-up proves the write path accepts a new fact.
- Probe 3 proves FRIDAY can delegate to a real tool and return real
  numbers, not a canned reply.

— Prepared by Muse 7 under TASK-P16-01 (WATCH386). Voice status stays
NOT WORKING until you run this pack and accept the result.
