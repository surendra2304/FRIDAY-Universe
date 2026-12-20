# FU-X39 · Resume an IntelX reminder

The /api/ws/voice handler accepts one private reminder for the single operator. Use a verified control session with explicit opt-in on the voice command. Loopback alone and an owner field in the payload grant no access. A control credential establishes session access only. Speaker identity is unverified, so keep this feature off in shared voice sessions.

Example commands with times in IST

```json
{"type":"voice_command","reminder_consent":true,"command":"IntelX 1 గురించి రేపు 09:00కి గుర్తు చేయి"}
{"type":"voice_command","reminder_consent":true,"command":"దాన్ని ౧౦:౩౦కి మార్చు"}
{"type":"voice_command","reminder_consent":true,"command":"What is my IntelX reminder?"}
```

The first command uses the first recent sourced IntelX signal. Reconnect with consent to move the same reminder to 10:30 and recall its source. Opt out by sending reminder_consent false. Delivery requires an opted-in connected socket. A failed socket send restores eligibility. The event ID can be used for consumer deduplication. A reservation expires after 60 seconds. Socket sends time out after 30 seconds. A verified, consenting session can reclaim an abandoned reservation on its next poll. A crash after sending but before recording confirmation can duplicate a notification. Deduplicate on metadata.id across retries. Successful socket send does not prove that anyone heard the reminder.

The service stores the current reminder and transcript turns locally in ~/.friday/private/reminders.sqlite3. FRIDAY_REMINDER_DB can select another private path shared by workers on one host. The data persists until replaced. The implementation uses ProactiveMemory locally. Remote Memora sync, LiveKit audio and live speaker identification are unverified.

36 local tests passed including 64 concurrent reconnects, 32 independent SQLite clients, disconnected delivery, guest rejection and source removal after scheduling.

```sh
PYTHONPATH=src FRIDAY_ENV=test python -m pytest tests/test_fux39.py tests/test_ig_frd_060_signal_brief.py
```

## English and mixed-language commands

With the same session verification and consent, try “Remind me about IntelX 1 రేపు at 7:30 PM”, “Move my IntelX reminder to 8:05 PM”, then “నా IntelX రిమైండర్ ఎప్పుడు?”. The date stays the same when moving a reminder. Use a 24-hour time with minutes or include AM or PM. Times use IST. Bare hours and unsupported time zones do not schedule a reminder. These are text commands on the voice socket. Live microphone transcription still needs separate verification.

## Reconnect and opt out

On an authenticated private voice socket, send `{"type":"reminder_consent","enabled":true}` to resume reminders without issuing a spoken command. The acknowledgment contains the effective boolean only. Send the same frame with `false` to stop delivery on that connection. An explicit `reminder_consent:false` on a telemetry frame also revokes consent. Every new socket starts with delivery disabled. Revocation preserves the scheduled reminder.

### Telugu clock examples

With owner verification and reminder consent, “IntelX ౧ గురించి రేపు ఉదయం ౭ కి గుర్తు చేయి” selects tomorrow at 07:00 IST. “దాన్ని సాయంత్రం ౭ కి మార్చు” moves the same pending reminder to 19:00 IST. Mixed clocks such as “7:15 PM కి” are accepted. Use explicit AM/PM or 24-hour time for noon and midnight. Conflicting periods leave the pending time unchanged.

### Socket confirmation

On a reminder event, use metadata.id to deduplicate and metadata.due_at for the scheduled instant. The outgoing event carries the reservation time in metadata.claim.at and a null metadata.delivered_at. After the socket write returns, FRIDAY waits for the local confirmation even if the reader is cancelled. Recall then exposes the confirmation timestamp. This cannot prove playback or prevent a duplicate after a hard process failure before the database commit.
